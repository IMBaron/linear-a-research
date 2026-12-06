#!/usr/bin/env python3
"""
Branch 16 — Qualification Curve, Prospective Freeze Baseline & Structural Micro-Checks.

Pure Python 3.13 stdlib ONLY. Deterministic SEED = 20261203.
Zero semantic leakage: NEVER reads lexicon.json, translations.json, or onomasticon.json.
Strict Prospective Blindness Firewall: scans ONLY local pinned files in data/pinned/.

Implements:
  - Task 16.1: General Language-ID Qualification Curve (Test I omission/plene sweep over
               N_types in [100, 200, 300, 447, 800, 1200, 2000], R=20 replicates,
               Linear B Full & Name-Heavy, Classical Greek, Hebrew, Latin, S1 & S2 nulls,
               plus N=447 30% broken-edge realism stress test).
  - Task 16.2: Unseen / Unpublished Inscriptions Inventory (navarre_corpus.json,
               lineara_inscriptions.js including 9 parse-error blocks, kaphtor_corpus.json,
               kaphtor_sigla_db.json) & Prospective Baseline Parameters (sign-position
               log-likelihood tables, LLR power simulations for 10/20/30/50 words,
               Branch 13.1 structural register log-odds weights).
  - Task 16.3: High-ROI Structural Micro-Checks:
               (a) Syllabic Reduplication Census (X-X and X-Y-X-Y vs N=500 S1/S2 & LB),
               (b) Cross-Line Word-Break Audit (physical line breaks vs word boundaries),
               (c) Shared LA <-> LB Candidate Toponyms Header Test (Fisher + 5,000 within-
                   tablet permutations + drop-top-word sensitivity).

Outputs:
  - reports/branch16_qualification_and_prospective.json
  - reports/branch16_qualification_and_prospective.md
"""
from __future__ import annotations

import collections
import datetime
import json
import math
import random
import re
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "branch3_kaphtor_audit" / "vendor_kaphtor"
KDIR = VENDOR / "models" / "language-id-kernel"
sys.path.insert(0, str(KDIR))
sys.path.insert(0, str(KDIR / "render"))
sys.path.insert(0, str(VENDOR / "tools" / "core"))
sys.path.insert(0, str(ROOT / "scripts"))

import c_align as a            # noqa: E402
import c_render as r           # noqa: E402
import lid                     # noqa: E402
import morphology_i as mi      # noqa: E402
import pilot                   # noqa: E402
from parse_lineara_js import parse_lineara_inscriptions, parse_words_in_linearb  # noqa: E402

DATA_DIR = ROOT / "data" / "pinned"
REPORTS_DIR = ROOT / "reports"
OUT_JSON = REPORTS_DIR / "branch16_qualification_and_prospective.json"
OUT_MD = REPORTS_DIR / "branch16_qualification_and_prospective.md"

SIGLA_DB_PATH = DATA_DIR / "kaphtor_sigla_db.json"
KAPHTOR_CORPUS_PATH = DATA_DIR / "kaphtor_corpus.json"
NAVARRE_CORPUS_PATH = DATA_DIR / "navarre_corpus.json"
LINEARA_JS_PATH = DATA_DIR / "lineara_inscriptions.js"
LB_TOKENS_PATH = DATA_DIR / "kaphtor_linear_b_tokens.jsonl"
B4B_REPORT_PATH = REPORTS_DIR / "branch4b_slot_grammar.json"
KN_CANDIDATES_PATH = ROOT / "branch1_morphology" / "knossos_lb_candidates.json"

SEED = 20261203
Key = Tuple[str, str]
SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

ADMIN_LOGOGRAMS = {
    "VIN", "OLE", "GRA", "FIC", "OLIV", "CYP", "NI", "FAR", "HORD",
    "VIR", "MUL", "OVIS", "BOS", "SUS", "CAP", "EQU", "LANA", "TELA",
    "AES", "AUR", "VAS", "KU-RO", "KI-RO", "PO-TO-KU-RO",
}
FRACTION_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄½¼¾⅓⅔⅛⅜⅝⅞")

CANONICAL_CRETE_TOPONYMS = {
    "PA-I-TO", "SU-KI-RI-TA", "SE-TO-I-JA", "KU-DO-NI-JA", "TU-RI-SO",
    "DA-WO", "QA-MO", "MA-SA", "A-MI-NI-SO", "KU-TA-TO", "RU-KI-TO",
    "DI-KA-TA", "KO-NO-SO", "RA-TO", "TI-RI-TO", "U-TA-NO", "PU-NA-SO",
    "RA-SU-TO", "DO-TI-JA", "E-KO-SO", "PA-RA-SO", "SI-JA-DU-WE",
    "QA-RA", "A-PA-TA-WA", "KI-RI-TA", "WI-NA-TO", "KA-TA-RA",
}


# ---------------------------------------------------------------------------
# General Helpers
# ---------------------------------------------------------------------------

def fmt_key(k: Key) -> str:
    return (k[0] + k[1]).upper()


def fmt_word(w: Tuple[Key, ...]) -> str:
    return "-".join(fmt_key(k) for k in w)


def log_comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_exact_2x2(a_: int, b_: int, c_: int, d_: int) -> Dict[str, float]:
    r1 = a_ + b_
    r2 = c_ + d_
    c1 = a_ + c_
    n = r1 + r2
    if n == 0:
        return {"p_two_sided": 1.0, "p_greater": 1.0, "p_less": 1.0, "odds_ratio": 1.0}
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    denom = log_comb(n, c1)

    def prob(x: int) -> float:
        return math.exp(log_comb(r1, x) + log_comb(r2, c1 - x) - denom)

    p_obs = prob(a_)
    p_two = sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p_obs + 1e-12)
    p_ge = sum(prob(x) for x in range(a_, hi + 1))
    p_le = sum(prob(x) for x in range(lo, a_ + 1))
    if b_ * c_ == 0:
        odds = float("inf") if a_ * d_ > 0 else 0.0
    else:
        odds = (a_ * d_) / (b_ * c_)
    return {
        "p_two_sided": round(min(1.0, p_two), 6),
        "p_greater": round(min(1.0, p_ge), 6),
        "p_less": round(min(1.0, p_le), 6),
        "odds_ratio": round(odds, 4) if math.isfinite(odds) else 999.0,
    }


def weighted_choice(rng: random.Random, items: list, cum_weights: List[float]):
    rval = rng.random() * cum_weights[-1]
    lo, hi = 0, len(cum_weights) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cum_weights[mid] < rval:
            lo = mid + 1
        else:
            hi = mid
    return items[lo]


def build_sampler(counter: collections.Counter) -> Tuple[list, List[float]]:
    items = sorted(counter.keys())
    cum: List[float] = []
    tot = 0.0
    for it in items:
        tot += counter[it]
        cum.append(tot)
    return items, cum


def build_s1_s2_generators(seed_types: Sequence[Tuple[Key, ...]]):
    """Build S1 (positional unigram) and S2 (bigram Markov) generators from exact word-type list."""
    len_cnt = collections.Counter(len(w) for w in seed_types)
    init_cnt = collections.Counter(w[0] for w in seed_types)
    final_cnt = collections.Counter(w[-1] for w in seed_types)
    med_cnt = collections.Counter(s for w in seed_types for s in w[1:-1])
    if not med_cnt:
        med_cnt = collections.Counter(s for w in seed_types for s in w)

    bigram_cnt: Dict[Key, collections.Counter] = collections.defaultdict(collections.Counter)
    for w in seed_types:
        for i in range(len(w) - 1):
            bigram_cnt[w[i]][w[i + 1]] += 1

    len_s = build_sampler(len_cnt)
    init_s = build_sampler(init_cnt)
    med_s = build_sampler(med_cnt)
    final_s = build_sampler(final_cnt)
    bigram_s = {k: build_sampler(c) for k, c in bigram_cnt.items()}

    def gen_s1(rng: random.Random, n: int) -> List[Tuple[Key, ...]]:
        seen: Set[Tuple[Key, ...]] = set()
        attempts = 0
        max_attempts = n * 40 + 5000
        while len(seen) < n and attempts < max_attempts:
            attempts += 1
            L = weighted_choice(rng, *len_s)
            if L <= 2:
                w = (weighted_choice(rng, *init_s), weighted_choice(rng, *final_s))
            else:
                w = (
                    (weighted_choice(rng, *init_s),)
                    + tuple(weighted_choice(rng, *med_s) for _ in range(L - 2))
                    + (weighted_choice(rng, *final_s),)
                )
            seen.add(w)
        return sorted(seen)

    def gen_s2(rng: random.Random, n: int) -> List[Tuple[Key, ...]]:
        seen: Set[Tuple[Key, ...]] = set()
        attempts = 0
        max_attempts = n * 40 + 5000
        while len(seen) < n and attempts < max_attempts:
            attempts += 1
            L = weighted_choice(rng, *len_s)
            cur = weighted_choice(rng, *init_s)
            seq = [cur]
            for pos in range(1, L):
                if cur in bigram_s:
                    cur = weighted_choice(rng, *bigram_s[cur])
                else:
                    cur = weighted_choice(rng, *(final_s if pos == L - 1 else med_s))
                seq.append(cur)
            seen.add(tuple(seq))
        return sorted(seen)

    return gen_s1, gen_s2


# ---------------------------------------------------------------------------
# Fast Integer-Indexed Test I Scorer (Exact Match to Branch 7 / morphology_i)
# ---------------------------------------------------------------------------

class FastIndexedModel:
    """Exact log-probability scorer for `BoundAffixModel` using integer-indexed alphabet
    and precomputed consonant-permutation index tables for ultra-fast evaluation."""

    def __init__(self, m: mi.BoundAffixModel, key_to_idx: Dict[Key, int], n_alpha: int):
        self.log_p_pre = math.log(m.p_pre)
        self.log_p_suf = math.log(m.p_suf)
        self.log_pre = [math.log(m.floor_pre_cv)] * (n_alpha + 1)
        self.log_suf = [math.log(m.floor_suf_cv)] * (n_alpha + 1)
        for k, idx in key_to_idx.items():
            if k in m.pre_cv_dist:
                self.log_pre[idx] = math.log(m.pre_cv_dist[k])
            if k in m.suf_cv_dist:
                self.log_suf[idx] = math.log(m.suf_cv_dist[k])


def precompute_perm_index_tables(
    alphabet: List[Key], key_to_idx: Dict[Key, int], n_perm: int, seed: int
) -> List[List[int]]:
    """Precompute `n_perm` consonant-series permutations as integer index maps over `alphabet`."""
    rng = random.Random(seed)
    n_alpha = len(alphabet)
    tables: List[List[int]] = []
    for _ in range(n_perm):
        shuf = list(mi.CONSONANT_SERIES)
        rng.shuffle(shuf)
        cmap = dict(zip(mi.CONSONANT_SERIES, shuf))
        t = [n_alpha] * (n_alpha + 1)
        for k, idx in key_to_idx.items():
            c, v = k
            mk = (cmap.get(c, c), v)
            t[idx] = key_to_idx.get(mk, n_alpha)
        tables.append(t)
    return tables


def evaluate_feats_indexed(
    feats: dict,
    fast_models: Dict[str, FastIndexedModel],
    key_to_idx: Dict[Key, int],
    n_alpha: int,
    perm_tables: List[List[int]],
) -> dict:
    """Exact match to Branch 7 `evaluate_feats_fast` (consonant-series permutation)."""
    n_perm = len(perm_tables)
    fams = list(fast_models.keys())
    n_pre = feats["n_pre"]
    n_suf = feats["n_suf"]

    pre_items = [(key_to_idx.get(k, n_alpha), cnt) for k, cnt in feats["pre_cv_counts"].items()]
    suf_items = [(key_to_idx.get(k, n_alpha), cnt) for k, cnt in feats["suf_cv_counts"].items()]

    obs_joint: Dict[str, float] = {}
    null_joint: Dict[str, List[float]] = {}

    for fam in fams:
        fm = fast_models[fam]
        lp = n_pre * fm.log_p_pre + n_suf * fm.log_p_suf
        lpre = fm.log_pre
        lsuf = fm.log_suf
        lcv = 0.0
        for idx, cnt in pre_items:
            lcv += cnt * lpre[idx]
        for idx, cnt in suf_items:
            lcv += cnt * lsuf[idx]
        obs_joint[fam] = lp + lcv

        nj = [0.0] * n_perm
        for pi in range(n_perm):
            pt = perm_tables[pi]
            s = lp
            for idx, cnt in pre_items:
                s += cnt * lpre[pt[idx]]
            for idx, cnt in suf_items:
                s += cnt * lsuf[pt[idx]]
            nj[pi] = s
        null_joint[fam] = nj

    # Winner and margin p-value for winner and every family
    ranked = sorted(obs_joint.items(), key=lambda kv: -kv[1])
    winner = ranked[0][0]
    runner_up = ranked[1][0]

    fam_stats: Dict[str, Dict[str, float]] = {}
    for fam in fams:
        obs_m = obs_joint[fam] - max(obs_joint[other] for other in fams if other != fam)
        others = [null_joint[other] for other in fams if other != fam]
        nfam = null_joint[fam]
        ge_cnt = 0
        sum_m = 0.0
        for i in range(n_perm):
            m_i = nfam[i] - max(o[i] for o in others)
            sum_m += m_i
            if m_i >= obs_m - 1e-12:
                ge_cnt += 1
        p_m = (ge_cnt + 1) / (n_perm + 1)
        fam_stats[fam] = {
            "margin_obs": round(obs_m, 3),
            "p_margin_perm": round(p_m, 5),
        }

    return {
        "winner": winner,
        "runner_up": runner_up,
        "winner_p_margin": fam_stats[winner]["p_margin_perm"],
        "n_pre": n_pre,
        "n_suf": n_suf,
        "families": fam_stats,
    }


def load_all_languages_once(tables: r.Tables, signs: Set[Key]) -> dict:
    """Single-pass cached loader for all 7 families in BOTH `omission` and `plene` modes,
    plus individual `hebrew` and `latin` dev pools. Cuts I/O in half vs calling load_family_splits twice."""
    t0 = time.time()
    by_lang_train: Dict[str, Dict[str, List[tuple]]] = {"omission": {}, "plene": {}}
    by_lang_dev: Dict[str, Dict[str, List[tuple]]] = {"omission": {}, "plene": {}}

    for language in pilot.TEST_LANGUAGES:
        if language == "diodorus":
            continue
        seg = lid.segment_docs(language)
        for mode in ("omission", "plene"):
            docs, _ = lid.written_docs(seg, language, mode, tables, signs)
            by_lang_train[mode][language] = pilot.flat(lid.select(docs, "train"))
            by_lang_dev[mode][language] = pilot.flat(lid.select(docs, "dev"))

    dio_docs, _ = lid.diodorus_docs(signs)
    dio_train = pilot.flat(lid.select(dio_docs, "train"))
    dio_dev = pilot.flat(lid.select(dio_docs, "dev"))

    fam_train: Dict[str, Dict[str, List[tuple]]] = {"omission": {}, "plene": {}}
    fam_dev: Dict[str, Dict[str, List[tuple]]] = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for arm, member_list in lid.ARMS.items():
            if arm == "greek":
                fam_train[mode][arm] = list(dio_train)
                fam_dev[mode][arm] = list(dio_dev)
            else:
                tr_w: List[tuple] = []
                dv_w: List[tuple] = []
                for m in member_list:
                    if m in by_lang_train[mode]:
                        tr_w.extend(by_lang_train[mode][m])
                        dv_w.extend(by_lang_dev[mode][m])
                if tr_w:
                    fam_train[mode][arm] = tr_w
                    fam_dev[mode][arm] = dv_w

    print(f"[load] Pre-rendered all languages (omission+plene) in {time.time() - t0:.2f}s", flush=True)
    return {
        "fam_train": fam_train,
        "fam_dev": fam_dev,
        "hebrew_dev": {m: sorted(set(by_lang_dev[m]["hebrew"])) for m in ("omission", "plene")},
        "latin_dev": {m: sorted(set(by_lang_dev[m]["latin"])) for m in ("omission", "plene")},
        "greek_dev": sorted(set(dio_dev)),
    }


def load_sigla_intact_and_broken_stats(sign_table: dict, valid_signs: Set[Key]) -> dict:
    """Load strict edge-intact Linear A words from kaphtor_sigla_db.json, broken down by register,
    and also measure empirical broken-edge rate."""
    raw_db = json.loads(SIGLA_DB_PATH.read_text(encoding="utf-8"))
    documents = raw_db["documents"]
    intact_all: List[Tuple[Key, ...]] = []
    intact_admin: List[Tuple[Key, ...]] = []
    intact_votive: List[Tuple[Key, ...]] = []
    word_docs: Dict[Tuple[Key, ...], Set[str]] = collections.defaultdict(set)
    word_regs: Dict[Tuple[Key, ...], Set[str]] = collections.defaultdict(set)

    total_valid_words = 0
    edge_broken_words = 0
    internal_bad_words = 0

    for doc_id, doc in sorted(documents.items()):
        ckey = doc.get("corpus_key") or doc_id.replace(" ", "")
        is_z = bool(re.search(r"Z[a-g]", ckey))
        reg = "Votive_Z" if is_z else "Admin"
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        for w in doc.get("words", []):
            txt = w.get("text", "")
            wk = a.keys(txt, sign_table)
            if not lid.valid(wk, valid_signs):
                continue
            wpos = w.get("positions", [])
            if not wpos:
                continue
            total_valid_words += 1
            internal_ok = True
            for pnum in wpos:
                p = pos_map.get(pnum)
                if not p or p.get("read") is not True or p.get("certain") is False or p.get("erased"):
                    internal_ok = False
                    break
            if not internal_ok:
                internal_bad_words += 1
                continue
            left_p = pos_map.get(min(wpos) - 1)
            right_p = pos_map.get(max(wpos) + 1)
            left_bad = left_p is not None and (left_p.get("read") is not True or bool(left_p.get("erased")))
            right_bad = right_p is not None and (right_p.get("read") is not True or bool(right_p.get("erased")))
            flag = w.get("sigla_word_flag") or [0, 0]
            if left_bad or right_bad:
                edge_broken_words += 1
                continue
            intact_all.append(wk)
            if is_z:
                intact_votive.append(wk)
            else:
                intact_admin.append(wk)
            word_docs[wk].add(doc_id)
            word_regs[wk].add(reg)

    return {
        "intact_all_tokens": intact_all,
        "intact_all_types": sorted(set(intact_all)),
        "intact_admin_types": sorted(set(intact_admin)),
        "intact_votive_types": sorted(set(intact_votive)),
        "word_docs": word_docs,
        "word_regs": word_regs,
        "total_valid_words": total_valid_words,
        "internal_bad_words": internal_bad_words,
        "edge_broken_words": edge_broken_words,
        "empirical_non_intact_rate": round(
            (internal_bad_words + edge_broken_words) / total_valid_words, 4
        ) if total_valid_words else 0.0,
        "empirical_edge_broken_among_clean_internal": round(
            edge_broken_words / max(1, total_valid_words - internal_bad_words), 4
        ),
    }


def load_lb_name_heavy_types(sign_table: dict, valid_signs: Set[Key]) -> List[Tuple[Key, ...]]:
    """Load clean DAMOS-verified Linear B word types from Name-Heavy personnel/shepherd series:
    KN As/V and PY An/Jn/Cn."""
    types: Set[Tuple[Key, ...]] = set()
    with LB_TOKENS_PATH.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("editorial_status") != "clean":
                continue
            if rec.get("source_status") not in ("DAMOS_VERIFIED_EXACT", "DAMOS_VERIFIED_VARIANTS"):
                continue
            did = str(rec.get("document_id") or "")
            m = re.match(r"^(KN|PY)\s+([A-Za-z]+)", did)
            if not m:
                continue
            site, ser = m.group(1), m.group(2).upper()
            if not ((site == "KN" and ser in ("AS", "V")) or (site == "PY" and ser in ("AN", "JN", "CN"))):
                continue
            tok = str(rec.get("token_normalized") or "")
            wk = a.keys(tok, sign_table)
            if lid.valid(wk, valid_signs):
                types.add(wk)
    return sorted(types)


def simulate_broken_edges(
    words: List[Tuple[Key, ...]], trunc_rate: float, rng: random.Random
) -> List[Tuple[Key, ...]]:
    """Truncate `trunc_rate` fraction of words (with len >= 3) by 1 sign at left or right edge."""
    out: Set[Tuple[Key, ...]] = set()
    for w in words:
        if len(w) >= 3 and rng.random() < trunc_rate:
            if rng.random() < 0.5:
                out.add(w[1:])
            else:
                out.add(w[:-1])
        else:
            out.add(w)
    return sorted(out)


# ---------------------------------------------------------------------------
# Task 16.1: General Language-ID Qualification Curve
# ---------------------------------------------------------------------------

def run_task_16_1(
    cached: dict,
    lb_full_types: List[Tuple[Key, ...]],
    lb_name_types: List[Tuple[Key, ...]],
    la_sigla: dict,
    alphabet: List[Key],
) -> dict:
    t0 = time.time()
    key_to_idx = {k: i for i, k in enumerate(alphabet)}
    n_alpha = len(alphabet)
    n_perm = 250  # p_min = 1/251 = 0.00398, sharp for p < 0.05 threshold
    perm_tables = precompute_perm_index_tables(alphabet, key_to_idx, n_perm=n_perm, seed=SEED)

    # Train 7-family models ONCE per mode (seed=20261123 matches Branch 7 & Kaphtor default)
    fast_models: Dict[str, Dict[str, FastIndexedModel]] = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for fam, words in sorted(cached["fam_train"][mode].items()):
            capped = mi._cap_types(words, max_types=2500, seed=20261123)
            feats = mi.extract_bound_affixes(capped)
            m = mi.BoundAffixModel(feats, alphabet)
            fast_models[mode][fam] = FastIndexedModel(m, key_to_idx, n_alpha)

    # Benchmark 1 replicate first
    tb0 = time.time()
    bench_sample = random.Random(SEED).sample(lb_full_types, 447)
    bench_feats = mi.extract_bound_affixes(bench_sample)
    _ = evaluate_feats_indexed(bench_feats, fast_models["omission"], key_to_idx, n_alpha, perm_tables)
    bench_ms = (time.time() - tb0) * 1000.0
    print(f"[task16.1] Benchmark 1 replicate (N=447, n_perm={n_perm}): {bench_ms:.2f} ms", flush=True)

    # Build S1 & S2 generators from LA edge-intact types (N=447)
    la_types = la_sigla["intact_all_types"]
    gen_s1, gen_s2 = build_s1_s2_generators(la_types)

    # Evaluate real LA (N=447) reference point in both modes
    la_feats = mi.extract_bound_affixes(la_types)
    la_ref = {}
    for mode in ("omission", "plene"):
        res_la = evaluate_feats_indexed(la_feats, fast_models[mode], key_to_idx, n_alpha, perm_tables)
        la_ref[mode] = {
            "n_types": len(la_types),
            "n_pre": res_la["n_pre"],
            "n_suf": res_la["n_suf"],
            "winner": res_la["winner"],
            "winner_p_margin": res_la["winner_p_margin"],
            "semitic_margin": res_la["families"]["semitic"]["margin_obs"],
            "semitic_p_margin": res_la["families"]["semitic"]["p_margin_perm"],
            "greek_margin": res_la["families"]["greek"]["margin_obs"],
            "greek_p_margin": res_la["families"]["greek"]["p_margin_perm"],
        }

    # Define pools
    # Each entry: (key, label, true_family, mode, pool_or_none, generator_or_none)
    n_grid = [100, 200, 300, 447, 800, 1200, 2000]
    R = 20

    positive_specs = [
        ("lb_full_omission", "Linear B (Full)", "greek", "omission", lb_full_types),
        ("lb_full_plene", "Linear B (Full)", "greek", "plene", lb_full_types),
        ("lb_name_omission", "Linear B (Name-Heavy)", "greek", "omission", lb_name_types),
        ("lb_name_plene", "Linear B (Name-Heavy)", "greek", "plene", lb_name_types),
        ("greek_omission", "Classical Greek", "greek", "omission", cached["greek_dev"]),
        ("greek_plene", "Classical Greek", "greek", "plene", cached["greek_dev"]),
        ("hebrew_omission", "Hebrew (Semitic)", "semitic", "omission", cached["hebrew_dev"]["omission"]),
        ("hebrew_plene", "Hebrew (Semitic)", "semitic", "plene", cached["hebrew_dev"]["plene"]),
        ("latin_omission", "Latin (IE)", "latin", "omission", cached["latin_dev"]["omission"]),
        ("latin_plene", "Latin (IE)", "latin", "plene", cached["latin_dev"]["plene"]),
    ]

    pos_results: Dict[str, Dict[str, Any]] = {}
    for spec_idx, (skey, label, true_fam, mode, pool) in enumerate(positive_specs):
        by_n: Dict[str, Any] = {}
        for n_idx, n_t in enumerate(n_grid):
            if len(pool) < n_t:
                by_n[str(n_t)] = {
                    "status": "insufficient_pool",
                    "pool_size": len(pool),
                    "n_types": n_t,
                    "recall": None,
                }
                continue
            wins = 0
            recalls = 0
            margins = []
            winners = collections.Counter()
            for rep in range(R):
                rng = random.Random(SEED + 100000 + spec_idx * 1000 + n_idx * 100 + rep)
                sample = rng.sample(pool, n_t)
                feats = mi.extract_bound_affixes(sample)
                res = evaluate_feats_indexed(feats, fast_models[mode], key_to_idx, n_alpha, perm_tables)
                winners[res["winner"]] += 1
                margins.append(res["families"][true_fam]["margin_obs"])
                if res["winner"] == true_fam:
                    wins += 1
                    if res["families"][true_fam]["p_margin_perm"] < 0.05:
                        recalls += 1
            by_n[str(n_t)] = {
                "status": "ok",
                "pool_size": len(pool),
                "n_types": n_t,
                "R": R,
                "true_family": true_fam,
                "wins": wins,
                "win_rate": round(wins / R, 4),
                "recall": round(recalls / R, 4),
                "mean_margin": round(statistics.mean(margins), 3),
                "winner_counts": dict(winners),
            }
        pos_results[skey] = {
            "label": label,
            "true_family": true_fam,
            "mode": mode,
            "pool_size": len(pool),
            "by_n": by_n,
        }

    # Zero-morphology gibberish nulls: S1 & S2 across N_grid in both modes
    null_results: Dict[str, Dict[str, Any]] = {"omission": {}, "plene": {}}
    for g_idx, (gname, gfn) in enumerate((("S1_positional", gen_s1), ("S2_bigram", gen_s2))):
        # Generate R replicates per N once and evaluate in both modes
        reps_by_n: Dict[int, List[dict]] = {}
        for n_idx, n_t in enumerate(n_grid):
            feats_list = []
            for rep in range(R):
                rng = random.Random(SEED + 500000 + g_idx * 10000 + n_idx * 100 + rep)
                wlist = gfn(rng, n_t)
                feats_list.append(mi.extract_bound_affixes(wlist))
            reps_by_n[n_t] = feats_list

        for mode in ("omission", "plene"):
            by_n = {}
            for n_t in n_grid:
                fp_any = 0
                fp_sem = 0
                sem_wins = 0
                winners = collections.Counter()
                for feats in reps_by_n[n_t]:
                    res = evaluate_feats_indexed(feats, fast_models[mode], key_to_idx, n_alpha, perm_tables)
                    w = res["winner"]
                    winners[w] += 1
                    if res["winner_p_margin"] < 0.05:
                        fp_any += 1
                        if w == "semitic":
                            fp_sem += 1
                    if w == "semitic":
                        sem_wins += 1
                by_n[str(n_t)] = {
                    "n_types": n_t,
                    "R": R,
                    "fp_any_rate": round(fp_any / R, 4),
                    "fp_semitic_rate": round(fp_sem / R, 4),
                    "semitic_win_rate": round(sem_wins / R, 4),
                    "winner_counts": dict(winners),
                }
            null_results[mode][gname] = by_n

    # Compute Net Qualification Margin = Recall - Gibberish_FP_Rate (using max(S1, S2) any-family FP)
    net_margins: Dict[str, Dict[str, Dict[str, Optional[float]]]] = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for n_t in n_grid:
            ns = str(n_t)
            fp_any_max = max(
                null_results[mode]["S1_positional"][ns]["fp_any_rate"],
                null_results[mode]["S2_bigram"][ns]["fp_any_rate"],
            )
            fp_sem_max = max(
                null_results[mode]["S1_positional"][ns]["fp_semitic_rate"],
                null_results[mode]["S2_bigram"][ns]["fp_semitic_rate"],
            )
            row: Dict[str, Optional[float]] = {
                "gibberish_fp_any_max": fp_any_max,
                "gibberish_fp_sem_max": fp_sem_max,
            }
            for skey, sdata in pos_results.items():
                if sdata["mode"] != mode:
                    continue
                rec = sdata["by_n"][ns]["recall"]
                row[skey] = round(rec - fp_any_max, 4) if rec is not None else None
            net_margins[mode][ns] = row

    # Broken-edge realism stress test at N = 447 (30% truncation rate)
    trunc_rate = 0.30
    broken_specs = [
        ("lb_full_omission", "Linear B (Full)", "greek", "omission", lb_full_types),
        ("lb_full_plene", "Linear B (Full)", "greek", "plene", lb_full_types),
        ("lb_name_omission", "Linear B (Name-Heavy)", "greek", "omission", lb_name_types),
        ("lb_name_plene", "Linear B (Name-Heavy)", "greek", "plene", lb_name_types),
        ("hebrew_omission", "Hebrew (Semitic)", "semitic", "omission", cached["hebrew_dev"]["omission"]),
        ("hebrew_plene", "Hebrew (Semitic)", "semitic", "plene", cached["hebrew_dev"]["plene"]),
    ]
    broken_edge_results: Dict[str, Any] = {}
    for b_idx, (bkey, label, true_fam, mode, pool) in enumerate(broken_specs):
        wins = 0
        recalls = 0
        margins = []
        eff_types = []
        winners = collections.Counter()
        for rep in range(R):
            rng = random.Random(SEED + 900000 + b_idx * 100 + rep)
            sample = rng.sample(pool, 447)
            damaged = simulate_broken_edges(sample, trunc_rate, rng)
            eff_types.append(len(damaged))
            feats = mi.extract_bound_affixes(damaged)
            res = evaluate_feats_indexed(feats, fast_models[mode], key_to_idx, n_alpha, perm_tables)
            winners[res["winner"]] += 1
            margins.append(res["families"][true_fam]["margin_obs"])
            if res["winner"] == true_fam:
                wins += 1
                if res["families"][true_fam]["p_margin_perm"] < 0.05:
                    recalls += 1
        clean_rec = pos_results[bkey]["by_n"]["447"]["recall"]
        broken_edge_results[bkey] = {
            "label": label,
            "true_family": true_fam,
            "mode": mode,
            "trunc_rate": trunc_rate,
            "mean_effective_types": round(statistics.mean(eff_types), 1),
            "clean_recall_447": clean_rec,
            "broken_recall_447": round(recalls / R, 4),
            "delta_recall": round((recalls / R) - clean_rec, 4),
            "broken_win_rate": round(wins / R, 4),
            "mean_margin": round(statistics.mean(margins), 3),
            "winner_counts": dict(winners),
        }

    elapsed = time.time() - t0
    print(f"[task16.1] Completed qualification curve in {elapsed:.2f}s", flush=True)
    return {
        "runtime_sec": round(elapsed, 2),
        "benchmark_1rep_ms": round(bench_ms, 2),
        "n_grid": n_grid,
        "replicates_per_cell": R,
        "n_perm": n_perm,
        "la_empirical_damage_rates": {
            "total_valid_sigla_words": la_sigla["total_valid_words"],
            "internal_bad_words": la_sigla["internal_bad_words"],
            "edge_broken_words": la_sigla["edge_broken_words"],
            "overall_non_intact_rate": la_sigla["empirical_non_intact_rate"],
            "edge_broken_among_clean_internal": la_sigla["empirical_edge_broken_among_clean_internal"],
        },
        "real_la_reference_447": la_ref,
        "positive_languages": pos_results,
        "gibberish_nulls": null_results,
        "net_qualification_margins": net_margins,
        "broken_edge_stress_447": broken_edge_results,
    }


# ---------------------------------------------------------------------------
# Task 16.2: Unseen / Unpublished Inventory & Prospective Baseline Parameters
# ---------------------------------------------------------------------------

def is_numeral_token(t: str) -> bool:
    s = t.strip()
    return bool(re.match(r"^\d+$", s))


def is_fraction_token(t: str) -> bool:
    s = t.strip()
    return any(ch in FRACTION_CHARS for ch in s) or bool(re.match(r"^\d+/\d+$", s))


def is_logogram_token(t: str) -> bool:
    s = re.sub(r"[\[\]\(\)?•·'\".,]", "", t).strip().upper()
    if not s:
        return False
    parts = [p for p in s.replace("+", "-").split("-") if p]
    return any(p in ADMIN_LOGOGRAMS for p in parts)


def run_task_16_2(
    la_sigla: dict,
    lb_full_types: List[Tuple[Key, ...]],
    alphabet: List[Key],
) -> dict:
    t0 = time.time()
    nav = json.loads(NAVARRE_CORPUS_PATH.read_text(encoding="utf-8"))
    kc = json.loads(KAPHTOR_CORPUS_PATH.read_text(encoding="utf-8"))
    sdb = json.loads(SIGLA_DB_PATH.read_text(encoding="utf-8"))["documents"]
    js_parsed = parse_lineara_inscriptions(LINEARA_JS_PATH)

    # Raw regex scan of the 9 JS parse-error blocks
    js_raw_text = LINEARA_JS_PATH.read_text(encoding="utf-8")
    marker = "var inscriptions = new Map(["
    js_start = js_raw_text.index(marker) + len(marker)
    js_end = js_raw_text.index("\n]);", js_start)
    js_body = js_raw_text[js_start:js_end]
    js_heads = list(re.finditer(r'^\[("[^"\n]+"),\{', js_body, re.M))
    err_id_set = {e["id"] for e in js_parsed["parse_errors"]}

    js_parse_error_details: Dict[str, dict] = {}
    for idx, m in enumerate(js_heads):
        fid = json.loads(m.group(1))
        if fid not in err_id_set:
            continue
        stop = js_heads[idx + 1].start() if idx + 1 < len(js_heads) else len(js_body)
        blk = js_body[m.start():stop]

        def rx_str(field: str) -> str:
            mm = re.search(rf'"{field}"\s*:\s*"([^"]*)"', blk)
            return mm.group(1) if mm else ""

        def rx_list_nonempty(field: str) -> List[str]:
            mm = re.search(rf'"{field}"\s*:\s*\[(.*?)\]', blk, re.S)
            if not mm:
                return []
            return re.findall(r'"([^"]+)"', mm.group(1))

        imgs = [x for x in rx_list_nonempty("images") if "noimage" not in x.lower()]
        facs = [x for x in rx_list_nonempty("facsimileImages") if "noimage" not in x.lower()]
        tws = [x for x in rx_list_nonempty("transliteratedWords") if x.strip() not in ("", "\\n", "\n")]
        ws = [x for x in rx_list_nonempty("words") if x.strip() not in ("", "\\n", "\n")]
        parsed_insc = rx_str("parsedInscription")
        js_parse_error_details[fid] = {
            "id": fid,
            "site": rx_str("site"),
            "support": rx_str("support"),
            "has_glyph_layer": bool(parsed_insc.strip()),
            "parsed_inscription_len": len(parsed_insc),
            "has_word_layer": bool(tws or ws),
            "word_count": len(tws),
            "has_image": bool(imgs or facs),
            "images": imgs,
            "facsimile_images": facs,
            "in_kaphtor_corpus": fid in kc,
        }

    # Build lookup from normalized corpus_key -> sigla doc
    sigla_by_ckey: Dict[str, dict] = {}
    for sdoc_id, sdoc in sdb.items():
        ck = (sdoc.get("corpus_key") or sdoc_id.replace(" ", "")).strip()
        sigla_by_ckey[ck] = sdoc

    # Build lookup from lineara_id -> navarre record
    nav_by_lid: Dict[str, Tuple[str, dict]] = {}
    for nid, nrec in nav.items():
        lid_key = (nrec.get("lineara_id") or nid.replace(" ", "")).strip()
        nav_by_lid[lid_key] = (nid, nrec)

    # 1. All navarre records flagged unpublished or unread
    nav_unpublished = []
    nav_unread = []
    for nid, nrec in sorted(nav.items()):
        lid_key = (nrec.get("lineara_id") or nid.replace(" ", "")).strip()
        if nrec.get("unpublished"):
            nav_unpublished.append({
                "navarre_id": nid,
                "lineara_id": lid_key,
                "site": nrec.get("site") or "",
                "support": nrec.get("type") or "",
                "glyph_layer": nrec.get("glyph_layer") or "none",
                "has_unicode_text": bool((nrec.get("unicode_text") or "").strip()),
                "has_words": bool(nrec.get("words")),
                "rila_note": (nrec.get("rila") or {}).get("unpublished_note", ""),
                "in_kaphtor_corpus": lid_key in kc,
                "in_js_parse_errors": lid_key in js_parse_error_details,
                "in_sigla_db": lid_key in sigla_by_ckey,
            })
        if nrec.get("unread"):
            nav_unread.append(nid)

    # 2. Empty transliteratedWords / words across word-level corpora
    empty_kaphtor = []
    for did, doc in sorted(kc.items()):
        tws = [t for t in (doc.get("transliteratedWords") or []) if isinstance(t, str) and t.strip() not in ("", "\n", "𐄁")]
        ws = [w for w in (doc.get("words") or []) if isinstance(w, str) and w.strip() not in ("", "\n", "𐄁")]
        if not tws and not ws:
            trans = (doc.get("transcription") or "").strip()
            vis = doc.get("visual_evidence")
            if isinstance(vis, dict):
                has_img = bool(vis.get("images") or vis.get("facsimileImages"))
            elif isinstance(vis, list):
                has_img = any("noimage" not in str(x).lower() for x in vis)
            else:
                has_img = bool(vis)
            nav_entry = nav_by_lid.get(did)
            empty_kaphtor.append({
                "id": did,
                "site": doc.get("site") or "",
                "support": doc.get("support") or "",
                "glyph_layer_empty": not bool(trans),
                "word_layer_empty": True,
                "image_layer_empty": not has_img,
                "in_sigla_db": did in sigla_by_ckey,
                "sigla_word_count": len(sigla_by_ckey[did].get("words", [])) if did in sigla_by_ckey else 0,
                "navarre_unpublished": bool(nav_entry[1].get("unpublished")) if nav_entry else False,
            })

    empty_sigla = []
    for sdoc_id, sdoc in sorted(sdb.items()):
        if not sdoc.get("words"):
            ck = (sdoc.get("corpus_key") or sdoc_id.replace(" ", "")).strip()
            empty_sigla.append({
                "sigla_id": sdoc_id,
                "corpus_key": ck,
                "site": sdoc.get("site") or "",
                "support": sdoc.get("support") or "",
                "n_positions": len(sdoc.get("positions", [])),
                "n_outside_words": len(sdoc.get("outside_words", [])),
            })

    # Empty valid JS records
    empty_js_valid = []
    for fid, rec in sorted(js_parsed["records"].items()):
        tws = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str) and t.strip() not in ("", "\n", "𐄁")]
        ws = [w for w in (rec.get("words") or []) if isinstance(w, str) and w.strip() not in ("", "\n", "𐄁")]
        if not tws and not ws:
            imgs = [x for x in (rec.get("images") or []) if "noimage" not in str(x).lower()]
            facs = [x for x in (rec.get("facsimileImages") or []) if "noimage" not in str(x).lower()]
            empty_js_valid.append({
                "id": fid,
                "site": rec.get("site") or "",
                "support": rec.get("support") or "",
                "glyph_layer_empty": not bool((rec.get("parsedInscription") or "").strip()),
                "word_layer_empty": True,
                "image_layer_empty": not bool(imgs or facs),
            })

    # Spotlight on specific key unseen/empty inscriptions
    spotlight_ids = ["KNZg57a", "KNZg57b", "KNZg58", "THEZg16", "HTWc3023", "ZAZb39", "ZOZa1"]
    spotlight_records = []
    for sid in spotlight_ids:
        nav_hit = nav_by_lid.get(sid)
        kc_hit = kc.get(sid)
        js_err = js_parse_error_details.get(sid)
        js_val = js_parsed["records"].get(sid)
        sg_hit = sigla_by_ckey.get(sid)
        site = (
            (nav_hit[1].get("site") if nav_hit else "")
            or (kc_hit.get("site") if kc_hit else "")
            or (js_err.get("site") if js_err else "")
            or (js_val.get("site") if js_val else "")
        )
        support = (
            (nav_hit[1].get("type") if nav_hit else "")
            or (kc_hit.get("support") if kc_hit else "")
            or (js_err.get("support") if js_err else "")
            or (js_val.get("support") if js_val else "")
        )
        glyph_empty = True
        if nav_hit and (nav_hit[1].get("unicode_text") or "").strip() and not nav_hit[1].get("unpublished"):
            glyph_empty = False
        if kc_hit and (kc_hit.get("transcription") or "").strip():
            glyph_empty = False
        if js_val and (js_val.get("parsedInscription") or "").strip():
            glyph_empty = False
        word_empty = True
        if kc_hit and any(t.strip() not in ("", "\n", "𐄁") for t in (kc_hit.get("transliteratedWords") or [])):
            word_empty = False
        if js_val and any(t.strip() not in ("", "\n", "𐄁") for t in (js_val.get("transliteratedWords") or [])):
            word_empty = False
        if js_err and js_err["has_word_layer"]:
            word_empty = False
        image_empty = True
        if js_err and js_err["has_image"]:
            image_empty = False
        if js_val:
            imgs = [x for x in (js_val.get("images") or []) + (js_val.get("facsimileImages") or []) if "noimage" not in str(x).lower()]
            if imgs:
                image_empty = False
        if kc_hit:
            vis = kc_hit.get("visual_evidence")
            if isinstance(vis, dict):
                if vis.get("images") or vis.get("facsimileImages"):
                    image_empty = False
            elif isinstance(vis, list):
                if any("noimage" not in str(x).lower() for x in vis):
                    image_empty = False
            elif vis:
                image_empty = False

        spotlight_records.append({
            "id": sid,
            "site": site,
            "support": support,
            "navarre_unpublished": bool(nav_hit[1].get("unpublished")) if nav_hit else False,
            "navarre_glyph_layer": nav_hit[1].get("glyph_layer") if nav_hit else "absent",
            "in_js_parse_errors": sid in js_parse_error_details,
            "in_kaphtor_corpus": sid in kc,
            "in_sigla_db": sid in sigla_by_ckey,
            "glyph_layer_empty_or_placeholder": glyph_empty,
            "word_layer_empty": word_empty,
            "image_layer_empty": image_empty,
        })

    # 3. Empirical Sign-Position Log-Likelihood Tables P(sign | pos in {init, med, final})
    alpha = 0.5
    V = len(alphabet)

    def build_pos_table(words: Sequence[Tuple[Key, ...]]) -> Dict[str, Dict[str, float]]:
        cnts = {"init": collections.Counter(), "med": collections.Counter(), "final": collections.Counter()}
        for w in words:
            if len(w) < 2:
                continue
            cnts["init"][w[0]] += 1
            cnts["final"][w[-1]] += 1
            for s in w[1:-1]:
                cnts["med"][s] += 1
        probs: Dict[str, Dict[str, float]] = {}
        logp: Dict[str, Dict[str, float]] = {}
        for pos in ("init", "med", "final"):
            tot = sum(cnts[pos].values())
            denom = tot + alpha * V
            probs[pos] = {fmt_key(k): round((cnts[pos][k] + alpha) / denom, 6) for k in alphabet}
            logp[pos] = {fmt_key(k): round(math.log((cnts[pos][k] + alpha) / denom), 6) for k in alphabet}
        return {"counts_total": {p: sum(cnts[p].values()) for p in ("init", "med", "final")}, "probs": probs, "log_probs": logp}

    la_pos_types = build_pos_table(la_sigla["intact_all_types"])
    la_pos_tokens = build_pos_table(la_sigla["intact_all_tokens"])
    lb_pos_types = build_pos_table(lb_full_types)
    unif_logp = round(math.log(1.0 / V), 6)

    # Power-floor / expected LLR simulations for unseen texts of 10, 20, 30, 50 words
    # Use raw unrounded log-probs for exact simulation
    def raw_logp_map(words: Sequence[Tuple[Key, ...]]) -> Dict[str, Dict[Key, float]]:
        cnts = {"init": collections.Counter(), "med": collections.Counter(), "final": collections.Counter()}
        for w in words:
            if len(w) < 2:
                continue
            cnts["init"][w[0]] += 1
            cnts["final"][w[-1]] += 1
            for s in w[1:-1]:
                cnts["med"][s] += 1
        out: Dict[str, Dict[Key, float]] = {}
        for pos in ("init", "med", "final"):
            denom = sum(cnts[pos].values()) + alpha * V
            out[pos] = {k: math.log((cnts[pos][k] + alpha) / denom) for k in alphabet}
        return out

    lp_la = raw_logp_map(la_sigla["intact_all_types"])
    lp_lb = raw_logp_map(lb_full_types)
    lp_u = math.log(1.0 / V)

    def score_word_llr_la_vs_lb(w: Tuple[Key, ...]) -> float:
        s = lp_la["init"][w[0]] - lp_lb["init"][w[0]]
        s += lp_la["final"][w[-1]] - lp_lb["final"][w[-1]]
        for k in w[1:-1]:
            s += lp_la["med"][k] - lp_lb["med"][k]
        return s

    def score_word_llr_la_vs_unif(w: Tuple[Key, ...]) -> float:
        s = lp_la["init"][w[0]] - lp_u
        s += lp_la["final"][w[-1]] - lp_u
        for k in w[1:-1]:
            s += lp_la["med"][k] - lp_u
        return s

    la_w_llrs_lb = [score_word_llr_la_vs_lb(w) for w in la_sigla["intact_all_types"]]
    lb_w_llrs_lb = [score_word_llr_la_vs_lb(w) for w in lb_full_types]
    la_w_llrs_unif = [score_word_llr_la_vs_unif(w) for w in la_sigla["intact_all_types"]]

    rng_sim = random.Random(SEED + 2026)
    n_sims = 1000
    word_lengths = [10, 20, 30, 50]
    llr_power_sims: Dict[str, Any] = {}
    for m_words in word_lengths:
        la_vs_lb_true_la = sorted(sum(rng_sim.sample(la_w_llrs_lb, m_words)) for _ in range(n_sims))
        la_vs_lb_true_lb = sorted(sum(rng_sim.sample(lb_w_llrs_lb, m_words)) for _ in range(n_sims))
        la_vs_unif_true_la = sorted(sum(rng_sim.sample(la_w_llrs_unif, m_words)) for _ in range(n_sims))

        # Thresholds at alpha=0.05 and alpha=0.01 under H0 = Linear B (upper tail of LB distribution)
        thr_05 = la_vs_lb_true_lb[int(0.95 * n_sims)]
        thr_01 = la_vs_lb_true_lb[int(0.99 * n_sims)]
        pow_05 = sum(1 for x in la_vs_lb_true_la if x > thr_05) / n_sims
        pow_01 = sum(1 for x in la_vs_lb_true_la if x > thr_01) / n_sims
        # Simple LLR > 0 classification accuracy
        acc_la = sum(1 for x in la_vs_lb_true_la if x > 0.0) / n_sims
        acc_lb = sum(1 for x in la_vs_lb_true_lb if x < 0.0) / n_sims

        llr_power_sims[str(m_words)] = {
            "n_words": m_words,
            "n_sims": n_sims,
            "true_LA_LLR_vs_LB": {
                "mean": round(statistics.mean(la_vs_lb_true_la), 3),
                "sd": round(statistics.stdev(la_vs_lb_true_la), 3),
                "p05": round(la_vs_lb_true_la[int(0.05 * n_sims)], 3),
                "p50": round(la_vs_lb_true_la[int(0.50 * n_sims)], 3),
                "p95": round(la_vs_lb_true_la[int(0.95 * n_sims)], 3),
            },
            "true_LB_LLR_vs_LB": {
                "mean": round(statistics.mean(la_vs_lb_true_lb), 3),
                "sd": round(statistics.stdev(la_vs_lb_true_lb), 3),
                "p05": round(la_vs_lb_true_lb[int(0.05 * n_sims)], 3),
                "p50": round(la_vs_lb_true_lb[int(0.50 * n_sims)], 3),
                "p95": round(la_vs_lb_true_lb[int(0.95 * n_sims)], 3),
            },
            "true_LA_LLR_vs_Uniform": {
                "mean": round(statistics.mean(la_vs_unif_true_la), 3),
                "sd": round(statistics.stdev(la_vs_unif_true_la), 3),
                "p05": round(la_vs_unif_true_la[int(0.05 * n_sims)], 3),
                "p95": round(la_vs_unif_true_la[int(0.95 * n_sims)], 3),
            },
            "threshold_alpha_005_vs_LB": round(thr_05, 3),
            "power_alpha_005_LA_vs_LB": round(pow_05, 4),
            "threshold_alpha_001_vs_LB": round(thr_01, 3),
            "power_alpha_001_LA_vs_LB": round(pow_01, 4),
            "zero_threshold_LA_sensitivity": round(acc_la, 4),
            "zero_threshold_LB_specificity": round(acc_lb, 4),
        }

    # 4. Branch 13.1 Structural Register Log-Odds Weights (Admin_NonZ vs Core_Libation_45)
    b4b = json.loads(B4B_REPORT_PATH.read_text(encoding="utf-8"))
    core_ids: Set[str] = {x["doc_id"] for x in b4b["task_4b1_votive_slot_grammar"]["aligned_inscriptions"]}
    admin_ids = [did for did in sorted(kc.keys()) if not re.search(r"Z[a-g]", did)]

    def doc_flags(did: str) -> Tuple[bool, bool, bool]:
        tws = [t for t in (kc[did].get("transliteratedWords") or []) if isinstance(t, str) and t.strip() not in ("", "\n", "𐄁")]
        return (
            any(is_numeral_token(t) for t in tws),
            any(is_fraction_token(t) for t in tws),
            any(is_logogram_token(t) for t in tws),
        )

    admin_flags = [doc_flags(d) for d in admin_ids]
    core_flags = [doc_flags(d) for d in sorted(core_ids)]

    def smoothed_rate(flags: List[Tuple[bool, bool, bool]], idx: int, a_: float = 0.5) -> Tuple[int, int, float]:
        k = sum(1 for f in flags if f[idx])
        n = len(flags)
        return k, n, (k + a_) / (n + 2 * a_)

    reg_weights: Dict[str, Any] = {
        "n_admin_docs": len(admin_ids),
        "n_core_libation_docs": len(core_ids),
        "smoothing_alpha": 0.5,
        "features": {},
    }
    for idx, fname in enumerate(("has_numeral", "has_fraction", "has_logogram")):
        kA, nA, pA = smoothed_rate(admin_flags, idx)
        kV, nV, pV = smoothed_rate(core_flags, idx)
        reg_weights["features"][fname] = {
            "admin_count": kA,
            "admin_rate_smoothed": round(pA, 6),
            "votive_count": kV,
            "votive_rate_smoothed": round(pV, 6),
            "log2_odds_if_present": round(math.log2(pA / pV), 6),
            "log2_odds_if_absent": round(math.log2((1.0 - pA) / (1.0 - pV)), 6),
        }

    elapsed = time.time() - t0
    print(f"[task16.2] Completed unseen inventory & prospective baseline in {elapsed:.2f}s", flush=True)
    return {
        "runtime_sec": round(elapsed, 2),
        "inventory_summary": {
            "navarre_unpublished_count": len(nav_unpublished),
            "navarre_unread_count": len(nav_unread),
            "js_parse_error_count": len(js_parse_error_details),
            "kaphtor_empty_word_layer_count": len(empty_kaphtor),
            "js_valid_empty_word_layer_count": len(empty_js_valid),
            "sigla_empty_words_count": len(empty_sigla),
        },
        "spotlight_unseen_records": spotlight_records,
        "navarre_unpublished_records": nav_unpublished,
        "js_parse_error_blocks": list(js_parse_error_details.values()),
        "kaphtor_empty_word_layer_records": empty_kaphtor,
        "sigla_empty_words_records": empty_sigla[:50],
        "prospective_baseline_parameters": {
            "alphabet_size_V": V,
            "laplace_alpha": alpha,
            "uniform_log_prob": unif_logp,
            "linear_a_intact_types_pos_table": la_pos_types,
            "linear_a_intact_tokens_pos_table": la_pos_tokens,
            "linear_b_types_pos_table": lb_pos_types,
            "llr_power_simulations": llr_power_sims,
            "branch13_1_register_log_odds_weights": reg_weights,
        },
    }


# ---------------------------------------------------------------------------
# Task 16.3: High-ROI Structural Micro-Checks
# ---------------------------------------------------------------------------

def count_reduplications(words: Sequence[Tuple[Key, ...]]) -> dict:
    """Count exact adjacent reduplicated bigrams (X-X) and full-word reduplications (X-Y-X-Y / u+u)."""
    adj_words = []
    adj_pair_counts = collections.Counter()
    full_xyxy_words = []
    for w in words:
        has_xx = False
        for i in range(len(w) - 1):
            if w[i] == w[i + 1]:
                has_xx = True
                adj_pair_counts[fmt_key(w[i])] += 1
        if has_xx:
            adj_words.append(w)
        # Full-word reduplication: len >= 4, even length, first half == second half (e.g. X-Y-X-Y)
        if len(w) >= 4 and len(w) % 2 == 0 and w[: len(w) // 2] == w[len(w) // 2 :]:
            full_xyxy_words.append(w)
    return {
        "n_types": len(words),
        "n_adj_xx_words": len(adj_words),
        "adj_xx_rate": len(adj_words) / len(words) if words else 0.0,
        "n_adj_xx_bigrams": sum(adj_pair_counts.values()),
        "adj_xx_by_sign": dict(adj_pair_counts.most_common()),
        "adj_xx_words": adj_words,
        "n_full_xyxy_words": len(full_xyxy_words),
        "full_xyxy_words": full_xyxy_words,
    }


def run_task_16_3a_reduplication(
    la_sigla: dict, lb_full_types: List[Tuple[Key, ...]]
) -> dict:
    n_null = 500
    subcorpora = {
        "All": la_sigla["intact_all_types"],
        "Admin": la_sigla["intact_admin_types"],
        "Votive": la_sigla["intact_votive_types"],
    }
    out: Dict[str, Any] = {"n_nulls": n_null, "subcorpora": {}}

    for s_idx, (sname, wtypes) in enumerate(subcorpora.items()):
        obs = count_reduplications(wtypes)
        gen_s1, gen_s2 = build_s1_s2_generators(wtypes)
        n_t = len(wtypes)

        s1_xx, s2_xx, lb_xx = [], [], []
        s1_xy, s2_xy, lb_xy = [], [], []
        for rep in range(n_null):
            rng = random.Random(SEED + 300000 + s_idx * 10000 + rep)
            c1 = count_reduplications(gen_s1(rng, n_t))
            c2 = count_reduplications(gen_s2(rng, n_t))
            clb = count_reduplications(rng.sample(lb_full_types, min(n_t, len(lb_full_types))))
            s1_xx.append(c1["n_adj_xx_words"])
            s2_xx.append(c2["n_adj_xx_words"])
            lb_xx.append(clb["n_adj_xx_words"])
            s1_xy.append(c1["n_full_xyxy_words"])
            s2_xy.append(c2["n_full_xyxy_words"])
            lb_xy.append(clb["n_full_xyxy_words"])

        def null_stats(obs_v: int, null_vals: List[int]) -> dict:
            mu = statistics.mean(null_vals)
            sd = statistics.stdev(null_vals) if len(null_vals) > 1 else 0.0
            z = (obs_v - mu) / sd if sd > 1e-12 else 0.0
            p_ge = (1 + sum(1 for x in null_vals if x >= obs_v)) / (len(null_vals) + 1)
            p_le = (1 + sum(1 for x in null_vals if x <= obs_v)) / (len(null_vals) + 1)
            return {
                "null_mean": round(mu, 3),
                "null_sd": round(sd, 3),
                "z_score": round(z, 3),
                "p_enriched": round(p_ge, 5),
                "p_depleted": round(p_le, 5),
            }

        st_s1_xx = null_stats(obs["n_adj_xx_words"], s1_xx)
        st_s2_xx = null_stats(obs["n_adj_xx_words"], s2_xx)
        st_lb_xx = null_stats(obs["n_adj_xx_words"], lb_xx)
        st_s1_xy = null_stats(obs["n_full_xyxy_words"], s1_xy)
        st_s2_xy = null_stats(obs["n_full_xyxy_words"], s2_xy)
        st_lb_xy = null_stats(obs["n_full_xyxy_words"], lb_xy)

        attested_xx_list = []
        for w in obs["adj_xx_words"]:
            attested_xx_list.append({
                "word": fmt_word(w),
                "length": len(w),
                "docs": sorted(la_sigla["word_docs"][w]),
                "registers": sorted(la_sigla["word_regs"][w]),
            })
        attested_xy_list = [
            {
                "word": fmt_word(w),
                "length": len(w),
                "docs": sorted(la_sigla["word_docs"][w]),
                "registers": sorted(la_sigla["word_regs"][w]),
            }
            for w in obs["full_xyxy_words"]
        ]

        out["subcorpora"][sname] = {
            "n_types": n_t,
            "adj_xx": {
                "obs_words": obs["n_adj_xx_words"],
                "obs_rate": round(obs["adj_xx_rate"], 4),
                "obs_bigrams": obs["n_adj_xx_bigrams"],
                "by_sign": obs["adj_xx_by_sign"],
                "vs_S1": st_s1_xx,
                "vs_S2": st_s2_xx,
                "best_control_p_enriched": round(max(st_s1_xx["p_enriched"], st_s2_xx["p_enriched"]), 5),
                "vs_LinearB_size_matched": st_lb_xx,
                "attested_words": attested_xx_list,
            },
            "full_xyxy": {
                "obs_words": obs["n_full_xyxy_words"],
                "vs_S1": st_s1_xy,
                "vs_S2": st_s2_xy,
                "best_control_p_enriched": round(max(st_s1_xy["p_enriched"], st_s2_xy["p_enriched"]), 5),
                "vs_LinearB_size_matched": st_lb_xy,
                "attested_words": attested_xy_list,
            },
        }
    return out


def run_task_16_3b_cross_line_breaks() -> dict:
    """Audit physical line breaks (`\n` in `transcription`) vs word boundaries (`words` &
    `transliteratedWords`) in `kaphtor_corpus.json`, broken down by site and support type,
    and cross-checked against `kaphtor_sigla_db.json`."""
    kc = json.loads(KAPHTOR_CORPUS_PATH.read_text(encoding="utf-8"))
    sdb = json.loads(SIGLA_DB_PATH.read_text(encoding="utf-8"))["documents"]
    sigla_keys = {(d.get("corpus_key") or sid.replace(" ", "")).strip() for sid, d in sdb.items()}

    def classify_tw(tw: str) -> str:
        s = tw.strip()
        if s in ("𐄁", "—", ""):
            return "divider"
        if is_numeral_token(s) or is_fraction_token(s):
            return "numeral"
        if is_logogram_token(s):
            return "logogram"
        return "word"

    tot_docs_with_breaks = 0
    aligned_docs = 0
    unaligned_docs = 0
    counts = collections.Counter()
    by_site: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    by_support: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    mid_word_examples: List[dict] = []
    mid_word_in_sigla = 0
    mid_word_total = 0

    for did, doc in sorted(kc.items()):
        trans = doc.get("transcription") or ""
        if "\n" not in trans:
            continue
        tot_docs_with_breaks += 1
        words_raw = doc.get("words") or []
        tws_raw = doc.get("transliteratedWords") or []

        # Build stripped stream from transcription & record physical \n offsets
        clean_chars = []
        nl_offsets: List[int] = []
        for ch in trans:
            if ch == "\n":
                nl_offsets.append(len(clean_chars))
            elif ch not in (" ", "\t", "\r"):
                clean_chars.append(ch)
        trans_stream = "".join(clean_chars)

        # Build token spans from words (excluding \n)
        toks = []
        for idx, w in enumerate(words_raw):
            if not isinstance(w, str) or w == "\n":
                continue
            w_clean = w.replace("\n", "").replace(" ", "").replace("\t", "")
            if not w_clean:
                continue
            tw = tws_raw[idx] if idx < len(tws_raw) else ""
            toks.append((w_clean, tw))

        word_stream = "".join(w for w, _ in toks)
        if word_stream != trans_stream:
            unaligned_docs += 1
            continue
        aligned_docs += 1

        # Build spans [start, end)
        spans: List[Tuple[int, int, str, str]] = []
        pos = 0
        for w_clean, tw in toks:
            spans.append((pos, pos + len(w_clean), w_clean, tw))
            pos += len(w_clean)

        site = (doc.get("site") or "UNKNOWN").strip() or "UNKNOWN"
        support = (doc.get("support") or "UNKNOWN").strip() or "UNKNOWN"

        for off in nl_offsets:
            if off == 0 or off == len(trans_stream):
                continue
            # Check if off falls strictly inside any span
            inside = None
            for st, en, wc, tw in spans:
                if st < off < en:
                    inside = (st, en, wc, tw)
                    break
            if inside is None:
                cat = "word_boundary"
            else:
                st, en, wc, tw = inside
                tcat = classify_tw(tw)
                if tcat == "word":
                    cat = "mid_word"
                    mid_word_total += 1
                    if did in sigla_keys:
                        mid_word_in_sigla += 1
                    if len(mid_word_examples) < 30:
                        split_idx = off - st
                        mid_word_examples.append({
                            "doc_id": did,
                            "site": site,
                            "support": support,
                            "word": tw,
                            "split_after_sign_n": split_idx,
                            "word_sign_len": en - st,
                        })
                elif tcat == "numeral":
                    cat = "mid_numeral"
                else:
                    cat = "mid_other"
            counts[cat] += 1
            by_site[site][cat] += 1
            by_support[support][cat] += 1

    tot_breaks = sum(counts.values())

    def summarize_counter(c: collections.Counter) -> dict:
        t = sum(c.values())
        return {
            "total_breaks": t,
            "word_boundary": c["word_boundary"],
            "mid_word": c["mid_word"],
            "mid_numeral": c["mid_numeral"],
            "mid_other": c["mid_other"],
            "mid_word_rate": round(c["mid_word"] / t, 4) if t else 0.0,
            "boundary_rate": round(c["word_boundary"] / t, 4) if t else 0.0,
        }

    return {
        "docs_with_physical_line_breaks": tot_docs_with_breaks,
        "aligned_docs": aligned_docs,
        "unaligned_docs": unaligned_docs,
        "sigla_db_note": "kaphtor_sigla_db.json stores linear 1..N sign positions without line coordinates; cross-referenced by corpus_key.",
        "mid_word_breaks_in_sigla_docs": mid_word_in_sigla,
        "overall": summarize_counter(counts),
        "by_site": {
            k: summarize_counter(v)
            for k, v in sorted(by_site.items(), key=lambda kv: -sum(kv[1].values()))
        },
        "by_support": {
            k: summarize_counter(v)
            for k, v in sorted(by_support.items(), key=lambda kv: -sum(kv[1].values()))
        },
        "mid_word_examples": mid_word_examples,
    }


def run_task_16_3c_toponym_header_test() -> dict:
    """Test whether shared LA<->LB canonical Crete toponyms (and all shared LA<->LB words)
    are enriched in tablet header position (line 1 / first word of tablet) in Admin tablets."""
    lb_map = parse_words_in_linearb()
    kc = json.loads(KAPHTOR_CORPUS_PATH.read_text(encoding="utf-8"))
    kn_cand = json.loads(KN_CANDIDATES_PATH.read_text(encoding="utf-8")) if KN_CANDIDATES_PATH.is_file() else {}
    kn_all_clean_set = set(kn_cand.get("kn_all_clean", {}).keys())

    def norm_word(raw: str, allow_damaged: bool = False) -> Optional[str]:
        s = raw.strip().translate(SUBSCRIPT_MAP)
        if not allow_damaged and any(ch in s for ch in "[]?…"):
            return None
        s = re.sub(r"[\[\]\(\)?…•·'\".,;:]", "", s).strip()
        if not s or is_numeral_token(s) or is_fraction_token(s):
            return None
        parts = [p.strip().upper() for p in s.split("-") if p.strip()]
        if len(parts) < 2:
            return None
        # Exclude pure logograms
        if all(p in ADMIN_LOGOGRAMS for p in parts):
            return None
        return "-".join(parts)

    # Extract per-tablet word sequences for Admin tablets (non-Z)
    # Record both all Admin docs and multi-word Admin tablets (>= 2 clean words)
    tablet_words: Dict[str, List[Tuple[str, int, int]]] = {}  # did -> [(word, line_no, word_idx)]
    topo_all_docs: Dict[str, List[dict]] = collections.defaultdict(list)

    for did, doc in sorted(kc.items()):
        is_z = bool(re.search(r"Z[a-g]", did))
        tws = doc.get("transliteratedWords") or []
        line_no = 1
        word_idx = 0
        seq: List[Tuple[str, int, int]] = []
        for t in tws:
            if not isinstance(t, str):
                continue
            if t == "\n":
                line_no += 1
                continue
            w_clean = norm_word(t, allow_damaged=False)
            w_any = norm_word(t, allow_damaged=True)
            if w_any in CANONICAL_CRETE_TOPONYMS:
                topo_all_docs[w_any].append({
                    "doc_id": did,
                    "register": "Votive_Z" if is_z else "Admin",
                    "support": doc.get("support") or "",
                    "raw_token": t,
                    "clean": w_clean is not None,
                    "line_no": line_no,
                    "word_idx": word_idx + 1 if w_clean else None,
                })
            if not is_z and w_clean is not None:
                word_idx += 1
                seq.append((w_clean, line_no, word_idx))
        if not is_z and seq:
            tablet_words[did] = seq

    multi_word_tablets = {d: s for d, s in tablet_words.items() if len(s) >= 2}

    def run_header_enrichment(
        target_set: Set[str],
        docs_map: Dict[str, List[Tuple[str, int, int]]],
        header_mode: str,
        n_perm: int = 5000,
        seed_offset: int = 0,
    ) -> dict:
        # header_mode: "line1" or "first_word"
        a_hdr = b_non = c_hdr = d_non = 0
        target_occ_by_word = collections.Counter()
        target_hdr_by_word = collections.Counter()
        per_doc_struct: List[Tuple[int, int, int]] = []  # (n_words, n_hdr, n_target)

        for did, seq in sorted(docs_map.items()):
            n_w = len(seq)
            n_h = 0
            n_t = 0
            for w, lno, widx in seq:
                is_h = (lno == 1) if header_mode == "line1" else (widx == 1)
                is_t = w in target_set
                if is_h:
                    n_h += 1
                if is_t:
                    n_t += 1
                    target_occ_by_word[w] += 1
                    if is_h:
                        target_hdr_by_word[w] += 1
                        a_hdr += 1
                    else:
                        b_non += 1
                else:
                    if is_h:
                        c_hdr += 1
                    else:
                        d_non += 1
            if n_t > 0:
                per_doc_struct.append((n_w, n_h, n_t))

        fish = fisher_exact_2x2(a_hdr, b_non, c_hdr, d_non)

        # Within-tablet permutation null (N = 5,000): permute which word slots in each tablet are target
        rng = random.Random(SEED + 700000 + seed_offset)
        null_hdrs = []
        for _ in range(n_perm):
            tot_h = 0
            for n_w, n_h, n_t in per_doc_struct:
                # Hypergeometric draw of n_t slots out of n_w where n_h are headers
                # Fast exact simulation via random.sample on range(n_w)
                if n_t == 1:
                    if rng.randrange(n_w) < n_h:
                        tot_h += 1
                else:
                    picks = rng.sample(range(n_w), n_t)
                    tot_h += sum(1 for p in picks if p < n_h)
            null_hdrs.append(tot_h)

        mu = statistics.mean(null_hdrs) if null_hdrs else 0.0
        sd = statistics.stdev(null_hdrs) if len(null_hdrs) > 1 else 0.0
        z = (a_hdr - mu) / sd if sd > 1e-12 else 0.0
        p_perm = (1 + sum(1 for x in null_hdrs if x >= a_hdr)) / (n_perm + 1)

        return {
            "header_mode": header_mode,
            "n_docs": len(docs_map),
            "target_tokens": a_hdr + b_non,
            "target_in_header": a_hdr,
            "target_header_rate": round(a_hdr / (a_hdr + b_non), 4) if (a_hdr + b_non) else 0.0,
            "other_tokens": c_hdr + d_non,
            "other_in_header": c_hdr,
            "other_header_rate": round(c_hdr / (c_hdr + d_non), 4) if (c_hdr + d_non) else 0.0,
            "table_2x2": [[a_hdr, b_non], [c_hdr, d_non]],
            "fisher": fish,
            "within_tablet_perm_5000": {
                "null_mean": round(mu, 3),
                "null_sd": round(sd, 3),
                "z_score": round(z, 3),
                "p_enriched": round(p_perm, 5),
            },
            "top_target_words": [
                {"word": w, "total": cnt, "in_header": target_hdr_by_word[w]}
                for w, cnt in target_occ_by_word.most_common(12)
            ],
        }

    # Pre-defined classes
    shared_mwenge_set = set(lb_map.keys())
    # Top word in shared_mwenge_set on multi_word_tablets
    mw_counts = collections.Counter(
        w for seq in multi_word_tablets.values() for w, _, _ in seq if w in shared_mwenge_set
    )
    top_mw_word = mw_counts.most_common(1)[0][0] if mw_counts else ""

    topo_counts_all = collections.Counter(
        w for seq in tablet_words.values() for w, _, _ in seq if w in CANONICAL_CRETE_TOPONYMS
    )
    top_topo_word = topo_counts_all.most_common(1)[0][0] if topo_counts_all else ""

    results = {
        "canonical_crete_toponyms_checked": sorted(CANONICAL_CRETE_TOPONYMS),
        "attested_canonical_toponyms_all_la": dict(topo_all_docs),
        "shared_words_in_linearb_count": len(shared_mwenge_set),
        "knossos_lb_clean_vocab_count": len(kn_all_clean_set),
        "tests": {
            "canonical_toponyms_all_admin_line1": run_header_enrichment(
                CANONICAL_CRETE_TOPONYMS, tablet_words, "line1", n_perm=5000, seed_offset=1
            ),
            "canonical_toponyms_all_admin_first_word": run_header_enrichment(
                CANONICAL_CRETE_TOPONYMS, tablet_words, "first_word", n_perm=5000, seed_offset=2
            ),
            "canonical_toponyms_multiword_tablets_first_word": run_header_enrichment(
                CANONICAL_CRETE_TOPONYMS, multi_word_tablets, "first_word", n_perm=5000, seed_offset=3
            ),
            "canonical_toponyms_drop_top_word": {
                "dropped_word": top_topo_word,
                "result": run_header_enrichment(
                    CANONICAL_CRETE_TOPONYMS - {top_topo_word}, tablet_words, "first_word", n_perm=5000, seed_offset=4
                ),
            },
            "all_shared_la_lb_multiword_tablets_line1": run_header_enrichment(
                shared_mwenge_set, multi_word_tablets, "line1", n_perm=5000, seed_offset=5
            ),
            "all_shared_la_lb_multiword_tablets_first_word": run_header_enrichment(
                shared_mwenge_set, multi_word_tablets, "first_word", n_perm=5000, seed_offset=6
            ),
            "all_shared_la_lb_multiword_drop_top_word_first_word": {
                "dropped_word": top_mw_word,
                "result": run_header_enrichment(
                    shared_mwenge_set - {top_mw_word}, multi_word_tablets, "first_word", n_perm=5000, seed_offset=7
                ),
            },
            "kn_all_clean_overlap_multiword_tablets_first_word": run_header_enrichment(
                kn_all_clean_set, multi_word_tablets, "first_word", n_perm=5000, seed_offset=8
            ),
        },
    }
    return results


# ---------------------------------------------------------------------------
# Markdown Report Writer
# ---------------------------------------------------------------------------

def ascii_curve(t1: dict, mode: str) -> str:
    """Render a clean ASCII qualification curve across N_types."""
    n_grid = t1["n_grid"]
    lines = [
        f"Qualification Curve ({mode} mode): True Family Recall vs. Gibberish FP Rate",
        "N_types | LB-Full | LB-Name | Cl.Grk  | Hebrew  | Latin   | Gibb-FP | Net(LB-F) | Net(Heb)",
        "--------+---------+---------+---------+---------+---------+---------+-----------+---------",
    ]
    for n_t in n_grid:
        ns = str(n_t)
        def fmt_rec(k: str) -> str:
            v = t1["positive_languages"][f"{k}_{mode}"]["by_n"][ns]["recall"]
            return f"{100*v:5.1f}% " if v is not None else "   NA  "
        fp = t1["net_qualification_margins"][mode][ns]["gibberish_fp_any_max"]
        nm_lb = t1["net_qualification_margins"][mode][ns][f"lb_full_{mode}"]
        nm_hb = t1["net_qualification_margins"][mode][ns][f"hebrew_{mode}"]
        marker = " <-- LA (447)" if n_t == 447 else ""
        lines.append(
            f"{n_t:7d} | {fmt_rec('lb_full')} | {fmt_rec('lb_name')} | {fmt_rec('greek')} | "
            f"{fmt_rec('hebrew')} | {fmt_rec('latin')} | {100*fp:5.1f}%  | {100*nm_lb:+7.1f}%  | {100*nm_hb:+6.1f}%{marker}"
        )
    return "\n".join(lines)


def write_markdown_report(out: dict) -> None:
    t1 = out["task16_1_qualification_curve"]
    t2 = out["task16_2_unseen_and_prospective"]
    t3a = out["task16_3a_reduplication_census"]
    t3b = out["task16_3b_cross_line_breaks"]
    t3c = out["task16_3c_toponym_header_test"]

    md: List[str] = []
    md.append("# Branch 16 — Language-ID Qualification Curve, Prospective Freeze Baseline & Structural Micro-Checks")
    md.append("")
    md.append(
        f"- **Generated:** `{out['timestamp']}` | **Runtime:** `{out['runtime_sec']:.2f}s` | "
        f"**Seed:** `{SEED}` | **Pure Python 3.13 stdlib** | **Zero semantic leakage** | **Strict Prospective Blindness Firewall**"
    )
    md.append("")

    # --- Task 16.1 ---
    md.append("## 1. Task 16.1 — General Language-ID Qualification Curve (Test I `omission` & `plene`)")
    md.append("")
    md.append(
        f"- **Benchmark:** `1` replicate at `N=447` (`n_perm={t1['n_perm']}` consonant-series permutations) = `{t1['benchmark_1rep_ms']:.2f} ms`; "
        f"full sweep (`{len(t1['n_grid'])}` sample sizes × `R={t1['replicates_per_cell']}` replicates × `14` language/null conditions + broken-edge stress test) completed in **`{t1['runtime_sec']:.2f}s`**."
    )
    la_om = t1["real_la_reference_447"]["omission"]
    la_pl = t1["real_la_reference_447"]["plene"]
    md.append(
        f"- **Linear A Position on Curve (`N = 447` strict edge-intact types):** "
        f"`omission` → winner `{la_om['winner']}` (`M_sem={la_om['semitic_margin']:+.2f}`, `p_M={la_om['semitic_p_margin']:.5f}`); "
        f"`plene` → winner `{la_pl['winner']}` (`M_sem={la_pl['semitic_margin']:+.2f}`, `p_M={la_pl['semitic_p_margin']:.5f}`)."
    )
    dmg = t1["la_empirical_damage_rates"]
    md.append(
        f"- **Empirical Linear A Damage Rate (`kaphtor_sigla_db.json`):** `{dmg['total_valid_sigla_words']}` valid CV words; "
        f"`{dmg['internal_bad_words']}` internally uncertain/erased + `{dmg['edge_broken_words']}` edge-broken "
        f"(`{100*dmg['overall_non_intact_rate']:.1f}%` overall non-intact; `{100*dmg['edge_broken_among_clean_internal']:.1f}%` edge-broken among internally clean words)."
    )
    md.append("")

    for mode in ("omission", "plene"):
        md.append(f"### Qualification Curve (`{mode}` mode)")
        md.append("")
        md.append("```text")
        md.append(ascii_curve(t1, mode))
        md.append("```")
        md.append("")
        md.append("| `N_types` | LB Full Recall | LB Name-Heavy Recall | Classical Greek Recall | Hebrew Recall | Latin Recall | `S1` FP (Any / Sem) | `S2` FP (Any / Sem) | Net Margin (LB Full) | Net Margin (Hebrew) |")
        md.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for n_t in t1["n_grid"]:
            ns = str(n_t)
            def rfmt(k: str) -> str:
                v = t1["positive_languages"][f"{k}_{mode}"]["by_n"][ns]["recall"]
                return f"{100*v:.1f}%" if v is not None else "NA"
            s1 = t1["gibberish_nulls"][mode]["S1_positional"][ns]
            s2 = t1["gibberish_nulls"][mode]["S2_bigram"][ns]
            nm = t1["net_qualification_margins"][mode][ns]
            n_lbl = f"**{n_t} (LA)**" if n_t == 447 else str(n_t)
            md.append(
                f"| {n_lbl} | {rfmt('lb_full')} | {rfmt('lb_name')} | {rfmt('greek')} | {rfmt('hebrew')} | {rfmt('latin')} | "
                f"{100*s1['fp_any_rate']:.0f}% / {100*s1['fp_semitic_rate']:.0f}% | "
                f"{100*s2['fp_any_rate']:.0f}% / {100*s2['fp_semitic_rate']:.0f}% | "
                f"**{100*nm[f'lb_full_{mode}']:+.1f}%** | **{100*nm[f'hebrew_{mode}']:+.1f}%** |"
            )
        md.append("")

    md.append("### Broken-Edge Realism Stress Test (`N = 447`, `30%` 1-Sign Edge Truncation, `R = 20`)")
    md.append("")
    md.append("| Corpus | Mode | True Family | Clean Recall (`447`) | Broken-Edge Recall (`30%` trunc) | `Δ Recall` | Broken Win Rate | Mean Margin |")
    md.append("|---|---|---|---:|---:|---:|---:|---:|")
    for bkey, bd in t1["broken_edge_stress_447"].items():
        md.append(
            f"| {bd['label']} | `{bd['mode']}` | `{bd['true_family']}` | {100*bd['clean_recall_447']:.1f}% | "
            f"**{100*bd['broken_recall_447']:.1f}%** | {100*bd['delta_recall']:+.1f}% | "
            f"{100*bd['broken_win_rate']:.1f}% | {bd['mean_margin']:+.2f} |"
        )
    md.append("")

    # --- Task 16.2 ---
    md.append("## 2. Task 16.2 — Unseen / Unpublished Inscriptions Inventory & Prospective Baseline Parameters")
    md.append("")
    inv = t2["inventory_summary"]
    md.append(
        f"- **Local Pinned Scan Only:** `navarre_corpus.json` (`{inv['navarre_unpublished_count']}` unpublished, `{inv['navarre_unread_count']}` unread), "
        f"`lineara_inscriptions.js` (`{inv['js_parse_error_count']}` parse-error blocks, `{inv['js_valid_empty_word_layer_count']}` valid empty-word records), "
        f"`kaphtor_corpus.json` (`{inv['kaphtor_empty_word_layer_count']}` empty-word records), `kaphtor_sigla_db.json` (`{inv['sigla_empty_words_count']}` docs with 0 words)."
    )
    md.append("")
    md.append("### Spotlight Unseen / Empty-Layer Records")
    md.append("")
    md.append("| ID | Site | Support | Navarre Unpub? | Navarre Glyph Layer | JS Parse Err? | In Kaphtor? | Glyph Empty/Placeholder? | Word Layer Empty? | Image Empty? |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for rec in t2["spotlight_unseen_records"]:
        md.append(
            f"| `{rec['id']}` | {rec['site']} | {rec['support']} | {rec['navarre_unpublished']} | "
            f"`{rec['navarre_glyph_layer']}` | {rec['in_js_parse_errors']} | {rec['in_kaphtor_corpus']} | "
            f"{rec['glyph_layer_empty_or_placeholder']} | {rec['word_layer_empty']} | {rec['image_layer_empty']} |"
        )
    md.append("")
    md.append("### Sign-Position LLR Power-Floor Simulations (`LA` vs. `LB`, `1,000` Draws per Length)")
    md.append("")
    md.append("| Unseen Text Length (words) | True LA `LLR(LA/LB)` Mean ± SD | True LB `LLR(LA/LB)` Mean ± SD | Power (`α=0.05` vs LB) | Power (`α=0.01` vs LB) | `LLR>0` Sensitivity (LA) | `LLR<0` Specificity (LB) |")
    md.append("|---:|---:|---:|---:|---:|---:|---:|")
    for m_str, sim in t2["prospective_baseline_parameters"]["llr_power_simulations"].items():
        la_s = sim["true_LA_LLR_vs_LB"]
        lb_s = sim["true_LB_LLR_vs_LB"]
        md.append(
            f"| {m_str} | {la_s['mean']:+.2f} ± {la_s['sd']:.2f} | {lb_s['mean']:+.2f} ± {lb_s['sd']:.2f} | "
            f"**{100*sim['power_alpha_005_LA_vs_LB']:.1f}%** | **{100*sim['power_alpha_001_LA_vs_LB']:.1f}%** | "
            f"{100*sim['zero_threshold_LA_sensitivity']:.1f}% | {100*sim['zero_threshold_LB_specificity']:.1f}% |"
        )
    md.append("")
    md.append("### Branch 13.1 Structural Register Log2-Odds Weights (`Admin` vs. `Core Libation 45`)")
    md.append("")
    md.append("| Feature | Admin Rate (smoothed) | Votive Rate (smoothed) | `log2(pA/pV)` (Present) | `log2((1-pA)/(1-pV))` (Absent) |")
    md.append("|---|---:|---:|---:|---:|")
    for fname, fd in t2["prospective_baseline_parameters"]["branch13_1_register_log_odds_weights"]["features"].items():
        md.append(
            f"| `{fname}` | {100*fd['admin_rate_smoothed']:.2f}% ({fd['admin_count']}) | "
            f"{100*fd['votive_rate_smoothed']:.2f}% ({fd['votive_count']}) | "
            f"**{fd['log2_odds_if_present']:+.4f}** | {fd['log2_odds_if_absent']:+.4f} |"
        )
    md.append("")

    # --- Task 16.3 ---
    md.append("## 3. Task 16.3 — High-ROI Structural Micro-Checks")
    md.append("")
    md.append("### 16.3a Syllabic Reduplication Census (`N = 500` `S1`, `S2`, and Size-Matched `Linear B` Nulls)")
    md.append("")
    md.append("| Subcorpus | Types (`N`) | Obs `X-X` Words (`%`) | `S1` Mean (`Z`, `p`) | `S2` Mean (`Z`, `p`) | Best Control `p` | Size-Matched `LB` Mean (`Z`, `p`) | Obs `X-Y-X-Y` |")
    md.append("|---|---:|---:|---|---|---|---|---:|")
    for sname in ("All", "Admin", "Votive"):
        sd = t3a["subcorpora"][sname]
        xx = sd["adj_xx"]
        xy = sd["full_xyxy"]
        md.append(
            f"| `{sname}` | {sd['n_types']} | **{xx['obs_words']}** ({100*xx['obs_rate']:.2f}%) | "
            f"{xx['vs_S1']['null_mean']:.2f} (`Z={xx['vs_S1']['z_score']:+.2f}`, `p={xx['vs_S1']['p_enriched']:.4f}`) | "
            f"{xx['vs_S2']['null_mean']:.2f} (`Z={xx['vs_S2']['z_score']:+.2f}`, `p={xx['vs_S2']['p_enriched']:.4f}`) | "
            f"**{xx['best_control_p_enriched']:.4f}** | "
            f"{xx['vs_LinearB_size_matched']['null_mean']:.2f} (`Z={xx['vs_LinearB_size_matched']['z_score']:+.2f}`, `p={xx['vs_LinearB_size_matched']['p_enriched']:.4f}`) | "
            f"{xy['obs_words']} |"
        )
    md.append("")
    md.append("**All Attested Edge-Intact Reduplicated (`X-X`) LA Words:**")
    md.append("")
    for row in t3a["subcorpora"]["All"]["adj_xx"]["attested_words"]:
        md.append(f"- `{row['word']}` (len {row['length']}, regs `{row['registers']}`, docs: `{', '.join(row['docs'][:6])}`)")
    if t3a["subcorpora"]["All"]["full_xyxy"]["attested_words"]:
        md.append("")
        md.append("**Full-Word (`X-Y-X-Y`) Reduplications:** " + ", ".join(f"`{r['word']}`" for r in t3a["subcorpora"]["All"]["full_xyxy"]["attested_words"]))
    md.append("")

    md.append("### 16.3b Cross-Line Word-Break Audit (`kaphtor_corpus.json`)")
    md.append("")
    ov = t3b["overall"]
    md.append(
        f"- **Aligned Docs with Physical Line Breaks:** `{t3b['aligned_docs']}/{t3b['docs_with_physical_line_breaks']}` "
        f"(`{ov['total_breaks']}` physical line breaks audited)."
    )
    md.append(
        f"- **Overall Split Rates:** Word-boundary = **`{ov['word_boundary']}` ({100*ov['boundary_rate']:.1f}%)** | "
        f"Mid-word = **`{ov['mid_word']}` ({100*ov['mid_word_rate']:.1f}%)** | "
        f"Mid-numeral = `{ov['mid_numeral']}` | Mid-other = `{ov['mid_other']}`."
    )
    md.append("")
    md.append("| Site (Top 10 by Breaks) | Total Breaks | Word Boundary | Mid-Word | Mid-Word Rate | Mid-Numeral |")
    md.append("|---|---:|---:|---:|---:|---:|")
    for site, sc in list(t3b["by_site"].items())[:10]:
        md.append(
            f"| {site} | {sc['total_breaks']} | {sc['word_boundary']} | {sc['mid_word']} | "
            f"**{100*sc['mid_word_rate']:.1f}%** | {sc['mid_numeral']} |"
        )
    md.append("")
    md.append("| Support Type | Total Breaks | Word Boundary | Mid-Word | Mid-Word Rate | Mid-Numeral |")
    md.append("|---|---:|---:|---:|---:|---:|")
    for sup, sc in list(t3b["by_support"].items())[:10]:
        md.append(
            f"| {sup} | {sc['total_breaks']} | {sc['word_boundary']} | {sc['mid_word']} | "
            f"**{100*sc['mid_word_rate']:.1f}%** | {sc['mid_numeral']} |"
        )
    md.append("")

    md.append("### 16.3c Shared `LA ↔ LB` Candidate Toponyms & Identical Words Header Test (`5,000` Within-Tablet Permutations)")
    md.append("")
    md.append(
        f"- **Canonical Crete Toponyms Attested in LA (All Docs, incl. Z-series & damaged):** "
        f"`{sorted(t3c['attested_canonical_toponyms_all_la'].keys())}`"
    )
    for tw, occs in sorted(t3c["attested_canonical_toponyms_all_la"].items()):
        md.append(f"  - `{tw}`: " + ", ".join(f"`{o['doc_id']}` ({o['register']}, {o['support']}, line {o['line_no']}, clean={o['clean']})" for o in occs))
    md.append("")
    md.append("| Test Class & Position | Target Header / Total | Other Header / Total | Fisher `p` (2-sided / greater) | `OR` | Within-Tablet Perm Mean (`Z`, `p`) |")
    md.append("|---|---:|---:|---|---:|---|")
    test_rows = [
        ("Canonical Toponyms (All Admin, Line 1)", t3c["tests"]["canonical_toponyms_all_admin_line1"]),
        ("Canonical Toponyms (All Admin, First Word)", t3c["tests"]["canonical_toponyms_all_admin_first_word"]),
        ("Canonical Toponyms (Multi-Word Tablets, First Word)", t3c["tests"]["canonical_toponyms_multiword_tablets_first_word"]),
        (f"Canonical Toponyms (Drop `{t3c['tests']['canonical_toponyms_drop_top_word']['dropped_word']}`, First Word)", t3c["tests"]["canonical_toponyms_drop_top_word"]["result"]),
        ("All 40 Shared `LA↔LB` Words (Multi-Word, Line 1)", t3c["tests"]["all_shared_la_lb_multiword_tablets_line1"]),
        ("All 40 Shared `LA↔LB` Words (Multi-Word, First Word)", t3c["tests"]["all_shared_la_lb_multiword_tablets_first_word"]),
        (f"All 40 Shared `LA↔LB` (Drop `{t3c['tests']['all_shared_la_lb_multiword_drop_top_word_first_word']['dropped_word']}`, First Word)", t3c["tests"]["all_shared_la_lb_multiword_drop_top_word_first_word"]["result"]),
        ("KN Clean LB Overlap (Multi-Word, First Word)", t3c["tests"]["kn_all_clean_overlap_multiword_tablets_first_word"]),
    ]
    for label, res in test_rows:
        f = res["fisher"]
        pm = res["within_tablet_perm_5000"]
        md.append(
            f"| {label} | {res['target_in_header']}/{res['target_tokens']} ({100*res['target_header_rate']:.1f}%) | "
            f"{res['other_in_header']}/{res['other_tokens']} ({100*res['other_header_rate']:.1f}%) | "
            f"`{f['p_two_sided']:.5f}` / `{f['p_greater']:.5f}` | {f['odds_ratio']:.2f} | "
            f"{pm['null_mean']:.2f} (`Z={pm['z_score']:+.2f}`, `p={pm['p_enriched']:.5f}`) |"
        )
    md.append("")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    t_start = time.time()
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = lid.sign_keys()
    alphabet = sorted(signs)

    # Load Linear B Full & Name-Heavy, and Linear A SigLA edge-intact
    lb_docs, _ = lid.linear_b_docs(signs)
    lb_full_types = sorted(set(pilot.flat(lb_docs)))
    lb_name_types = load_lb_name_heavy_types(sign_table, signs)
    la_sigla = load_sigla_intact_and_broken_stats(sign_table, signs)

    print(
        f"[init] LB full={len(lb_full_types)}, LB name-heavy={len(lb_name_types)}, "
        f"LA edge-intact={len(la_sigla['intact_all_types'])} "
        f"(Admin={len(la_sigla['intact_admin_types'])}, Votive={len(la_sigla['intact_votive_types'])})",
        flush=True,
    )

    cached = load_all_languages_once(tables, signs)

    t1 = run_task_16_1(cached, lb_full_types, lb_name_types, la_sigla, alphabet)
    t2 = run_task_16_2(la_sigla, lb_full_types, alphabet)
    t3a = run_task_16_3a_reduplication(la_sigla, lb_full_types)
    t3b = run_task_16_3b_cross_line_breaks()
    t3c = run_task_16_3c_toponym_header_test()

    total_sec = time.time() - t_start
    out = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runtime_sec": round(total_sec, 2),
        "seed": SEED,
        "task16_1_qualification_curve": t1,
        "task16_2_unseen_and_prospective": t2,
        "task16_3a_reduplication_census": t3a,
        "task16_3b_cross_line_breaks": t3b,
        "task16_3c_toponym_header_test": t3c,
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_markdown_report(out)
    print(f"[done] Wrote {OUT_JSON} and {OUT_MD} in {total_sec:.2f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
