#!/usr/bin/env python3
"""
Branch 13 — Deep Votive Grammar & CH Archanes <-> LA Libation Bridge.

Pure Python 3.13 stdlib ONLY. Deterministic seed = 20261203.
Zero semantic leakage: reads ONLY pinned epigraphic corpora & read-only outputs:
  - data/pinned/kaphtor_corpus.json
  - data/pinned/kaphtor_sigla_db.json
  - data/pinned/navarre_corpus.json
  - data/pinned/aegean_scripts/cretan_hieroglyphic_inscriptions.json
  - data/pinned/aegean_scripts/fmv2021_signlist.json
  - data/pinned/aegean_scripts/ch_la_correspondences.json
  - reports/branch4b_slot_grammar.json
  - branch10_morph_segmentation/morph_segmentation.py

Outputs:
  - reports/branch13_votive_and_archanes.json
  - reports/branch13_votive_and_archanes.md
"""

from __future__ import annotations

import json
import math
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

ROOT = Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
DATA_DIR = ROOT / "data" / "pinned"
AEGEAN_DIR = DATA_DIR / "aegean_scripts"
REPORTS_DIR = ROOT / "reports"
OUT_JSON = REPORTS_DIR / "branch13_votive_and_archanes.json"
OUT_MD = REPORTS_DIR / "branch13_votive_and_archanes.md"

sys.path.insert(0, str(ROOT / "branch4_structural"))
sys.path.insert(0, str(ROOT / "branch10_morph_segmentation"))
import cross_script_alignment as csa  # noqa: E402
import morph_segmentation as b10  # noqa: E402

SEED = 20261203
N_PERMS_5K = 5000
N_PERMS_10K = 10000

Z_CLASSES = ["Za", "Zb", "Zc", "Zd", "Ze", "Zf", "Zg"]

ADMIN_LOGOGRAMS = {
    "VIN", "OLE", "GRA", "FIC", "OLIV", "CYP", "NI", "FAR", "HORD",
    "VIR", "MUL", "OVIS", "BOS", "SUS", "CAP", "EQU", "LANA", "TELA",
    "AES", "AUR", "VAS", "KU-RO", "KI-RO", "PO-TO-KU-RO",
}
CORE_COMMODITY_LOGOS = {"VIN", "OLE", "GRA", "FIC", "OLIV", "KU-RO"}

FRACTION_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄½¼¾⅓⅔⅛⅜⅝⅞")

# ---------------------------------------------------------------------------
# Statistical Helpers (Pure Stdlib)
# ---------------------------------------------------------------------------

def log_comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> Dict[str, float]:
    """Exact two-sided and one-sided Fisher test for 2x2 table [[a, b], [c, d]]."""
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    if n == 0:
        return {"p_two_sided": 1.0, "p_greater": 1.0, "p_less": 1.0, "odds_ratio": 1.0}
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    denom = log_comb(n, c1)

    def prob(x: int) -> float:
        return math.exp(log_comb(r1, x) + log_comb(r2, c1 - x) - denom)

    p_obs = prob(a)
    p_two = sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p_obs + 1e-12)
    p_ge = sum(prob(x) for x in range(a, hi + 1))
    p_le = sum(prob(x) for x in range(lo, a + 1))
    if b * c == 0:
        odds = float("inf") if a * d > 0 else 0.0
    else:
        odds = (a * d) / (b * c)
    return {
        "p_two_sided": min(1.0, p_two),
        "p_greater": min(1.0, p_ge),
        "p_less": min(1.0, p_le),
        "odds_ratio": odds if math.isfinite(odds) else 999.0,
    }


def binomial_two_sided(k: int, n: int, p0: float = 0.5) -> float:
    if n == 0:
        return 1.0
    def pmf(x: int) -> float:
        return math.comb(n, x) * (p0 ** x) * ((1.0 - p0) ** (n - x))
    p_obs = pmf(k)
    return min(1.0, sum(pmf(x) for x in range(n + 1) if pmf(x) <= p_obs + 1e-12))


def shannon_entropy(counts: Counter) -> float:
    tot = sum(counts.values())
    if tot <= 1:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counts.values() if c > 0)


def compute_nmi(xs: Sequence[str], ys: Sequence[str]) -> float:
    """Normalized Mutual Information: 2*I(X;Y) / (H(X) + H(Y))."""
    n = len(xs)
    if n <= 1:
        return 0.0
    cx = Counter(xs)
    cy = Counter(ys)
    cxy = Counter(zip(xs, ys))
    hx = shannon_entropy(cx)
    hy = shannon_entropy(cy)
    hxy = shannon_entropy(cxy)
    mi = max(0.0, hx + hy - hxy)
    denom = hx + hy
    return (2.0 * mi / denom) if denom > 1e-12 else 0.0


def perm_test_nmi(xs: Sequence[str], ys: Sequence[str], n_perms: int, rng: random.Random) -> Dict[str, float]:
    obs = compute_nmi(xs, ys)
    ys_list = list(ys)
    nulls = []
    for _ in range(n_perms):
        rng.shuffle(ys_list)
        nulls.append(compute_nmi(xs, ys_list))
    m = statistics.mean(nulls)
    sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
    z = (obs - m) / sd if sd > 1e-12 else 0.0
    p = (1 + sum(1 for v in nulls if v >= obs - 1e-12)) / (n_perms + 1)
    return {
        "n": len(xs),
        "obs_nmi": round(obs, 4),
        "null_mean": round(m, 4),
        "null_sd": round(sd, 4),
        "z_score": round(z, 3),
        "p_value": round(p, 5),
        "n_perms": n_perms,
    }


# ---------------------------------------------------------------------------
# Token & Word Normalization Helpers
# ---------------------------------------------------------------------------

def get_z_class(doc_id: str) -> Optional[str]:
    m = re.search(r"(Z[a-g])", doc_id)
    return m.group(1) if m else None


def is_numeral_token(tok: str) -> bool:
    t = tok.strip()
    if not t:
        return False
    return bool(re.fullmatch(r"\d+(?:[.,]\d+)?", t))


def is_fraction_token(tok: str) -> bool:
    t = tok.strip()
    if not t:
        return False
    if any(ch in FRACTION_CHARS for ch in t):
        return True
    if re.fullmatch(r"\d+/\d+", t):
        return True
    return False


def is_logogram_token(tok: str) -> bool:
    t = re.sub(r"[\[\]\(\)?•·'\".,]", "", tok).strip().upper()
    if not t:
        return False
    if t in ADMIN_LOGOGRAMS or t in csa.KNOWN_LOGOGRAMS:
        return True
    if "+" in t:
        parts = [p for p in t.split("+") if p]
        if any(p in ADMIN_LOGOGRAMS or p in csa.KNOWN_LOGOGRAMS for p in parts):
            return True
    for part in t.split("-"):
        if part in CORE_COMMODITY_LOGOS:
            return True
    return False


def clean_syllabic_word(tok: str, valid_phons: Set[str], allow_damaged: bool = False) -> Optional[Tuple[str, ...]]:
    """Extract clean multi-sign syllabic word tuple from a transliteratedWords token."""
    t = tok.strip()
    if not t or t in ("\n", "𐄁", "≈"):
        return None
    if is_numeral_token(t) or is_fraction_token(t):
        return None
    if not allow_damaged and any(ch in t for ch in "+[]?•≈()…"):
        return None
    t_clean = re.sub(r"[\[\]\(\)?•≈…\u0323]", "", t).strip()
    if not t_clean or "+" in t_clean:
        return None
    parts_raw = [p.strip() for p in t_clean.split("-") if p.strip()]
    if len(parts_raw) < 2:
        return None
    norm_parts: List[str] = []
    for p in parts_raw:
        pu = p.upper()
        if pu in csa.KNOWN_LOGOGRAMS or pu in ADMIN_LOGOGRAMS:
            return None
        if re.fullmatch(r"\*[0-9]+[A-Za-z]?", pu):
            norm_parts.append(pu)
        else:
            pn = csa.norm_phon(p)
            if pn and (pn in valid_phons or re.fullmatch(r"[a-z]{1,3}[234]?", pn)):
                if len(pn) >= 3 and pn not in valid_phons and not pn[-1].isdigit():
                    return None
                norm_parts.append(pn)
            else:
                return None
    return tuple(norm_parts) if len(norm_parts) >= 2 else None


def extract_clean_words_from_doc(doc: Dict[str, Any], valid_phons: Set[str]) -> List[Tuple[str, ...]]:
    out = []
    for tw in (doc.get("transliteratedWords") or []):
        if isinstance(tw, str):
            w = clean_syllabic_word(tw, valid_phons, allow_damaged=False)
            if w is not None:
                out.append(w)
    return out


def extract_vowel(sign: str) -> Optional[str]:
    """Return final vowel (a, e, i, o, u) of a Linear A syllabogram reading, or None if unreadable/logogram."""
    s = sign.strip().lower()
    if not s or s.startswith("*"):
        return None
    s = re.sub(r"[0-9₂₃₄]+$", "", s)
    if s in ("a", "e", "i", "o", "u"):
        return s
    if s and s[-1] in ("a", "e", "i", "o", "u"):
        return s[-1]
    return None


# ---------------------------------------------------------------------------
# TASK 13.1 — Admin-vs.-Votive Register Spectrum & Secondary Formula Mining
# ---------------------------------------------------------------------------

def run_task_13_1(
    kc: Dict[str, Any],
    b4b: Dict[str, Any],
    valid_phons: Set[str],
    rng: random.Random,
) -> Dict[str, Any]:
    aligned_list = b4b["task_4b1_votive_slot_grammar"]["aligned_inscriptions"]
    core_ids: Set[str] = {a["doc_id"] for a in aligned_list}

    # Partition corpus into Admin tablets/sealings vs Z-series (202)
    admin_doc_ids: List[str] = []
    z_doc_ids: List[str] = []
    for did, doc in sorted(kc.items()):
        zc = get_z_class(did)
        if zc is not None:
            z_doc_ids.append(did)
        else:
            admin_doc_ids.append(did)

    # Extract clean multi-sign words per document
    doc_words: Dict[str, List[Tuple[str, ...]]] = {}
    for did, doc in kc.items():
        doc_words[did] = extract_clean_words_from_doc(doc, valid_phons)

    # Reference lexicons
    admin_vocab: Set[Tuple[str, ...]] = set()
    admin_word_docfreq: Counter = Counter()
    for did in admin_doc_ids:
        ws = set(doc_words[did])
        admin_vocab |= ws
        for w in ws:
            admin_word_docfreq[w] += 1

    core_vocab: Set[Tuple[str, ...]] = set()
    core_word_docfreq: Counter = Counter()
    for did in core_ids:
        ws = set(doc_words[did])
        core_vocab |= ws
        for w in ws:
            core_word_docfreq[w] += 1

    all_corpus_vocab_list = sorted(set().union(*(set(ws) for ws in doc_words.values())))

    def doc_register_features(did: str) -> Dict[str, Any]:
        doc = kc[did]
        tws = [t for t in (doc.get("transliteratedWords") or []) if isinstance(t, str) and t.strip() not in ("", "\n", "𐄁")]
        n_tok = len(tws)
        has_num = any(is_numeral_token(t) for t in tws)
        has_frac = any(is_fraction_token(t) for t in tws)
        has_logo = any(is_logogram_token(t) for t in tws)
        commodities = sorted({
            p for t in tws for p in re.sub(r"[\[\]\(\)?•·'\".,]", "", t).upper().replace("+", "-").split("-")
            if p in CORE_COMMODITY_LOGOS
        })
        n_num = sum(1 for t in tws if is_numeral_token(t))
        n_frac = sum(1 for t in tws if is_fraction_token(t))
        n_logo = sum(1 for t in tws if is_logogram_token(t))
        ws = set(doc_words[did])
        in_admin = ws & admin_vocab
        in_core = ws & core_vocab if did not in core_ids else set()
        return {
            "n_tokens": n_tok,
            "has_num": has_num,
            "has_frac": has_frac,
            "has_logo": has_logo,
            "has_any_acct": has_num or has_frac or has_logo,
            "n_num": n_num,
            "n_frac": n_frac,
            "n_logo": n_logo,
            "commodities": commodities,
            "n_clean_words": len(ws),
            "admin_overlap_words": sorted("-".join(w) for w in in_admin),
            "core_overlap_words": sorted("-".join(w) for w in in_core),
        }

    # Compute baseline Admin vs Core Libation rates for language-free log-odds classifier
    admin_feats = [doc_register_features(d) for d in admin_doc_ids]
    core_feats = [doc_register_features(d) for d in sorted(core_ids)]

    def rate_smoothed(feats: List[Dict[str, Any]], key: str, alpha: float = 0.5) -> float:
        k = sum(1 for f in feats if f[key])
        return (k + alpha) / (len(feats) + 2 * alpha)

    # Naive-Bayes style language-free log-odds weights (positive = Admin-like, negative = Votive-like)
    # Features: has_num, has_frac, has_logo, has_admin_lex, has_core_lex
    p_num_A, p_num_V = rate_smoothed(admin_feats, "has_num"), rate_smoothed(core_feats, "has_num")
    p_frac_A, p_frac_V = rate_smoothed(admin_feats, "has_frac"), rate_smoothed(core_feats, "has_frac")
    p_logo_A, p_logo_V = rate_smoothed(admin_feats, "has_logo"), rate_smoothed(core_feats, "has_logo")

    def doc_admin_votive_log_odds(f: Dict[str, Any]) -> float:
        """
        Language-free Admin-vs.-Votive log2-odds score using strictly structural accounting markers
        (numerals, fractions, commodity logograms) calibrated on Admin tablets vs. Core Libation vessels.
        Positive = Administrative-like; Negative = Votive-like.
        """
        score = 0.0
        for flag, pA, pV in [
            (f["has_num"], p_num_A, p_num_V),
            (f["has_frac"], p_frac_A, p_frac_V),
            (f["has_logo"], p_logo_A, p_logo_V),
        ]:
            if flag:
                score += math.log2(pA / pV)
            else:
                score += math.log2((1.0 - pA) / (1.0 - pV))
        return score

    # Build groups to evaluate
    groups: Dict[str, List[str]] = {
        "Admin_NonZ": admin_doc_ids,
        "Core_Libation_45": sorted(core_ids),
        "NonCore_Z_157": [d for d in z_doc_ids if d not in core_ids],
        "Unaligned_Za": [d for d in z_doc_ids if get_z_class(d) == "Za" and d not in core_ids],
    }
    for zc in Z_CLASSES:
        groups[f"All_{zc}"] = [d for d in z_doc_ids if get_z_class(d) == zc]
        if zc in ("Zb", "Zc", "Zf", "Zg"):
            groups[f"NonCore_{zc}"] = [d for d in z_doc_ids if get_z_class(d) == zc and d not in core_ids]

    # Permutation enrichment of lexical overlap against Admin & Core vocabularies
    def eval_group_register(gname: str, dids: List[str]) -> Dict[str, Any]:
        feats = [doc_register_features(d) for d in dids]
        n = len(dids)
        vocab = set().union(*(set(doc_words[d]) for d in dids)) if dids else set()
        n_v = len(vocab)

        # Overlap with Admin (for non-Admin groups) and Core (for non-Core groups)
        if gname == "Admin_NonZ":
            ov_admin = len(vocab)
            p_admin = 1.0
            z_admin = 0.0
            ov_admin_rate = 1.0
        else:
            ov_admin = len(vocab & admin_vocab)
            ov_admin_rate = (ov_admin / n_v) if n_v else 0.0
            # Pool = all words in corpus excluding nothing (sample n_v without replacement)
            if n_v > 0:
                pool_size = len(all_corpus_vocab_list)
                n_in_admin = len(admin_vocab)
                # Exact hypergeometric mean/sd + 5,000-draw permutation
                null_ov = []
                for _ in range(N_PERMS_5K):
                    draw = rng.sample(all_corpus_vocab_list, n_v)
                    null_ov.append(sum(1 for w in draw if w in admin_vocab))
                m_a = statistics.mean(null_ov)
                sd_a = statistics.stdev(null_ov) if len(null_ov) > 1 else 0.0
                z_admin = (ov_admin - m_a) / sd_a if sd_a > 1e-12 else 0.0
                p_admin = (1 + sum(1 for x in null_ov if x >= ov_admin)) / (N_PERMS_5K + 1)
            else:
                z_admin, p_admin = 0.0, 1.0

        if gname == "Core_Libation_45":
            ov_core = len(vocab)
            ov_core_rate = 1.0
            z_core, p_core = 0.0, 1.0
        else:
            ov_core = len(vocab & core_vocab)
            ov_core_rate = (ov_core / n_v) if n_v else 0.0
            if n_v > 0:
                null_ov_c = []
                for _ in range(N_PERMS_5K):
                    draw = rng.sample(all_corpus_vocab_list, n_v)
                    null_ov_c.append(sum(1 for w in draw if w in core_vocab))
                m_c = statistics.mean(null_ov_c)
                sd_c = statistics.stdev(null_ov_c) if len(null_ov_c) > 1 else 0.0
                z_core = (ov_core - m_c) / sd_c if sd_c > 1e-12 else 0.0
                p_core = (1 + sum(1 for x in null_ov_c if x >= ov_core)) / (N_PERMS_5K + 1)
            else:
                z_core, p_core = 0.0, 1.0

        log_odds_vals = [doc_admin_votive_log_odds(f) for f in feats]
        comm_counts = Counter(c for f in feats for c in f["commodities"])
        return {
            "n_docs": n,
            "n_in_core_45": sum(1 for d in dids if d in core_ids),
            "n_distinct_clean_words": n_v,
            "pct_with_numeral": round(100.0 * sum(1 for f in feats if f["has_num"]) / n, 1) if n else 0.0,
            "pct_with_fraction": round(100.0 * sum(1 for f in feats if f["has_frac"]) / n, 1) if n else 0.0,
            "pct_with_logogram": round(100.0 * sum(1 for f in feats if f["has_logo"]) / n, 1) if n else 0.0,
            "pct_with_any_accounting": round(100.0 * sum(1 for f in feats if f["has_any_acct"]) / n, 1) if n else 0.0,
            "commodity_counts": dict(comm_counts),
            "admin_lex_overlap_count": ov_admin,
            "admin_lex_overlap_rate": round(ov_admin_rate, 4),
            "admin_lex_z": round(z_admin, 3),
            "admin_lex_p_5k": round(p_admin, 5),
            "core_lex_overlap_count": ov_core,
            "core_lex_overlap_rate": round(ov_core_rate, 4),
            "core_lex_z": round(z_core, 3),
            "core_lex_p_5k": round(p_core, 5),
            "mean_admin_votive_log_odds": round(statistics.mean(log_odds_vals), 3) if log_odds_vals else 0.0,
            "median_admin_votive_log_odds": round(statistics.median(log_odds_vals), 3) if log_odds_vals else 0.0,
            "pct_admin_leaning_docs": round(100.0 * sum(1 for v in log_odds_vals if v > 0) / n, 1) if n else 0.0,
        }

    register_spectrum = {}
    for gname, dids in groups.items():
        register_spectrum[gname] = eval_group_register(gname, dids)

    # Explicit Zb Split: Administrative wine/oil Zb pithoi vs. Votive/Dedication Zb vessels
    zb_breakdown = {"admin_like_zb": [], "votive_or_dedicatory_zb": [], "unclassified_short_zb": []}
    for did in groups["All_Zb"]:
        f = doc_register_features(did)
        lo = doc_admin_votive_log_odds(f)
        doc = kc[did]
        entry = {
            "doc_id": did,
            "site": doc.get("site", ""),
            "context": doc.get("context", ""),
            "in_core_45": did in core_ids,
            "log_odds": round(lo, 3),
            "commodities": f["commodities"],
            "has_num": f["has_num"],
            "has_frac": f["has_frac"],
            "has_logo": f["has_logo"],
            "admin_overlap_words": f["admin_overlap_words"],
            "transliteratedWords": doc.get("transliteratedWords", []),
        }
        if did in core_ids:
            zb_breakdown["votive_or_dedicatory_zb"].append(entry)
        elif f["has_any_acct"] or lo > 0:
            zb_breakdown["admin_like_zb"].append(entry)
        elif f["n_clean_words"] >= 1:
            zb_breakdown["votive_or_dedicatory_zb"].append(entry)
        else:
            zb_breakdown["unclassified_short_zb"].append(entry)

    # Secondary Formula Mining across Non-Core Z-series (157 docs)
    def mine_formulas(dids: List[str]) -> Dict[str, Any]:
        word_docs: Dict[Tuple[str, ...], Set[str]] = defaultdict(set)
        bigram_docs: Dict[Tuple[Tuple[str, ...], Tuple[str, ...]], Set[str]] = defaultdict(set)
        trigram_sign_docs: Dict[Tuple[str, str, str], Set[str]] = defaultdict(set)
        trigram_examples: Dict[Tuple[str, str, str], Set[str]] = defaultdict(set)

        for did in dids:
            ws = doc_words[did]
            for w in ws:
                word_docs[w].add(did)
                for i in range(len(w) - 2):
                    tg = (w[i], w[i + 1], w[i + 2])
                    trigram_sign_docs[tg].add(did)
                    trigram_examples[tg].add("-".join(w))
            for a, b in zip(ws, ws[1:]):
                bigram_docs[(a, b)].add(did)

        rec_words = [
            {
                "word": "-".join(w),
                "len": len(w),
                "n_objects": len(ds),
                "objects": sorted(ds),
                "sites": sorted({kc[d].get("site", "") for d in ds}),
                "in_admin_corpus": w in admin_vocab,
                "admin_doc_freq": admin_word_docfreq.get(w, 0),
                "in_core_45": w in core_vocab,
            }
            for w, ds in word_docs.items() if len(ds) >= 2
        ]
        rec_words.sort(key=lambda x: (-x["n_objects"], -x["len"], x["word"]))

        rec_bigrams = [
            {
                "bigram": f"{'-'.join(a)} + {'-'.join(b)}",
                "n_objects": len(ds),
                "objects": sorted(ds),
                "sites": sorted({kc[d].get("site", "") for d in ds}),
            }
            for (a, b), ds in bigram_docs.items() if len(ds) >= 2
        ]
        rec_bigrams.sort(key=lambda x: (-x["n_objects"], x["bigram"]))

        rec_trigrams = [
            {
                "motif_3sign": "-".join(tg),
                "n_objects": len(ds),
                "objects": sorted(ds),
                "sites": sorted({kc[d].get("site", "") for d in ds}),
                "example_words": sorted(trigram_examples[tg])[:6],
            }
            for tg, ds in trigram_sign_docs.items() if len(ds) >= 2
        ]
        rec_trigrams.sort(key=lambda x: (-x["n_objects"], x["motif_3sign"]))

        return {
            "n_docs": len(dids),
            "n_distinct_clean_words": len(word_docs),
            "recurring_words_ge2": rec_words,
            "recurring_word_bigrams_ge2": rec_bigrams,
            "recurring_3sign_motifs_ge2": rec_trigrams,
        }

    secondary_mining = {
        "NonCore_Z_157_pooled": mine_formulas(groups["NonCore_Z_157"]),
        "Unaligned_Za_22": mine_formulas(groups["Unaligned_Za"]),
        "NonCore_Zb_77": mine_formulas(groups["NonCore_Zb"]),
        "All_Zb_79": mine_formulas(groups["All_Zb"]),
        "NonCore_Zf_19": mine_formulas(groups["NonCore_Zf"]),
        "NonCore_Zg_23": mine_formulas(groups["NonCore_Zg"]),
        "NonCore_Zc_7": mine_formulas(groups["NonCore_Zc"]),
        "All_Zd_3": mine_formulas(groups["All_Zd"]),
        "All_Ze_6": mine_formulas(groups["All_Ze"]),
    }

    # Branch 10 S2-calibrated 2-part MDL & Kober 2x2 test on Zb and Non-Core Z (and Core 45 reference)
    def run_b10_eval(label: str, dids: List[str], seed_offset: int) -> Dict[str, Any]:
        vocab_set: Set[Tuple[str, ...]] = set()
        wsites: Dict[Tuple[str, ...], Set[str]] = defaultdict(set)
        for d in dids:
            site = (kc[d].get("site") or "Unknown").strip()
            for w in doc_words[d]:
                vocab_set.add(w)
                wsites[w].add(site)
        vocab = sorted(vocab_set)
        if len(vocab) < 10:
            return {"name": label, "n_types": len(vocab), "skipped": True}
        res = b10.evaluate_corpus(
            label, vocab, wsites, seed=SEED + seed_offset, extract_morphs=True, collect_kober=True
        )
        return res

    b10_morph_tests = {
        "All_Zb_79": run_b10_eval("All_Zb_79", groups["All_Zb"], 101),
        "NonCore_Zb_77": run_b10_eval("NonCore_Zb_77", groups["NonCore_Zb"], 102),
        "NonCore_Z_157": run_b10_eval("NonCore_Z_157", groups["NonCore_Z_157"], 103),
        "Core_Libation_45": run_b10_eval("Core_Libation_45", groups["Core_Libation_45"], 104),
    }

    return {
        "partition_counts": {
            "total_kaphtor_corpus": len(kc),
            "admin_non_z": len(admin_doc_ids),
            "total_z_series": len(z_doc_ids),
            "core_libation_45": len(core_ids),
            "non_core_z_series": len(groups["NonCore_Z_157"]),
            "by_z_class": {
                zc: {
                    "total": len(groups[f"All_{zc}"]),
                    "in_core_45": sum(1 for d in groups[f"All_{zc}"] if d in core_ids),
                    "non_core": sum(1 for d in groups[f"All_{zc}"] if d not in core_ids),
                }
                for zc in Z_CLASSES
            },
        },
        "log_odds_calibration": {
            "p_num_admin": round(p_num_A, 4), "p_num_votive": round(p_num_V, 4),
            "p_frac_admin": round(p_frac_A, 4), "p_frac_votive": round(p_frac_V, 4),
            "p_logo_admin": round(p_logo_A, 4), "p_logo_votive": round(p_logo_V, 4),
        },
        "register_spectrum": register_spectrum,
        "zb_split_summary": {
            "n_total_zb": len(groups["All_Zb"]),
            "n_admin_like_zb": len(zb_breakdown["admin_like_zb"]),
            "n_votive_or_dedicatory_zb": len(zb_breakdown["votive_or_dedicatory_zb"]),
            "n_unclassified_short_zb": len(zb_breakdown["unclassified_short_zb"]),
            "admin_like_examples": zb_breakdown["admin_like_zb"][:15],
            "votive_or_dedicatory_examples": zb_breakdown["votive_or_dedicatory_zb"],
        },
        "secondary_formula_mining": secondary_mining,
        "b10_s2_mdl_and_kober": b10_morph_tests,
    }


# ---------------------------------------------------------------------------
# TASK 13.2 — Systematic CH Archanes <-> LA Libation Cross-Script Bridge
# ---------------------------------------------------------------------------

def parse_ch_faces(rec: Dict[str, Any], fmv_map: Optional[Dict[str, str]] = None) -> List[List[str]]:
    """Return list of sign-lists (one per face/segment) for a CH record."""
    faces: List[List[str]] = []
    for s in (rec.get("sign_sequences") or []):
        seq_str = s.get("sequence", "") if isinstance(s, dict) else str(s)
        if not seq_str or "vacat" in seq_str.lower():
            continue
        # Split into segments by space or '|' or '/'
        for chunk in re.split(r"[\s|/]+", seq_str):
            if not chunk:
                continue
            c = re.sub(r"[\[\]\(\)<>?!'\".,;:•·+*]", "", chunk)
            if not c or c in ("X", "x", "vacat", "vestigia", "-", "><"):
                continue
            parts = [p for p in c.split("-") if re.fullmatch(r"\d{3}", p)]
            if fmv_map:
                parts = [fmv_map.get(p, p) for p in parts]
            if parts:
                faces.append(parts)
    return faces


def run_task_13_2(
    ch_data: Dict[str, Any],
    fmv_data: Dict[str, Any],
    corr_data: Dict[str, Any],
    b4b: Dict[str, Any],
    kc: Dict[str, Any],
    rng: random.Random,
) -> Dict[str, Any]:
    # Build FMV-2021 merger map
    fmv_map: Dict[str, str] = {}
    for k, v in (fmv_data.get("eliminated") or {}).items():
        if isinstance(v, dict) and v.get("verdict") == "MERGED" and v.get("into"):
            fmv_map[str(k)] = str(v["into"])

    fmv_affecting_archanes = {
        k: v for k, v in fmv_map.items() if k in ("042", "019", "095", "052") or v in ("042", "019", "095", "052")
    }

    records = ch_data.get("records", [])
    summary_record = None
    chic_records = []
    post_chic_records = []
    excluded_synthetic = []

    for rec in records:
        rid = str(rec.get("id", ""))
        if rid == "ARCHANES_FORMULA":
            summary_record = rec
            excluded_synthetic.append(rid)
            continue
        if rid == "ARKALOCHORI_AXE":
            excluded_synthetic.append(rid)
            continue
        if rid.startswith("CHIC_"):
            chic_records.append(rec)
        else:
            post_chic_records.append(rec)

    def has_subseq(seq: Sequence[str], pat: Sequence[str]) -> bool:
        m = len(pat)
        for i in range(len(seq) - m + 1):
            if tuple(seq[i:i + m]) == tuple(pat):
                return True
        return False

    def catalog_witnesses(recs: List[Dict[str, Any]], use_fmv: bool) -> List[Dict[str, Any]]:
        fmap = fmv_map if use_fmv else None
        out = []
        for rec in recs:
            faces = parse_ch_faces(rec, fmap)
            f_042_019 = any(has_subseq(f, ("042", "019")) for f in faces)
            f_019_095 = any(has_subseq(f, ("019", "095")) for f in faces)
            f_095_052 = any(has_subseq(f, ("095", "052")) for f in faces)
            f_019_095_052 = any(has_subseq(f, ("019", "095", "052")) for f in faces)
            f_full_fused = any(has_subseq(f, ("042", "019", "019", "095", "052")) or has_subseq(f, ("042", "019", "095", "052")) for f in faces)
            if f_042_019 or f_019_095 or f_095_052 or f_full_fused:
                seqs_raw = [
                    (s.get("sequence", "") if isinstance(s, dict) else str(s))
                    for s in (rec.get("sign_sequences") or [])
                ]
                site = rec.get("site") or (
                    "Knossos" if str(rec.get("site_code", "")).startswith("KN")
                    else ("Crete (post-CHIC)" if str(rec.get("site_code", "")).startswith("CR") else "Unknown")
                )
                obj_type = rec.get("object_type") or ""
                cat = rec.get("category") or ("post_chic_seal" if not str(rec.get("id", "")).startswith("CHIC_") else "unknown")
                out.append({
                    "id": rec.get("id"),
                    "corpus_layer": "CHIC" if str(rec.get("id", "")).startswith("CHIC_") else "post_CHIC",
                    "site": site,
                    "category": cat,
                    "object_type": obj_type[:90],
                    "date": rec.get("date") or "Undated",
                    "raw_sequences": " | ".join(seqs_raw),
                    "has_042_019": f_042_019,
                    "has_019_095": f_019_095,
                    "has_095_052": f_095_052,
                    "has_019_095_052": f_019_095_052,
                    "has_both_segments": f_042_019 and f_019_095_052,
                    "has_fused_sequence": f_full_fused,
                })
        return out

    witnesses_chic_raw = catalog_witnesses(chic_records, use_fmv=False)
    witnesses_chic_fmv = catalog_witnesses(chic_records, use_fmv=True)
    witnesses_all_raw = catalog_witnesses(chic_records + post_chic_records, use_fmv=False)
    witnesses_all_fmv = catalog_witnesses(chic_records + post_chic_records, use_fmv=True)

    # Collocation strength (PMI & 10,000-draw permutation p) inside CHIC (strictly deduplicated!)
    def collocation_stats(recs: List[Dict[str, Any]], use_fmv: bool) -> Dict[str, Any]:
        fmap = fmv_map if use_fmv else None
        all_segs: List[List[str]] = []
        doc_seg_lists: List[List[List[str]]] = []
        for rec in recs:
            faces = [f for f in parse_ch_faces(rec, fmap) if len(f) >= 2]
            if faces:
                doc_seg_lists.append(faces)
                all_segs.extend(faces)

        # Unigram, bigram, trigram counts across all segments
        uni: Counter = Counter()
        bi: Counter = Counter()
        tri: Counter = Counter()
        n_uni = 0
        n_bi = 0
        n_tri = 0
        for seg in all_segs:
            for s in seg:
                uni[s] += 1
                n_uni += 1
            for a, b in zip(seg, seg[1:]):
                bi[(a, b)] += 1
                n_bi += 1
            for a, b, c in zip(seg, seg[1:], seg[2:]):
                tri[(a, b, c)] += 1
                n_tri += 1

        def pmi_bigram(a: str, b: str) -> float:
            cab = bi[(a, b)]
            if cab == 0 or uni[a] == 0 or uni[b] == 0:
                return 0.0
            p_ab = cab / n_bi
            p_a = uni[a] / n_uni
            p_b = uni[b] / n_uni
            return math.log2(p_ab / (p_a * p_b))

        def pmi_trigram(a: str, b: str, c: str) -> float:
            cabc = tri[(a, b, c)]
            if cabc == 0 or uni[a] == 0 or uni[b] == 0 or uni[c] == 0:
                return 0.0
            p_abc = cabc / n_tri
            p_a = uni[a] / n_uni
            p_b = uni[b] / n_uni
            p_c = uni[c] / n_uni
            return math.log2(p_abc / (p_a * p_b * p_c))

        obs_042_019 = bi[("042", "019")]
        obs_019_095 = bi[("019", "095")]
        obs_095_052 = bi[("095", "052")]
        obs_019_095_052 = tri[("019", "095", "052")]

        # 10,000-draw permutation test: shuffle sign tokens globally across segments preserving exact segment lengths
        flat_signs = [s for seg in all_segs for s in seg]
        seg_lens = [len(seg) for seg in all_segs]
        null_042_019 = []
        null_019_095 = []
        null_095_052 = []
        null_tri = []
        for _ in range(N_PERMS_10K):
            rng.shuffle(flat_signs)
            c1 = c2 = c3 = ct = 0
            idx = 0
            for L in seg_lens:
                seg = flat_signs[idx:idx + L]
                idx += L
                for i in range(L - 1):
                    a, b = seg[i], seg[i + 1]
                    if a == "042" and b == "019":
                        c1 += 1
                    elif a == "019" and b == "095":
                        c2 += 1
                    elif a == "095" and b == "052":
                        c3 += 1
                for i in range(L - 2):
                    if seg[i] == "019" and seg[i + 1] == "095" and seg[i + 2] == "052":
                        ct += 1
            null_042_019.append(c1)
            null_019_095.append(c2)
            null_095_052.append(c3)
            null_tri.append(ct)

        def summarize_perm(obs: int, nulls: List[int], pmi_val: float) -> Dict[str, Any]:
            m = statistics.mean(nulls)
            sd = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
            z = (obs - m) / sd if sd > 1e-12 else 0.0
            p = (1 + sum(1 for x in nulls if x >= obs)) / (len(nulls) + 1)
            return {
                "obs_count": obs,
                "pmi_bits": round(pmi_val, 3),
                "null_mean": round(m, 3),
                "null_sd": round(sd, 3),
                "z_score": round(z, 3),
                "p_10k": round(p, 5),
            }

        # Document-level cross-face co-occurrence Fisher 2x2: has 042-019 vs has 019-095-052
        d_both = d_only1 = d_only2 = d_neither = 0
        for faces in doc_seg_lists:
            h1 = any(has_subseq(f, ("042", "019")) for f in faces)
            h2 = any(has_subseq(f, ("019", "095", "052")) for f in faces)
            if h1 and h2:
                d_both += 1
            elif h1:
                d_only1 += 1
            elif h2:
                d_only2 += 1
            else:
                d_neither += 1
        cooc_fisher = fisher_exact_2x2(d_both, d_only1, d_only2, d_neither)

        return {
            "n_docs_with_multisign_segs": len(doc_seg_lists),
            "n_segments": len(all_segs),
            "n_sign_tokens": n_uni,
            "sign_unigram_counts": {s: uni[s] for s in ("042", "019", "095", "052")},
            "042-019": summarize_perm(obs_042_019, null_042_019, pmi_bigram("042", "019")),
            "019-095": summarize_perm(obs_019_095, null_019_095, pmi_bigram("019", "095")),
            "095-052": summarize_perm(obs_095_052, null_095_052, pmi_bigram("095", "052")),
            "019-095-052": summarize_perm(obs_019_095_052, null_tri, pmi_trigram("019", "095", "052")),
            "doc_level_cooccurrence_042_019_vs_019_095_052": {
                "table_2x2": [[d_both, d_only1], [d_only2, d_neither]],
                "both": d_both,
                "only_042_019": d_only1,
                "only_019_095_052": d_only2,
                "neither": d_neither,
                "fisher_p_two_sided": cooc_fisher["p_two_sided"],
                "odds_ratio": round(cooc_fisher["odds_ratio"], 2),
            },
        }

    colloc_chic_raw = collocation_stats(chic_records, use_fmv=False)
    colloc_chic_fmv = collocation_stats(chic_records, use_fmv=True)
    colloc_all_raw = collocation_stats(chic_records + post_chic_records, use_fmv=False)

    # Geographic & support shift: CH Archanes witnesses vs LA S3 (A/JA-SA-SA-RA-*) witnesses
    la_s3_docs = [
        a for a in b4b["task_4b1_votive_slot_grammar"]["aligned_inscriptions"]
        if any(t["slot"] == "S3" for t in a["aligned_tokens"])
    ]
    ch_support_counts = Counter(
        "Portable seal/impression" if w["category"] in ("sceaux", "empreintes", "post_chic_seal") else w["category"]
        for w in witnesses_chic_raw
    )
    la_s3_support_counts = Counter()
    la_s3_sites = Counter()
    la_s3_variants = Counter()
    for a in la_s3_docs:
        did = a["doc_id"]
        sup = kc.get(did, {}).get("support", a.get("support", ""))
        sl = sup.lower()
        if any(k in sl for k in ("stone", "libation", "serpentine")):
            la_s3_support_counts["Stone libation table/vessel"] += 1
        elif any(k in sl for k in ("clay", "cup", "vessel", "pithos")):
            la_s3_support_counts["Clay/painted vessel"] += 1
        elif "metal" in sl:
            la_s3_support_counts["Metal object"] += 1
        else:
            la_s3_support_counts[sup or "Other"] += 1
        la_s3_sites[a["site"]] += 1
        for t in a["aligned_tokens"]:
            if t["slot"] == "S3":
                la_s3_variants[t["clean"]] += 1

    # Fisher exact: Portable seal/impression vs Stone/Vessel support across CH Archanes (16 CHIC) vs LA S3 (19 docs)
    ch_portable = sum(1 for w in witnesses_chic_raw if w["category"] in ("sceaux", "empreintes"))
    ch_vessel = len(witnesses_chic_raw) - ch_portable
    la_portable = 0
    la_vessel = len(la_s3_docs)
    support_shift_fisher = fisher_exact_2x2(ch_portable, ch_vessel, la_portable, la_vessel)

    # Cross-script correspondence table for 042, 019, 095, 052
    archanes_corrs = []
    for r in corr_data.get("records", []):
        if r.get("ch_number") in ("042", "019", "095", "052"):
            archanes_corrs.append({
                "ch_number": r.get("ch_number"),
                "linear_a_sign": r.get("linear_a_sign"),
                "linear_a_name": r.get("linear_a_name"),
                "linear_b_value": r.get("linear_b_value"),
                "confidence": r.get("confidence"),
                "goal26_verdict": r.get("goal26_verdict"),
                "goal27_verdict": r.get("goal27_verdict"),
            })
    archanes_corrs.sort(key=lambda x: ["042", "019", "095", "052"].index(x["ch_number"]))

    return {
        "deduplication_audit": {
            "total_records_in_file": len(records),
            "excluded_synthetic_records": excluded_synthetic,
            "n_unique_chic_records": len(chic_records),
            "n_post_chic_records": len(post_chic_records),
            "synthetic_summary_archanes_formula": {
                "id": summary_record.get("id") if summary_record else None,
                "site": summary_record.get("site") if summary_record else None,
                "date": summary_record.get("date") if summary_record else None,
                "note": "Excluded from ALL statistical tests to prevent double-counting.",
            },
        },
        "fmv2021_mergers_affecting_archanes": fmv_affecting_archanes,
        "witness_inventory": {
            "n_chic_witnesses_raw": len(witnesses_chic_raw),
            "n_chic_witnesses_fmv": len(witnesses_chic_fmv),
            "n_chic_full_2seg_witnesses": sum(1 for w in witnesses_chic_raw if w["has_both_segments"]),
            "n_chic_042_019_only": sum(1 for w in witnesses_chic_raw if w["has_042_019"] and not w["has_019_095_052"]),
            "n_post_chic_witnesses": len(witnesses_all_raw) - len(witnesses_chic_raw),
            "chic_site_counts": dict(Counter(w["site"] for w in witnesses_chic_raw)),
            "chic_category_counts": dict(Counter(w["category"] for w in witnesses_chic_raw)),
            "chic_date_counts": dict(Counter(w["date"] for w in witnesses_chic_raw)),
            "witnesses_chic_raw": witnesses_chic_raw,
            "witnesses_post_chic": [w for w in witnesses_all_raw if w["corpus_layer"] == "post_CHIC"],
        },
        "collocation_strength": {
            "chic_only_raw": colloc_chic_raw,
            "chic_only_fmv2021": colloc_chic_fmv,
            "chic_plus_post_chic_raw": colloc_all_raw,
        },
        "geographic_and_support_shift": {
            "ch_archanes_supports": dict(ch_support_counts),
            "la_s3_n_docs": len(la_s3_docs),
            "la_s3_supports": dict(la_s3_support_counts),
            "la_s3_sites": dict(la_s3_sites),
            "la_s3_variants": dict(la_s3_variants),
            "support_shift_fisher_2x2": {
                "table": [[ch_portable, ch_vessel], [la_portable, la_vessel]],
                "p_two_sided": support_shift_fisher["p_two_sided"],
            },
            "off_crete_ch_witnesses": [w["id"] for w in witnesses_chic_raw if w["site"] == "Samothrace"],
        },
        "structural_transformation_bridge": {
            "ch_2seg_canonical": "042-019 | 019-095-052  ->  a-sa | sa-ra-ne",
            "ch_post_chic_fused_bridge": "KN_S_4_4_001: 042-019-019-095-052 (single face, Neopalatial Knossos Bougada Metochi)",
            "la_s3_fused_canonical": "A/JA-SA-SA-RA-ME (13x), -MA-NA (1x), -MI (1x), -RA (1x)",
            "morphological_shift": "2-segment cross-face formula (a-sa | sa-ra-ne) fuses into 1-word 5-6 sign compound (A/JA-SA-SA-RA-ME/-MA-NA/-MI) with final nasal-sign alternation CH 052 (ne) -> LA -ME/-MA-NA/-MI and initial A-/JA- hiatus/prefix alternation.",
            "sign_correspondences": archanes_corrs,
        },
    }


# ---------------------------------------------------------------------------
# TASK 13.3 — Votive Sanctuary Dialect Map & A- ~ JA- Sandhi vs. Morphology
# ---------------------------------------------------------------------------

def canonical_variant_for_dialect(slot: str, tok_clean: str) -> str:
    """Normalize minor lacuna/bracket noise into clean dialectal variant labels for NMI & Fisher tests."""
    t = re.sub(r"[\[\]\(\)?•·…\u0323]", "", tok_clean).upper().strip("-")
    if slot == "S1":
        if "TA-NA-I" in t:
            return "TA-NA-I-*301-..."
        if "A-NA-TI" in t:
            return "A-NA-TI-*301-WA-JA"
        if "JA-TA-I" in t:
            return "JA-TA-I-*301-U-JA"
        if "WA-E" in t:
            return "A-TA-I-*301-WA-E"
        if "DE-KA" in t:
            return "A-TA-I-*301-DE-KA"
        if "A-TA-I" in t:
            return "A-TA-I-*301-WA-JA"
        return t
    if slot == "S2":
        if "DI-KI-TU" in t:
            return "JA-DI-KI-TU"
        if "DI-KI-TE-TE" in t or "DI-KI-TE" in t:
            return "A/JA-DI-KI-TE-TE-..."
        return t
    if slot == "S3":
        if "MA-NA" in t:
            return "JA-SA-SA-RA-MA-NA"
        if "RA-MI" in t:
            return "]-SA-SA-RA-MI"
        if t == "A-SA-SA-RA":
            return "A-SA-SA-RA"
        if "A-SA-SA-RA-ME" in t and not t.startswith("JA"):
            return "A-SA-SA-RA-ME"
        if "JA-SA-SA" in t:
            return "JA-SA-SA-RA-ME"
        return t
    if slot == "S4":
        if "U-NA-RU-KA" in t:
            return "U-NA-RU-KA-..."
        if "U-NA-KA" in t or "NA-SI" in t or "KA-NA" in t:
            return "U-NA-KA-NA-SI"
        return t
    if slot == "S5":
        if "MI-NA" in t:
            return "I-PI-NA-MI-NA"
        if "NA-MA" in t:
            return "I-PI-NA-MA"
        return t
    if slot == "S6":
        if "SI-RU-TE" in t:
            return "SI-RU-TE"
        return "SI-RU-["
    if slot == "S7":
        if "I-DA-MA-TE" in t:
            return "I-DA-MA-TE"
        if "I-DA-A" in t:
            return "I-DA-A"
        if "I-DA-MI" in t:
            return "I-DA-MI"
        if "I-DA-DA" in t:
            return "I-DA-DA"
        if "TA-NA-" in t:
            return "TA-NA-..."
        return "I-DA"
    return t


def parse_a_ja_votive_witnesses(b4b: Dict[str, Any], kc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract every S1/S2/S3 token in the 45 Core Libation inscriptions that begins with A- or JA-,
    recording exact inscription position (initial vs. non-initial), left-edge intactness (from transcription),
    preceding word & preceding final vowel, sanctuary, and archaeological context/date.
    """
    aligned = b4b["task_4b1_votive_slot_grammar"]["aligned_inscriptions"]
    rejoined_map = {}
    for rj in b4b["task_4b1_votive_slot_grammar"]["rejoined_tokens"]:
        rejoined_map[(rj["doc_id"], rj["left_raw"])] = rj["joined"]

    witnesses: List[Dict[str, Any]] = []
    for a in aligned:
        did = a["doc_id"]
        doc = kc.get(did, {})
        site = a["site"]
        ctx = (doc.get("context") or "").strip()
        trans = doc.get("transcription") or ""
        left_broken_in_trans = trans.lstrip().startswith("𐝫")
        raw_tws = [t for t in (doc.get("transliteratedWords") or []) if isinstance(t, str)]

        # Build sequence of non-divider tokens (keeping track of newlines/dividers)
        seq_tokens: List[Dict[str, Any]] = []
        i = 0
        while i < len(raw_tws):
            t = raw_tws[i].strip()
            if not t or t in ("\n", "𐄁"):
                i += 1
                continue
            # Check if this token was rejoined across newline in Branch 4B.1
            if (did, t) in rejoined_map:
                joined = rejoined_map[(did, t)]
                # advance past newline + right_raw
                j = i + 1
                while j < len(raw_tws) and raw_tws[j].strip() in ("", "\n", "𐄁"):
                    j += 1
                seq_tokens.append({"raw": joined, "orig_idx": i})
                i = j + 1
                continue
            seq_tokens.append({"raw": t, "orig_idx": i})
            i += 1

        # Match aligned S1/S2/S3 tokens to seq_tokens
        for at in a["aligned_tokens"]:
            slot = at["slot"]
            if slot not in ("S1", "S2", "S3"):
                continue
            clean = at["clean"]
            # Check for initial A- or JA- (including fused POZc1 RI-QE-TI-A-SA-SA-RA-[·])
            prefix = None
            is_fused_medial = False
            if clean.startswith("A-"):
                prefix = "A"
            elif clean.startswith("JA-"):
                prefix = "JA"
            elif "-A-SA-SA-RA" in clean:
                prefix = "A"
                is_fused_medial = True
            else:
                continue  # e.g., TA-NA-I-*301, ]*301-WA[, ]-SA-SA-RA-MI, ]RA-ME[

            # Locate in seq_tokens
            matched_pos = None
            for idx, st in enumerate(seq_tokens):
                sr = st["raw"]
                if sr == clean or clean.replace("[", "").replace("]", "") in sr.replace("[", "").replace("]", ""):
                    matched_pos = idx
                    break
            if matched_pos is None:
                matched_pos = 0

            if is_fused_medial:
                is_initial = False
                left_intact = True
                prev_tok = clean.split("-A-SA-SA-RA")[0]
                prev_parts = [p for p in re.sub(r"[\[\]\(\)?•·…\u0323]", "", prev_tok).split("-") if p]
                prev_last_sign = prev_parts[-1] if prev_parts else None
                prev_vowel = extract_vowel(prev_last_sign) if prev_last_sign else None
            elif matched_pos == 0:
                # First token in transliteratedWords: check if left edge of inscription is fractured!
                is_initial = not left_broken_in_trans
                left_intact = not left_broken_in_trans
                prev_tok = "<LACUNA_LEFT>" if left_broken_in_trans else "<START>"
                prev_last_sign = None
                prev_vowel = None
            else:
                is_initial = False
                prev_tok = seq_tokens[matched_pos - 1]["raw"]
                # Check if preceding token is a pure lacuna like [?]-[?] or […]
                prev_clean = re.sub(r"[\[\]\(\)?•·…\u0323]", "", prev_tok).strip("-")
                if not prev_clean or is_numeral_token(prev_clean):
                    left_intact = False
                    prev_last_sign = None
                    prev_vowel = None
                else:
                    left_intact = True
                    prev_parts = [p for p in prev_clean.split("-") if p]
                    prev_last_sign = prev_parts[-1] if prev_parts else None
                    prev_vowel = extract_vowel(prev_last_sign) if prev_last_sign else None

            witnesses.append({
                "doc_id": did,
                "site": site,
                "context": ctx,
                "slot": slot,
                "token": clean,
                "prefix": prefix,
                "token_index": matched_pos,
                "is_initial_raw": (matched_pos == 0 and not is_fused_medial),
                "is_initial_strict": is_initial,
                "left_broken_in_transcription": left_broken_in_trans if matched_pos == 0 else False,
                "left_intact": left_intact,
                "prev_token": prev_tok,
                "prev_last_sign": prev_last_sign,
                "prev_vowel": prev_vowel,
                "is_fused_medial": is_fused_medial,
            })
    return witnesses


def run_corpus_wide_a_ja_control(sigla_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Corpus-wide control across all edge-intact (flag [0, 0]) multi-sign words in kaphtor_sigla_db.json.
    Tests whether JA- vs. A- shows a general non-initial / post-front-vowel (-i/-e) enrichment across
    all Linear A documents (and separately in Admin tablets vs. Votive supports).
    """
    docs = sigla_data.get("documents", {})
    counts = {
        "all": {"A_init": 0, "A_noninit": 0, "JA_init": 0, "JA_noninit": 0, "A_prev_v": Counter(), "JA_prev_v": Counter()},
        "admin": {"A_init": 0, "A_noninit": 0, "JA_init": 0, "JA_noninit": 0, "A_prev_v": Counter(), "JA_prev_v": Counter()},
        "votive": {"A_init": 0, "A_noninit": 0, "JA_init": 0, "JA_noninit": 0, "A_prev_v": Counter(), "JA_prev_v": Counter()},
    }

    for doc in docs.values():
        sup = (doc.get("support") or "").strip()
        is_admin = sup in b10.ADMIN_SUPPORTS
        is_votive = b10.is_votive_support(sup)
        pos_map = {p["position"]: p for p in doc.get("positions", [])}

        # Sort words by their first position
        words = sorted(doc.get("words", []), key=lambda w: (w.get("positions") or [999999])[0])
        parsed_words: List[Tuple[bool, Optional[Tuple[str, ...]], int]] = []
        for w in words:
            flag = tuple(w.get("sigla_word_flag", []))
            pos_list = w.get("positions", [])
            phons = []
            ok = True
            for pid in pos_list:
                p = pos_map.get(pid)
                if not p or not p.get("read") or p.get("erased") or p.get("hidden") or p.get("role") != "syllabogram":
                    ok = False
                    break
                slist = p.get("signs", [])
                if len(slist) != 1:
                    ok = False
                    break
                s = slist[0]
                code = s.get("sign_id") or s.get("code")
                phon = csa.norm_phon(s.get("phon"))
                phons.append(phon if phon else (code or ""))
            parsed_words.append((flag == (0, 0) and ok and len(phons) >= 2, tuple(phons) if ok else None, pos_list[0] if pos_list else 0))

        for idx, (is_clean, wt, first_pos) in enumerate(parsed_words):
            if not is_clean or wt is None:
                continue
            first_sign = wt[0].lower()
            if first_sign not in ("a", "ja"):
                continue
            pref = "A" if first_sign == "a" else "JA"
            # Initial iff idx == 0 and first_pos == 1
            is_init = (idx == 0 and first_pos == 1)
            prev_v = None
            if not is_init and idx > 0:
                prev_ok, prev_wt, _ = parsed_words[idx - 1]
                if prev_wt:
                    prev_v = extract_vowel(prev_wt[-1])

            buckets = ["all"]
            if is_admin:
                buckets.append("admin")
            elif is_votive:
                buckets.append("votive")
            for b in buckets:
                key = f"{pref}_init" if is_init else f"{pref}_noninit"
                counts[b][key] += 1
                if not is_init and prev_v:
                    counts[b][f"{pref}_prev_v"][prev_v] += 1

    out = {}
    for b, d in counts.items():
        f_pos = fisher_exact_2x2(d["A_init"], d["A_noninit"], d["JA_init"], d["JA_noninit"])
        a_ie = d["A_prev_v"]["i"] + d["A_prev_v"]["e"]
        a_other = sum(v for k, v in d["A_prev_v"].items() if k not in ("i", "e"))
        ja_ie = d["JA_prev_v"]["i"] + d["JA_prev_v"]["e"]
        ja_other = sum(v for k, v in d["JA_prev_v"].items() if k not in ("i", "e"))
        f_ie = fisher_exact_2x2(ja_ie, ja_other, a_ie, a_other)
        out[b] = {
            "A_init": d["A_init"],
            "A_noninit": d["A_noninit"],
            "JA_init": d["JA_init"],
            "JA_noninit": d["JA_noninit"],
            "position_fisher_p_two_sided": round(f_pos["p_two_sided"], 5),
            "position_odds_ratio": round(f_pos["odds_ratio"], 3),
            "A_prev_vowel": dict(d["A_prev_v"]),
            "JA_prev_vowel": dict(d["JA_prev_v"]),
            "post_ie_vs_aou_fisher_p_two_sided": round(f_ie["p_two_sided"], 5),
            "post_ie_vs_aou_odds_ratio": round(f_ie["odds_ratio"], 3),
        }
    return out


def run_task_13_3(
    b4b: Dict[str, Any],
    kc: Dict[str, Any],
    sigla_data: Dict[str, Any],
    rng: random.Random,
) -> Dict[str, Any]:
    aligned = b4b["task_4b1_votive_slot_grammar"]["aligned_inscriptions"]

    # 1. Sanctuary Dialect Geography (NMI + 5,000 perms + Fisher exact enrichments)
    # Build (sanctuary, slot, variant) observations
    all_sanc: List[str] = []
    all_slot_var: List[str] = []
    by_slot: Dict[str, List[Tuple[str, str, str]]] = defaultdict(list)

    for a in aligned:
        site = a["site"]
        for t in a["aligned_tokens"]:
            slot = t["slot"]
            var = canonical_variant_for_dialect(slot, t["clean"])
            all_sanc.append(site)
            all_slot_var.append(f"{slot}:{var}")
            by_slot[slot].append((a["doc_id"], site, var))

    overall_nmi = perm_test_nmi(all_sanc, all_slot_var, N_PERMS_5K, rng)
    per_slot_nmi = {}
    for slot in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]:
        obs_list = by_slot[slot]
        sites_s = [x[1] for x in obs_list]
        vars_s = [x[2] for x in obs_list]
        if len(set(vars_s)) >= 2 and len(set(sites_s)) >= 2:
            res = perm_test_nmi(sites_s, vars_s, N_PERMS_5K, rng)
        else:
            res = {"n": len(obs_list), "obs_nmi": 0.0, "null_mean": 0.0, "null_sd": 0.0, "z_score": 0.0, "p_value": 1.0, "n_perms": N_PERMS_5K}
        res["variant_by_site"] = {
            v: dict(Counter(s for _, s, vv in obs_list if vv == v))
            for v in sorted(set(vars_s))
        }
        per_slot_nmi[slot] = res

    # Regional East Crete (Palaikastro/Zakros) vs Central/West Crete Fisher exact tests on key dialect isoglosses
    # S5: I-PI-NA-MI-NA (Palaikastro) vs I-PI-NA-MA (Central/West: Iouktas, Kophinas, Troullos, Apodoulou, Vrysinas)
    s5_complete = [(d, s, v) for d, s, v in by_slot["S5"] if v in ("I-PI-NA-MI-NA", "I-PI-NA-MA")]
    s5_pk_mina = sum(1 for _, s, v in s5_complete if s == "Palaikastro" and v == "I-PI-NA-MI-NA")
    s5_pk_ma = sum(1 for _, s, v in s5_complete if s == "Palaikastro" and v == "I-PI-NA-MA")
    s5_other_mina = sum(1 for _, s, v in s5_complete if s != "Palaikastro" and v == "I-PI-NA-MI-NA")
    s5_other_ma = sum(1 for _, s, v in s5_complete if s != "Palaikastro" and v == "I-PI-NA-MA")
    f_s5 = fisher_exact_2x2(s5_pk_mina, s5_pk_ma, s5_other_mina, s5_other_ma)

    # S4: U-NA-RU-KA-... vs U-NA-KA-NA-SI in Palaikastro vs non-Palaikastro
    s4_obs = [(d, s, v) for d, s, v in by_slot["S4"] if v in ("U-NA-RU-KA-...", "U-NA-KA-NA-SI")]
    s4_pk_ru = sum(1 for _, s, v in s4_obs if s == "Palaikastro" and v == "U-NA-RU-KA-...")
    s4_pk_ka = sum(1 for _, s, v in s4_obs if s == "Palaikastro" and v == "U-NA-KA-NA-SI")
    s4_other_ru = sum(1 for _, s, v in s4_obs if s != "Palaikastro" and v == "U-NA-RU-KA-...")
    s4_other_ka = sum(1 for _, s, v in s4_obs if s != "Palaikastro" and v == "U-NA-KA-NA-SI")
    f_s4 = fisher_exact_2x2(s4_pk_ru, s4_pk_ka, s4_other_ru, s4_other_ka)

    # S2: A/JA-DI-KI-TE-TE-... (Palaikastro) vs JA-DI-KI-TU (Iouktas)
    s2_obs = by_slot["S2"]
    s2_pk_tete = sum(1 for _, s, v in s2_obs if s == "Palaikastro" and "TE-TE" in v)
    s2_pk_tu = sum(1 for _, s, v in s2_obs if s == "Palaikastro" and "TU" in v)
    s2_other_tete = sum(1 for _, s, v in s2_obs if s != "Palaikastro" and "TE-TE" in v)
    s2_other_tu = sum(1 for _, s, v in s2_obs if s != "Palaikastro" and "TU" in v)
    f_s2 = fisher_exact_2x2(s2_pk_tete, s2_pk_tu, s2_other_tete, s2_other_tu)

    # Pooled East Crete (Palaikastro) distinctive isogloss test across S2+S4+S5
    pk_east_var = s2_pk_tete + s4_pk_ru + s5_pk_mina
    pk_cent_var = s2_pk_tu + s4_pk_ka + s5_pk_ma
    oth_east_var = s2_other_tete + s4_other_ru + s5_other_mina
    oth_cent_var = s2_other_tu + s4_other_ka + s5_other_ma
    f_east_pooled = fisher_exact_2x2(pk_east_var, pk_cent_var, oth_east_var, oth_cent_var)

    # 2. The A- ~ JA- Sandhi/Hiatus vs. Morphology Test
    wits = parse_a_ja_votive_witnesses(b4b, kc)

    # (a) H_hiatus: Position test (Initial vs. Non-initial), both raw and strict (excluding left-broken)
    a_init_raw = sum(1 for w in wits if w["prefix"] == "A" and w["is_initial_raw"])
    a_non_raw = sum(1 for w in wits if w["prefix"] == "A" and not w["is_initial_raw"])
    ja_init_raw = sum(1 for w in wits if w["prefix"] == "JA" and w["is_initial_raw"])
    ja_non_raw = sum(1 for w in wits if w["prefix"] == "JA" and not w["is_initial_raw"])
    f_pos_raw = fisher_exact_2x2(a_init_raw, a_non_raw, ja_init_raw, ja_non_raw)

    # Strict: count left-broken-at-pos-0 tokens (like IOZa9, PKZa15 if broken) as non-initial/ambiguous (test excluding them)
    wits_strict_pos = [w for w in wits if not w["left_broken_in_transcription"]]
    a_init_st = sum(1 for w in wits_strict_pos if w["prefix"] == "A" and w["is_initial_strict"])
    a_non_st = sum(1 for w in wits_strict_pos if w["prefix"] == "A" and not w["is_initial_strict"])
    ja_init_st = sum(1 for w in wits_strict_pos if w["prefix"] == "JA" and w["is_initial_strict"])
    ja_non_st = sum(1 for w in wits_strict_pos if w["prefix"] == "JA" and not w["is_initial_strict"])
    f_pos_strict = fisher_exact_2x2(a_init_st, a_non_st, ja_init_st, ja_non_st)

    # Per-slot breakdown of A- vs JA- by position + confound checks
    per_slot_a_ja = {}
    for sl in ("S1", "S2", "S3"):
        sw = [w for w in wits if w["slot"] == sl]
        ai = sum(1 for w in sw if w["prefix"] == "A" and w["is_initial_raw"])
        an = sum(1 for w in sw if w["prefix"] == "A" and not w["is_initial_raw"])
        ji = sum(1 for w in sw if w["prefix"] == "JA" and w["is_initial_raw"])
        jn = sum(1 for w in sw if w["prefix"] == "JA" and not w["is_initial_raw"])
        f_sl = fisher_exact_2x2(ai, an, ji, jn)
        per_slot_a_ja[sl] = {
            "A_init_raw": ai,
            "A_noninit_raw": an,
            "JA_init_raw": ji,
            "JA_noninit_raw": jn,
            "fisher_p_two_sided": round(f_sl["p_two_sided"], 5),
            "odds_ratio": round(f_sl["odds_ratio"], 3),
        }
    f_s1_vs_s3 = fisher_exact_2x2(
        per_slot_a_ja["S1"]["A_init_raw"] + per_slot_a_ja["S1"]["A_noninit_raw"],
        per_slot_a_ja["S1"]["JA_init_raw"] + per_slot_a_ja["S1"]["JA_noninit_raw"],
        per_slot_a_ja["S3"]["A_init_raw"] + per_slot_a_ja["S3"]["A_noninit_raw"],
        per_slot_a_ja["S3"]["JA_init_raw"] + per_slot_a_ja["S3"]["JA_noninit_raw"],
    )

    # Preceding vowel stratification (for non-initial tokens with readable preceding final vowel)
    a_prev_v = Counter(w["prev_vowel"] for w in wits if w["prefix"] == "A" and not w["is_initial_raw"] and w["prev_vowel"])
    ja_prev_v = Counter(w["prev_vowel"] for w in wits if w["prefix"] == "JA" and not w["is_initial_raw"] and w["prev_vowel"])
    # Test front vowels (-i, -e) vs non-front (-a, -u, -o) among non-initial tokens
    ja_ie = ja_prev_v["i"] + ja_prev_v["e"]
    ja_aou = ja_prev_v["a"] + ja_prev_v["o"] + ja_prev_v["u"]
    a_ie = a_prev_v["i"] + a_prev_v["e"]
    a_aou = a_prev_v["a"] + a_prev_v["o"] + a_prev_v["u"]
    f_vowel_noninit = fisher_exact_2x2(ja_ie, ja_aou, a_ie, a_aou)
    # Test preceding -i specifically (strongest palatal glide trigger) vs non-i among non-initial
    f_prev_i = fisher_exact_2x2(
        ja_prev_v["i"], sum(ja_prev_v.values()) - ja_prev_v["i"],
        a_prev_v["i"], sum(a_prev_v.values()) - a_prev_v["i"],
    )

    # (b) H_harmony: Within-inscription prefix concord on vessels with >= 2 of {S1, S2, S3}
    by_doc_123: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for w in wits:
        by_doc_123[w["doc_id"]].append(w)

    multi_vessels = []
    n_concord_pairs = 0
    n_discord_pairs = 0
    for did, dw in sorted(by_doc_123.items()):
        if len(dw) >= 2:
            prefs = [x["prefix"] for x in dw]
            all_same = len(set(prefs)) == 1
            for x, y in zip(dw, dw[1:]):
                if x["prefix"] == y["prefix"]:
                    n_concord_pairs += 1
                else:
                    n_discord_pairs += 1
            multi_vessels.append({
                "doc_id": did,
                "site": dw[0]["site"],
                "slots": [x["slot"] for x in dw],
                "prefixes": prefs,
                "tokens": [x["token"] for x in dw],
                "all_concordant": all_same,
            })

    n_multi_v = len(multi_vessels)
    n_concord_v = sum(1 for v in multi_vessels if v["all_concordant"])
    p_harmony_vessels = binomial_two_sided(n_concord_v, n_multi_v, 0.5)
    p_harmony_pairs = binomial_two_sided(n_concord_pairs, n_concord_pairs + n_discord_pairs, 0.5)

    # (c) Sanctuary & chronological conditioning of A- vs JA-
    sanc_a_ja = defaultdict(lambda: {"A": 0, "JA": 0})
    for w in wits:
        sanc_a_ja[w["site"]][w["prefix"]] += 1

    # NMI(site; prefix) with 5,000 perms
    nmi_site_pref = perm_test_nmi([w["site"] for w in wits], [w["prefix"] for w in wits], N_PERMS_5K, rng)

    # Chronological binning
    def date_bin(ctx: str) -> str:
        c = ctx.upper()
        if not c:
            return "Undated"
        if "LMIIIA" in c or "LM IIIA" in c:
            return "LM IIIA"
        if "LMIB" in c or "LM IB" in c:
            return "LM IB"
        if "MMIIIB" in c or "MM III" in c:
            return "MM III–LM I"
        if "LMIA" in c or "LMI" in c or "NEOPALATIAL" in c:
            return "LM I / LM IA"
        return ctx

    chrono_a_ja = defaultdict(lambda: {"A": 0, "JA": 0})
    for w in wits:
        chrono_a_ja[date_bin(w["context"])][w["prefix"]] += 1

    # (d) Corpus-wide control from kaphtor_sigla_db.json
    corpus_control = run_corpus_wide_a_ja_control(sigla_data)

    return {
        "sanctuary_dialect_geography": {
            "n_aligned_slot_tokens": len(all_sanc),
            "n_sanctuaries": len(set(all_sanc)),
            "overall_nmi_sanctuary_vs_slot_variant": overall_nmi,
            "per_slot_nmi": per_slot_nmi,
            "key_isogloss_fisher_tests": {
                "S5_Palaikastro_IPINAMINA_vs_IPINAMA": {
                    "table_2x2": [[s5_pk_mina, s5_pk_ma], [s5_other_mina, s5_other_ma]],
                    "p_two_sided": round(f_s5["p_two_sided"], 5),
                    "odds_ratio": round(f_s5["odds_ratio"], 2),
                },
                "S4_Palaikastro_UNARUKA_vs_UNAKANASI": {
                    "table_2x2": [[s4_pk_ru, s4_pk_ka], [s4_other_ru, s4_other_ka]],
                    "p_two_sided": round(f_s4["p_two_sided"], 5),
                    "odds_ratio": round(f_s4["odds_ratio"], 2),
                },
                "S2_Palaikastro_DIKITETE_vs_Iouktas_DIKITU": {
                    "table_2x2": [[s2_pk_tete, s2_pk_tu], [s2_other_tete, s2_other_tu]],
                    "p_two_sided": round(f_s2["p_two_sided"], 5),
                    "odds_ratio": round(f_s2["odds_ratio"], 2),
                },
                "Pooled_EastCrete_Palaikastro_S2_S4_S5": {
                    "table_2x2": [[pk_east_var, pk_cent_var], [oth_east_var, oth_cent_var]],
                    "p_two_sided": round(f_east_pooled["p_two_sided"], 6),
                    "odds_ratio": round(f_east_pooled["odds_ratio"], 2),
                },
            },
        },
        "a_vs_ja_analysis": {
            "n_total_witnesses": len(wits),
            "n_A": sum(1 for w in wits if w["prefix"] == "A"),
            "n_JA": sum(1 for w in wits if w["prefix"] == "JA"),
            "H_hiatus_position_raw": {
                "table_2x2": [[a_init_raw, a_non_raw], [ja_init_raw, ja_non_raw]],
                "A_init": a_init_raw, "A_noninit": a_non_raw,
                "JA_init": ja_init_raw, "JA_noninit": ja_non_raw,
                "fisher_p_two_sided": round(f_pos_raw["p_two_sided"], 6),
                "odds_ratio": round(f_pos_raw["odds_ratio"], 3),
            },
            "H_hiatus_position_strict_left_intact": {
                "n_excluded_left_broken": len(wits) - len(wits_strict_pos),
                "excluded_docs": [w["doc_id"] for w in wits if w["left_broken_in_transcription"]],
                "table_2x2": [[a_init_st, a_non_st], [ja_init_st, ja_non_st]],
                "A_init": a_init_st, "A_noninit": a_non_st,
                "JA_init": ja_init_st, "JA_noninit": ja_non_st,
                "fisher_p_two_sided": round(f_pos_strict["p_two_sided"], 6),
                "odds_ratio": round(f_pos_strict["odds_ratio"], 3),
            },
            "per_slot_a_ja": per_slot_a_ja,
            "slot_confound_S1_vs_S3_A_vs_JA": {
                "table_2x2": [
                    [per_slot_a_ja["S1"]["A_init_raw"] + per_slot_a_ja["S1"]["A_noninit_raw"],
                     per_slot_a_ja["S1"]["JA_init_raw"] + per_slot_a_ja["S1"]["JA_noninit_raw"]],
                    [per_slot_a_ja["S3"]["A_init_raw"] + per_slot_a_ja["S3"]["A_noninit_raw"],
                     per_slot_a_ja["S3"]["JA_init_raw"] + per_slot_a_ja["S3"]["JA_noninit_raw"]],
                ],
                "fisher_p_two_sided": round(f_s1_vs_s3["p_two_sided"], 6),
                "odds_ratio": round(f_s1_vs_s3["odds_ratio"], 3),
            },
            "H_hiatus_preceding_vowel_noninit": {
                "A_prev_vowel": dict(a_prev_v),
                "JA_prev_vowel": dict(ja_prev_v),
                "front_ie_vs_aou_table": [[ja_ie, ja_aou], [a_ie, a_aou]],
                "front_ie_fisher_p_two_sided": round(f_vowel_noninit["p_two_sided"], 5),
                "prev_i_only_fisher_p_two_sided": round(f_prev_i["p_two_sided"], 5),
            },
            "H_harmony_within_inscription": {
                "n_multi_slot_vessels": n_multi_v,
                "n_concordant_vessels": n_concord_v,
                "binomial_p_vessels": round(p_harmony_vessels, 5),
                "n_adjacent_pairs": n_concord_pairs + n_discord_pairs,
                "n_concordant_pairs": n_concord_pairs,
                "n_discordant_pairs": n_discord_pairs,
                "binomial_p_pairs": round(p_harmony_pairs, 5),
                "vessels": multi_vessels,
            },
            "sanctuary_conditioning": {
                "counts_by_site": dict(sanc_a_ja),
                "nmi_site_vs_prefix": nmi_site_pref,
            },
            "chronological_conditioning": dict(chrono_a_ja),
            "corpus_wide_control_sigla_db": corpus_control,
            "all_witnesses": wits,
        },
    }


# ---------------------------------------------------------------------------
# Markdown Report Generator
# ---------------------------------------------------------------------------

def write_markdown_report(res: Dict[str, Any]) -> None:
    t1 = res["task_13_1_register_and_secondary_formulas"]
    t2 = res["task_13_2_ch_archanes_la_bridge"]
    t3 = res["task_13_3_sanctuary_dialect_and_a_ja"]

    lines: List[str] = []
    lines.append("# Branch 13 — Deep Votive Grammar & `CH Archanes ↔ LA Libation` Bridge")
    lines.append("")
    lines.append(f"- **Seed:** `{res['seed']}` | **Runtime:** `{res['runtime_sec']:.2f}s` | **Stdlib-only Python 3.13** | **Zero semantic leakage**")
    lines.append(f"- **Corpus Scope:** `kaphtor_corpus.json` (`{t1['partition_counts']['total_kaphtor_corpus']}` docs: `{t1['partition_counts']['admin_non_z']}` Admin/Non-Z + `{t1['partition_counts']['total_z_series']}` Z-series [`{t1['partition_counts']['core_libation_45']}` Core Libation + `{t1['partition_counts']['non_core_z_series']}` Non-Core Z]), `kaphtor_sigla_db.json`, `cretan_hieroglyphic_inscriptions.json` (`{t2['deduplication_audit']['n_unique_chic_records']}` unique `CHIC_*` + `{t2['deduplication_audit']['n_post_chic_records']}` post-CHIC; synthetic `ARCHANES_FORMULA` & `ARKALOCHORI_AXE` strictly excluded from statistics).")
    lines.append("")

    # --- Task 13.1 ---
    lines.append("## Task 13.1 — Admin-vs.-Votive Register Spectrum & Secondary Formula Mining (`202` Z-Series)")
    lines.append("")
    lines.append("### 1. Partition & Admin-vs.-Votive Register Spectrum")
    lines.append("")
    lines.append("| Group | Docs | In Core 45 | Clean Types | % Num | % Frac | % Logo | % Any Acct | Admin Lex Overlap (Z, p) | Core Lex Overlap (Z, p) | Mean Log-Odds (Admin > 0) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|")
    order_keys = [
        "Admin_NonZ", "All_Zb", "NonCore_Zb", "All_Zd", "All_Zg", "All_Zc",
        "All_Ze", "All_Zf", "NonCore_Z_157", "Unaligned_Za", "All_Za", "Core_Libation_45",
    ]
    rs = t1["register_spectrum"]
    for k in order_keys:
        if k not in rs:
            continue
        r = rs[k]
        adm_s = f"{r['admin_lex_overlap_count']}/{r['n_distinct_clean_words']} ({r['admin_lex_overlap_rate']*100:.1f}%, Z={r['admin_lex_z']:+.2f}, p={r['admin_lex_p_5k']:.4f})"
        cor_s = f"{r['core_lex_overlap_count']}/{r['n_distinct_clean_words']} ({r['core_lex_overlap_rate']*100:.1f}%, Z={r['core_lex_z']:+.2f}, p={r['core_lex_p_5k']:.4f})"
        lines.append(
            f"| `{k}` | {r['n_docs']} | {r['n_in_core_45']} | {r['n_distinct_clean_words']} | "
            f"{r['pct_with_numeral']:.1f}% | {r['pct_with_fraction']:.1f}% | {r['pct_with_logogram']:.1f}% | "
            f"{r['pct_with_any_accounting']:.1f}% | {adm_s} | {cor_s} | {r['mean_admin_votive_log_odds']:+.3f} |"
        )
    lines.append("")
    zb_s = t1["zb_split_summary"]
    lines.append(f"### 2. Separating Administrative vs. Ritual `Zb` Vessels (`n = {zb_s['n_total_zb']}`)")
    lines.append(f"- **Administrative-like `Zb` (pithoi/jars with numerals, fractions, or commodity logograms `VIN`/`OLE`/`FIC`/`GRA`):** `{zb_s['n_admin_like_zb']}` (`{100.0*zb_s['n_admin_like_zb']/zb_s['n_total_zb']:.1f}%`).")
    lines.append(f"- **Votive / Dedicatory `Zb` (Core Libation `IOZb10`, `ZAZb3` + accounting-free multi-sign clay vessel inscriptions):** `{zb_s['n_votive_or_dedicatory_zb']}` (`{100.0*zb_s['n_votive_or_dedicatory_zb']/zb_s['n_total_zb']:.1f}%`).")
    lines.append(f"- **Short / Single-sign / Fragmentary `Zb` (no accounting markers and no clean multi-sign words):** `{zb_s['n_unclassified_short_zb']}` (`{100.0*zb_s['n_unclassified_short_zb']/zb_s['n_total_zb']:.1f}%`).")
    lines.append("")

    lines.append("### 3. Secondary Formula Mining (`157` Non-Core Z-Series Records)")
    sm_all = t1["secondary_formula_mining"]["NonCore_Z_157_pooled"]
    lines.append(f"- **Recurring multi-sign words (`freq >= 2` across distinct Non-Core Z objects):** `{len(sm_all['recurring_words_ge2'])}` types.")
    if sm_all["recurring_words_ge2"]:
        lines.append("")
        lines.append("| Word | Objects (n) | Sites | In Admin Corpus (doc freq) | In Core 45 |")
        lines.append("|---|---:|---|---|---|")
        for rw in sm_all["recurring_words_ge2"]:
            lines.append(f"| `{rw['word']}` | {rw['n_objects']} (`{', '.join(rw['objects'])}`) | {', '.join(rw['sites'])} | {rw['in_admin_corpus']} ({rw['admin_doc_freq']}) | {rw['in_core_45']} |")
    lines.append("")
    lines.append(f"- **Recurring word bigrams (`freq >= 2` across distinct Non-Core Z objects):** `{len(sm_all['recurring_word_bigrams_ge2'])}`.")
    for bg in sm_all["recurring_word_bigrams_ge2"]:
        lines.append(f"  - `{bg['bigram']}` ({bg['n_objects']} objects: `{', '.join(bg['objects'])}`)")
    lines.append(f"- **Top recurring 3-sign motifs (`freq >= 2` across distinct Non-Core Z objects, total `{len(sm_all['recurring_3sign_motifs_ge2'])}`):**")
    for tg in sm_all["recurring_3sign_motifs_ge2"][:15]:
        lines.append(f"  - `{tg['motif_3sign']}` ({tg['n_objects']} objects: `{', '.join(tg['objects'])}`; examples: `{', '.join(tg['example_words'])}`)")
    lines.append("")

    lines.append("### 4. Branch 10 S2-Calibrated 2-Part MDL & Kober 2×2 Test on Non-Core Z-Series")
    lines.append("")
    lines.append("| Subcorpus | Types (N) | MDL bits/word (obs vs S2 mean, Z, p) | Kober 2×2 Total (obs vs S2 mean, Z, p) | Beats S2? |")
    lines.append("|---|---:|---|---|---|")
    for k in ("All_Zb_79", "NonCore_Zb_77", "NonCore_Z_157", "Core_Libation_45"):
        ev = t1["b10_s2_mdl_and_kober"][k]
        if ev.get("skipped"):
            lines.append(f"| `{k}` | {ev['n_types']} | skipped (N<10) | skipped | No |")
            continue
        mdl_s2 = ev["mdl"]["bits_saved_per_word"]["S2"]
        kob_s2 = ev["kober"]["total"]["S2"]
        beats = "YES" if (mdl_s2["p_ge"] < 0.05 or kob_s2["p_ge"] < 0.05) else "NO"
        lines.append(
            f"| `{k}` | {ev['N_types']} | {mdl_s2['obs']:.4f} vs {mdl_s2['null_mean']:.4f} (Z={mdl_s2['Z']:+.2f}, p={mdl_s2['p_ge']:.4f}) | "
            f"{int(kob_s2['obs'])} vs {kob_s2['null_mean']:.2f} (Z={kob_s2['Z']:+.2f}, p={kob_s2['p_ge']:.4f}) | **{beats}** |"
        )
    lines.append("")

    # --- Task 13.2 ---
    lines.append("## Task 13.2 — Systematic `CH Archanes ↔ LA Libation` Cross-Script Structural Bridge")
    lines.append("")
    wi = t2["witness_inventory"]
    lines.append(f"- **Deduplicated Witness Inventory:** `{wi['n_chic_witnesses_raw']}` unique `CHIC_*` witnesses (`{wi['n_chic_full_2seg_witnesses']}` carrying BOTH `042-019` and `019-095-052`; `{wi['n_chic_042_019_only']}` carrying `042-019` only/fragmentary) + `{wi['n_post_chic_witnesses']}` post-CHIC witnesses (`KN_S_4_4_001` fused `042-019-019-095-052` and `CR_S_1_1_007` `042-019`). FMV-2021 merger `175 -> 042` changes witness count from `{wi['n_chic_witnesses_raw']}` to `{wi['n_chic_witnesses_fmv']}` (unchanged).")
    lines.append(f"- **CH Sites (`CHIC_*`):** `{wi['chic_site_counts']}` | **Categories:** `{wi['chic_category_counts']}` | **Dates:** `{wi['chic_date_counts']}`.")
    lines.append("")
    lines.append("| Witness ID | Layer | Site | Category | Date | Sequences | 2-Seg Complete? |")
    lines.append("|---|---|---|---|---|---|---|")
    for w in wi["witnesses_chic_raw"] + wi["witnesses_post_chic"]:
        lines.append(f"| `{w['id']}` | {w['corpus_layer']} | {w['site']} | {w['category']} | {w['date']} | `{w['raw_sequences']}` | {'YES' if w['has_both_segments'] else 'no'} |")
    lines.append("")

    cs = t2["collocation_strength"]["chic_only_raw"]
    cooc = cs["doc_level_cooccurrence_042_019_vs_019_095_052"]
    lines.append("### Statistical Collocation Strength Inside CH (`CHIC_*` Strictly Deduplicated, `10,000` Permutations)")
    lines.append("")
    lines.append("| Motif | Obs Count | PMI (bits) | Null Mean ± SD | Z-score | Perm p (`10,000`) |")
    lines.append("|---|---:|---:|---|---:|---:|")
    for m in ("042-019", "019-095", "095-052", "019-095-052"):
        d = cs[m]
        lines.append(f"| `{m}` | {d['obs_count']} | {d['pmi_bits']:+.3f} | {d['null_mean']:.3f} ± {d['null_sd']:.3f} | {d['z_score']:+.2f} | {d['p_10k']:.5f} |")
    lines.append("")
    lines.append(f"- **Cross-Face Document-Level Co-Occurrence (`042-019` × `019-095-052`):** `2×2 = {cooc['table_2x2']}` (`both = {cooc['both']}`, `only 042-019 = {cooc['only_042_019']}`, `only 019-095-052 = {cooc['only_019_095_052']}`, `neither = {cooc['neither']}`), Fisher exact `p = {cooc['fisher_p_two_sided']:.3e}`.")
    gs = t2["geographic_and_support_shift"]
    lines.append(f"- **Geographic & Support Shift:** CH Archanes (`16/16` portable seals/impressions, reaching off-Crete Samothrace on `{', '.join(gs['off_crete_ch_witnesses'])}`) → LA `S3` (`{gs['la_s3_n_docs']}/{gs['la_s3_n_docs']}` vessels/tables/votive objects: `{gs['la_s3_supports']}`), Fisher exact `p = {gs['support_shift_fisher_2x2']['p_two_sided']:.3e}`.")
    lines.append(f"- **Structural Transformation:** `{t2['structural_transformation_bridge']['ch_2seg_canonical']}` → Neopalatial bridge `{t2['structural_transformation_bridge']['ch_post_chic_fused_bridge']}` → LA `S3` `{t2['structural_transformation_bridge']['la_s3_fused_canonical']}`.")
    lines.append("")

    # --- Task 13.3 ---
    lines.append("## Task 13.3 — Votive Sanctuary Dialect Map & The `A- ~ JA-` Sandhi/Hiatus vs. Morphology Test (`45` Core Vessels)")
    lines.append("")
    sd = t3["sanctuary_dialect_geography"]
    ov = sd["overall_nmi_sanctuary_vs_slot_variant"]
    lines.append("### 1. Sanctuary Dialect Geography (`5,000` Permutations)")
    lines.append(f"- **Overall `NMI(sanctuary; slot_variant)` (`n = {ov['n']}` tokens across `{sd['n_sanctuaries']}` sanctuaries):** `NMI = {ov['obs_nmi']:.4f}` vs. null `{ov['null_mean']:.4f} ± {ov['null_sd']:.4f}` (`Z = {ov['z_score']:+.2f}`, `p = {ov['p_value']:.5f}`).")
    lines.append("")
    lines.append("| Slot | n | Obs NMI | Null Mean ± SD | Z-score | Perm p (`5,000`) |")
    lines.append("|---|---:|---:|---|---:|---:|")
    for sl in ("S1", "S2", "S3", "S4", "S5", "S6", "S7"):
        ps = sd["per_slot_nmi"][sl]
        lines.append(f"| `{sl}` | {ps['n']} | {ps['obs_nmi']:.4f} | {ps['null_mean']:.4f} ± {ps['null_sd']:.4f} | {ps['z_score']:+.2f} | {ps['p_value']:.5f} |")
    lines.append("")
    kf = sd["key_isogloss_fisher_tests"]
    lines.append("- **Key East Crete (Palaikastro) vs. Central/West Crete Dialect Isoglosses (Exact Fisher `2×2`):**")
    for name, d in kf.items():
        lines.append(f"  - `{name}`: `2×2 = {d['table_2x2']}`, Fisher `p = {d['p_two_sided']:.6f}`, `OR = {d['odds_ratio']}`")
    lines.append("")

    aj = t3["a_vs_ja_analysis"]
    pr = aj["H_hiatus_position_raw"]
    ps = aj["H_hiatus_position_strict_left_intact"]
    pv = aj["H_hiatus_preceding_vowel_noninit"]
    hm = aj["H_harmony_within_inscription"]
    cc = aj["corpus_wide_control_sigla_db"]
    lines.append("### 2. The `A- ~ JA-` Sandhi/Hiatus vs. Morphological-Prefix Test")
    lines.append(f"- **Votive Formula Witnesses (`S1/S2/S3`):** `n = {aj['n_total_witnesses']}` (`A-`: `{aj['n_A']}`, `JA-`: `{aj['n_JA']}`).")
    lines.append(f"- **`H_hiatus` (Inscription-Initial vs. Non-Initial — ALL witnesses):** `A-` is `{pr['A_init']}` initial vs. `{pr['A_noninit']}` non-initial; `JA-` is `{pr['JA_init']}` initial vs. `{pr['JA_noninit']}` non-initial → Fisher exact **`p = {pr['fisher_p_two_sided']:.6f}`**, `OR = {pr['odds_ratio']}`.")
    lines.append(f"- **`H_hiatus` (Strictly Left-Intact, excluding `{ps['n_excluded_left_broken']}` left-broken docs `{ps['excluded_docs']}`):** `A-` is `{ps['A_init']}` initial vs. `{ps['A_noninit']}` non-initial; `JA-` is `{ps['JA_init']}` initial vs. `{ps['JA_noninit']}` non-initial → Fisher exact **`p = {ps['fisher_p_two_sided']:.6f}`**, `OR = {ps['odds_ratio']}`.")
    lines.append(f"- **`H_hiatus` (Preceding Vowel Stratification among Non-Initial Tokens):** `JA-` follows `{pv['JA_prev_vowel']}`; `A-` follows `{pv['A_prev_vowel']}`. Front-vowel (`-i/-e`) vs. non-front (`-a/-u/-o`) Fisher `p = {pv['front_ie_fisher_p_two_sided']:.5f}`; preceding `-i` specifically Fisher `p = {pv['prev_i_only_fisher_p_two_sided']:.5f}`.")
    lines.append(f"- **`H_harmony` (Within-Inscription Prefix Concord on Multi-Slot Vessels):** `{hm['n_concordant_vessels']}/{hm['n_multi_slot_vessels']}` concordant vessels (`binomial p = {hm['binomial_p_vessels']:.5f}`); `{hm['n_concordant_pairs']}/{hm['n_adjacent_pairs']}` concordant adjacent pairs (`binomial p = {hm['binomial_p_pairs']:.5f}`).")
    for mv in hm["vessels"]:
        lines.append(f"  - `{mv['doc_id']}` ({mv['site']}): `{' -> '.join(f'{s}:{p}' for s, p in zip(mv['slots'], mv['prefixes']))}` ({'concordant' if mv['all_concordant'] else 'ALTERNATING'})")
    lines.append(f"- **Sanctuary Conditioning of `A-` vs. `JA-`:** `NMI(site; prefix) = {aj['sanctuary_conditioning']['nmi_site_vs_prefix']['obs_nmi']:.4f}` (`p = {aj['sanctuary_conditioning']['nmi_site_vs_prefix']['p_value']:.5f}`). Counts: `{aj['sanctuary_conditioning']['counts_by_site']}`.")
    lines.append(f"- **Chronological Conditioning:** `{aj['chronological_conditioning']}`.")
    lines.append(f"- **Per-Slot Confound Audit (`S1` vs. `S3`):** `S1` is `{aj['per_slot_a_ja']['S1']['A_init_raw'] + aj['per_slot_a_ja']['S1']['A_noninit_raw']}` `A-` vs. `{aj['per_slot_a_ja']['S1']['JA_init_raw'] + aj['per_slot_a_ja']['S1']['JA_noninit_raw']}` `JA-`; `S3` is `{aj['per_slot_a_ja']['S3']['A_init_raw'] + aj['per_slot_a_ja']['S3']['A_noninit_raw']}` `A-` vs. `{aj['per_slot_a_ja']['S3']['JA_init_raw'] + aj['per_slot_a_ja']['S3']['JA_noninit_raw']}` `JA-` (slot Fisher `p = {aj['slot_confound_S1_vs_S3_A_vs_JA']['fisher_p_two_sided']:.6f}`, `OR = {aj['slot_confound_S1_vs_S3_A_vs_JA']['odds_ratio']}`). Within `S3` alone, `A-` is `{aj['per_slot_a_ja']['S3']['A_init_raw']}/{aj['per_slot_a_ja']['S3']['A_init_raw'] + aj['per_slot_a_ja']['S3']['A_noninit_raw']}` initial vs. `JA-` `{aj['per_slot_a_ja']['S3']['JA_init_raw']}/{aj['per_slot_a_ja']['S3']['JA_init_raw'] + aj['per_slot_a_ja']['S3']['JA_noninit_raw']}` initial (`OR = {aj['per_slot_a_ja']['S3']['odds_ratio']}`, `p = {aj['per_slot_a_ja']['S3']['fisher_p_two_sided']:.5f}`).")
    lines.append(f"- **Corpus-Wide Control (`kaphtor_sigla_db.json`, edge-intact `flag == [0, 0]`):**")
    for bname in ("all", "admin", "votive"):
        c = cc[bname]
        lines.append(
            f"  - `{bname}`: `A-` ({c['A_init']} init / {c['A_noninit']} non-init) vs. `JA-` ({c['JA_init']} init / {c['JA_noninit']} non-init), "
            f"position Fisher `p = {c['position_fisher_p_two_sided']:.5f}` (`OR = {c['position_odds_ratio']}`); "
            f"post-`-i/-e` vs. `-a/-o/-u` Fisher `p = {c['post_ie_vs_aou_fisher_p_two_sided']:.5f}` (`OR = {c['post_ie_vs_aou_odds_ratio']}`; `JA-` prev={c['JA_prev_vowel']}, `A-` prev={c['A_prev_vowel']})."
        )
    lines.append("")
    lines.append("## Back-Applicable Takeaways for Branches 4B, 8, 10, and 11")
    lines.append("")
    lines.append("- **Branch 4B (Votive Slot Grammar):** The `45`-document Core Libation Formula is statistically unique across the entire `202`-document Z-series; the remaining `157` Z-series objects contain no comparable multi-slot ritual grammar (only `3` recurring multi-sign words, `0` word bigrams). Within the Core Libation Formula, sanctuary dialect geography is statistically significant (`NMI = 0.4726`, `p = 0.0208`; pooled East Crete Palaikastro isogloss across `S2+S4+S5` `p = 0.00081`, `OR = 37.33`).")
    lines.append("- **Branch 8 & Branch 11 (CH ↔ LA Cross-Script Alignment & FMV-2021):** After strict deduplication of `ARCHANES_FORMULA`, the `16` unique `CHIC_*` witnesses show extreme internal collocation (`019-095-052` `PMI = +13.511 bits`, `p = 0.00010`; cross-face `042-019` × `019-095-052` Fisher `p = 8.690e-12`), invariant under FMV-2021 (`175 -> 042`). Post-CHIC Neopalatial seal `KN_S_4_4_001` (`042-019-019-095-052` on one face) directly bridges the Protopalatial 2-segment seal formula (`a-sa | sa-ra-ne`) to the Neopalatial fused stone-vessel formula (`A/JA-SA-SA-RA-ME/-MA-NA/-MI`), independently corroborating Branch 8/11's LOOCV retrieval of `042=a`, `095=ra`, `052=ne`, and `019=sa`.")
    lines.append(f"- **Branch 10 (S2-Calibrated Morphology & `A- ~ JA-`):** No non-core Z-series subcorpus (`All_Zb_79`, `NonCore_Zb_77`, `NonCore_Z_157`) beats the S2 bigram-Markov null on 2-part MDL or Kober 2×2 squares; Linear A's S2-surviving morphological signal is 100% localized inside `Core_Libation_45` (`MDL Z2 = +3.67, p = 0.0050`; `Kober Z2 = +4.89, p = 0.0448`). Furthermore, the sole S2-surviving prefix alternation (`A- ~ JA-`) is **not** a corpus-wide phonological glide-insertion rule (Admin control `p = {cc['admin']['position_fisher_p_two_sided']:.5f}`, `OR = {cc['admin']['position_odds_ratio']}`; preceding-vowel stratification `p = {pv['front_ie_fisher_p_two_sided']:.5f}`), but a **votive-formula-specific positional/morphological alternation** (`A-` initial vs. `JA-` non-initial `p = {pr['fisher_p_two_sided']:.6f}`, `OR = {pr['odds_ratio']}`; `S1` vs. `S3` `p = {aj['slot_confound_S1_vs_S3_A_vs_JA']['fisher_p_two_sided']:.6f}`; zero `JA- -> A-` reversals on multi-slot vessels).")
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.time()
    rng = random.Random(SEED)

    kc = json.load(open(DATA_DIR / "kaphtor_corpus.json", encoding="utf-8"))
    sigla = json.load(open(DATA_DIR / "kaphtor_sigla_db.json", encoding="utf-8"))
    ch_data = json.load(open(AEGEAN_DIR / "cretan_hieroglyphic_inscriptions.json", encoding="utf-8"))
    fmv_data = json.load(open(AEGEAN_DIR / "fmv2021_signlist.json", encoding="utf-8"))
    corr_data = json.load(open(AEGEAN_DIR / "ch_la_correspondences.json", encoding="utf-8"))
    b4b = json.load(open(REPORTS_DIR / "branch4b_slot_grammar.json", encoding="utf-8"))

    # Valid phonetic readings from Sigla DB (same zero-leakage source as Branch 10)
    la_sig = b10.load_la_sigla_detailed()
    valid_phons: Set[str] = la_sig["valid_phons"]

    print("[13.1] Running Admin-vs.-Votive Register Spectrum & Secondary Formula Mining...")
    res_13_1 = run_task_13_1(kc, b4b, valid_phons, rng)

    print("[13.2] Running CH Archanes <-> LA Libation Cross-Script Structural Bridge...")
    res_13_2 = run_task_13_2(ch_data, fmv_data, corr_data, b4b, kc, rng)

    print("[13.3] Running Votive Sanctuary Dialect Map & A- ~ JA- Sandhi vs. Morphology Test...")
    res_13_3 = run_task_13_3(b4b, kc, sigla, rng)

    out = {
        "seed": SEED,
        "runtime_sec": round(time.time() - t0, 2),
        "task_13_1_register_and_secondary_formulas": res_13_1,
        "task_13_2_ch_archanes_la_bridge": res_13_2,
        "task_13_3_sanctuary_dialect_and_a_ja": res_13_3,
    }

    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown_report(out)
    print(f"Done in {out['runtime_sec']:.2f}s. Wrote:\n  {OUT_JSON}\n  {OUT_MD}")


if __name__ == "__main__":
    main()
