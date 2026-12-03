#!/usr/bin/env python3
"""
Branch 4C: Aegean Triad Cross-Script Structural Analysis (CH, LA, LB) + Cypro-Minoan Audit.

Pure Python 3.13 stdlib implementation (zero third-party dependencies).
Reads ONLY pinned epigraphic corpora & paleographic correspondence tables:
  - data/pinned/aegean_scripts/*
  - data/pinned/kaphtor_sigla_db.json
  - data/pinned/kaphtor_corpus.json
  - data/pinned/kaphtor_linear_b_tokens.jsonl

Outputs:
  - reports/branch4c_cross_script.json
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

SEED = 20261203
SUBSAMPLE_REPS = 20
N_PERMUTATIONS = 10000

ROOT = Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
DATA_DIR = ROOT / "data" / "pinned"
AEGEAN_DIR = DATA_DIR / "aegean_scripts"
OUT_JSON = ROOT / "reports" / "branch4c_cross_script.json"

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

# Known Linear A / Aegean logogram abbreviations to exclude from syllabic Kaphtor corpus words
KNOWN_LOGOGRAMS = {
    "VIN", "OLE", "GRA", "FIC", "CYP", "VIR", "BOS", "OVIS", "SUS", "HORD",
    "OLIV", "LANA", "AROM", "TELA", "VAS", "FAR", "EQU", "CAP", "CERV", "MUL",
    "AES", "AUR", "LUNA", "ROTA", "CUR", "BIG", "CAPS", "GALEA", "TUN", "PUG",
    "HAS", "SAG", "ARM", "CORN", "PELLEM", "MEL", "MERI", "VINa", "VINb",
    "NI",  # wait: NI is AB30 syllabogram AND FIC logogram; keep NI in syllabic words!
}
KNOWN_LOGOGRAMS.discard("NI")


def norm_phon(val: Optional[str]) -> Optional[str]:
    if val is None:
        return None
    s = val.strip().translate(SUBSCRIPT_MAP).lower()
    return s if s else None


# ---------------------------------------------------------------------------
# 1. Corpus Loaders
# ---------------------------------------------------------------------------

def load_ch_corpus() -> Dict[str, object]:
    """Load Cretan Hieroglyphic clean sign sequences (CHIC 001-099)."""
    path = AEGEAN_DIR / "cretan_hieroglyphic_inscriptions.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    words_ge2: List[Tuple[str, ...]] = []
    standalone_1: List[Tuple[str, ...]] = []
    records_used = 0
    excluded_records = []

    for rec in data.get("records", []):
        rid = str(rec.get("id", ""))
        # Exclude Phaistos-coded Arkalochori Axe and summary ARCHANES_FORMULA duplicate record
        if rid in ("ARKALOCHORI_AXE", "ARCHANES_FORMULA"):
            excluded_records.append(rid)
            continue
        seqs = rec.get("sign_sequences") or []
        rec_has_valid = False
        for s in seqs:
            seq_str = s.get("sequence", "") if isinstance(s, dict) else str(s)
            if not seq_str:
                continue
            if "vacat" in seq_str.lower() or "AA" in seq_str:
                continue
            # Split by whitespace, vertical bar |, or slash /
            chunks = re.split(r"[\s|/]+", seq_str)
            for c in chunks:
                if not c:
                    continue
                # Strip brackets, uncertainty markers, initial cross, punctuation
                c_clean = re.sub(r"[\[\]\(\)<>?!'\".,;:•·+]", "", c)
                if not c_clean or c_clean in ("X", "x", "vacat", "vestigia", "-"):
                    continue
                if "-" in c_clean:
                    parts = [p for p in c_clean.split("-") if p]
                    valid = [p for p in parts if re.fullmatch(r"0\d\d", p) and 1 <= int(p) <= 99]
                    if len(valid) == len(parts) and len(valid) >= 2:
                        words_ge2.append(tuple(valid))
                        rec_has_valid = True
                else:
                    if re.fullmatch(r"0\d\d", c_clean) and 1 <= int(c_clean) <= 99:
                        standalone_1.append((c_clean,))
                        rec_has_valid = True
        if rec_has_valid:
            records_used += 1

    return {
        "words_ge2": words_ge2,
        "standalone_1": standalone_1,
        "records_total": len(data.get("records", [])),
        "records_used": records_used,
        "excluded_summary_or_non_chic": excluded_records,
    }


def load_la_sigla() -> Dict[str, object]:
    """Load Linear A strict edge-intact words (flag [0, 0]) from kaphtor_sigla_db.json."""
    path = DATA_DIR / "kaphtor_sigla_db.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    words_code_ge2: List[Tuple[str, ...]] = []
    words_phon_ge2: List[Tuple[str, ...]] = []
    standalone_code_1: List[Tuple[str, ...]] = []
    standalone_phon_1: List[Tuple[str, ...]] = []

    code_to_phon: Dict[str, str] = {}
    phon_to_codes: Dict[str, set] = defaultdict(set)

    # First pass: collect complete syllabogram code <-> phonetic mapping
    for doc in data.get("documents", {}).values():
        for p in doc.get("positions", []):
            if p.get("role") == "syllabogram" and p.get("read") and not p.get("erased") and not p.get("hidden"):
                for s in p.get("signs", []):
                    code = s.get("sign_id") or s.get("code")
                    phon = norm_phon(s.get("phon"))
                    if code and phon:
                        code_to_phon[code] = phon
                        phon_to_codes[phon].add(code)

    # Second pass: extract strict edge-intact (flag == [0, 0]) clean syllabogram words
    for doc in data.get("documents", {}).values():
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        for w in doc.get("words", []):
            fl = tuple(w.get("sigla_word_flag", []))
            if fl != (0, 0):
                continue
            pos_list = w.get("positions", [])
            codes: List[str] = []
            phons: List[str] = []
            ok = True
            for pid in pos_list:
                p = pos_map.get(pid)
                if not p or not p.get("read") or p.get("erased") or p.get("hidden"):
                    ok = False
                    break
                if p.get("role") != "syllabogram":
                    ok = False
                    break
                slist = p.get("signs", [])
                if len(slist) != 1:
                    ok = False
                    break
                s = slist[0]
                code = s.get("sign_id") or s.get("code")
                if not code:
                    ok = False
                    break
                phon = norm_phon(s.get("phon"))
                codes.append(code)
                phons.append(phon if phon else code)
            if ok:
                if len(codes) >= 2:
                    words_code_ge2.append(tuple(codes))
                    words_phon_ge2.append(tuple(phons))
                elif len(codes) == 1:
                    standalone_code_1.append(tuple(codes))
                    standalone_phon_1.append(tuple(phons))

    return {
        "words_code_ge2": words_code_ge2,
        "words_phon_ge2": words_phon_ge2,
        "standalone_code_1": standalone_code_1,
        "standalone_phon_1": standalone_phon_1,
        "code_to_phon": code_to_phon,
        "phon_to_codes": {k: sorted(v) for k, v in phon_to_codes.items()},
    }


def load_la_kaphtor_corpus(valid_syllabogram_phons: set) -> Dict[str, object]:
    """Load clean multi-sign syllabic words from kaphtor_corpus.json."""
    path = DATA_DIR / "kaphtor_corpus.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    words_ge2: List[Tuple[str, ...]] = []
    standalone_1: List[Tuple[str, ...]] = []

    for doc in data.values():
        tws = doc.get("transliteratedWords") or []
        for tw in tws:
            if not isinstance(tw, str):
                continue
            tw_s = tw.strip()
            if not tw_s or tw_s in ("\n", "𐄁") or re.fullmatch(r"[\d/.,]+", tw_s):
                continue
            if any(ch in tw_s for ch in "+[]?•≈()"):
                continue
            parts_raw = [p.strip() for p in tw_s.split("-") if p.strip()]
            if not parts_raw:
                continue
            # Filter out logograms; keep valid syllabograms or *NNN signs
            norm_parts: List[str] = []
            ok = True
            for p in parts_raw:
                if p.upper() in KNOWN_LOGOGRAMS:
                    ok = False
                    break
                if re.fullmatch(r"\*[0-9]+[A-Za-z]?", p):
                    norm_parts.append(p.upper())
                else:
                    pn = norm_phon(p)
                    if pn and (pn in valid_syllabogram_phons or re.fullmatch(r"[a-z]{1,3}[234]?", pn)):
                        # Exclude 3-letter uppercase logograms not in valid_syllabogram_phons
                        if len(pn) >= 3 and pn not in valid_syllabogram_phons and not pn[-1].isdigit():
                            ok = False
                            break
                        norm_parts.append(pn)
                    else:
                        ok = False
                        break
            if not ok:
                continue
            if len(norm_parts) >= 2:
                words_ge2.append(tuple(norm_parts))
            elif len(norm_parts) == 1:
                standalone_1.append(tuple(norm_parts))

    return {
        "words_ge2": words_ge2,
        "standalone_1": standalone_1,
        "documents_total": len(data),
    }


def load_lb_corpus() -> Dict[str, object]:
    """Load clean DAMOS-verified Linear B tokens from kaphtor_linear_b_tokens.jsonl."""
    path = DATA_DIR / "kaphtor_linear_b_tokens.jsonl"
    words_ge2: List[Tuple[str, ...]] = []
    standalone_1: List[Tuple[str, ...]] = []
    total_rows = 0

    with open(path, encoding="utf-8") as f:
        for line in f:
            total_rows += 1
            rec = json.loads(line)
            if rec.get("source_status") not in ("DAMOS_VERIFIED_EXACT", "DAMOS_VERIFIED_VARIANTS"):
                continue
            if rec.get("editorial_status") != "clean":
                continue
            tok = re.sub(r"['⸤⸥\[\]\(\)]", "", rec["token_normalized"]).strip()
            if not tok or "•" in tok:
                continue
            parts = [norm_phon(p) for p in tok.split("-") if p.strip()]
            parts = [p for p in parts if p]
            if len(parts) >= 2:
                words_ge2.append(tuple(parts))
            elif len(parts) == 1:
                standalone_1.append(tuple(parts))

    return {
        "words_ge2": words_ge2,
        "standalone_1": standalone_1,
        "rows_total": total_rows,
    }


# ---------------------------------------------------------------------------
# 2. Information-Theoretic Fingerprints
# ---------------------------------------------------------------------------

def shannon_entropy(counts: Counter) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return h


def compute_metrics(words: Sequence[Tuple[str, ...]]) -> Dict[str, object]:
    n_words = len(words)
    if n_words == 0:
        return {}

    lengths = [len(w) for w in words]
    mean_len = statistics.mean(lengths)
    median_len = statistics.median(lengths)
    pct_2 = 100.0 * sum(1 for l in lengths if l == 2) / n_words
    pct_3 = 100.0 * sum(1 for l in lengths if l == 3) / n_words
    pct_4 = 100.0 * sum(1 for l in lengths if l == 4) / n_words
    pct_5p = 100.0 * sum(1 for l in lengths if l >= 5) / n_words

    init_c: Counter = Counter()
    med_c: Counter = Counter()
    final_c: Counter = Counter()
    joint_pos_c: Counter = Counter()
    sign_c: Counter = Counter()
    pos_c: Counter = Counter()

    bigram_c: Counter = Counter()
    first_of_bg_c: Counter = Counter()

    word_c: Counter = Counter(words)

    for w in words:
        init_c[w[0]] += 1
        final_c[w[-1]] += 1
        joint_pos_c[(w[0], "init")] += 1
        joint_pos_c[(w[-1], "final")] += 1
        sign_c[w[0]] += 1
        sign_c[w[-1]] += 1
        pos_c["init"] += 1
        pos_c["final"] += 1
        for s in w[1:-1]:
            med_c[s] += 1
            joint_pos_c[(s, "med")] += 1
            sign_c[s] += 1
            pos_c["med"] += 1
        for a, b in zip(w, w[1:]):
            bigram_c[(a, b)] += 1
            first_of_bg_c[a] += 1

    h_init = shannon_entropy(init_c)
    h_med = shannon_entropy(med_c)
    h_final = shannon_entropy(final_c)

    # Positional mutual information I(sign; pos) = H(sign) + H(pos) - H(sign, pos)
    h_sign = shannon_entropy(sign_c)
    h_pos = shannon_entropy(pos_c)
    h_joint = shannon_entropy(joint_pos_c)
    mi_sign_pos = max(0.0, h_sign + h_pos - h_joint)

    # Bigram conditional entropy H(s_{t+1} | s_t) = H(s_t, s_{t+1}) - H(s_t)
    h_bg_joint = shannon_entropy(bigram_c)
    h_bg_first = shannon_entropy(first_of_bg_c)
    h_cond = max(0.0, h_bg_joint - h_bg_first)

    n_types = len(word_c)
    ttr = n_types / n_words
    hapax_types = sum(1 for c in word_c.values() if c == 1)
    hapax_ratio_types = hapax_types / n_types if n_types else 0.0
    hapax_ratio_tokens = hapax_types / n_words if n_words else 0.0

    return {
        "n_words": n_words,
        "n_sign_tokens": sum(lengths),
        "n_distinct_signs": len(sign_c),
        "n_word_types": n_types,
        "word_length": {
            "mean": round(mean_len, 4),
            "median": round(float(median_len), 4),
            "pct_2": round(pct_2, 2),
            "pct_3": round(pct_3, 2),
            "pct_4": round(pct_4, 2),
            "pct_5plus": round(pct_5p, 2),
        },
        "H_sign": round(h_sign, 4),
        "H_init": round(h_init, 4),
        "H_med": round(h_med, 4),
        "H_final": round(h_final, 4),
        "MI_sign_pos": round(mi_sign_pos, 4),
        "H_bigram_cond": round(h_cond, 4),
        "TTR": round(ttr, 4),
        "hapax_ratio_types": round(hapax_ratio_types, 4),
        "hapax_ratio_tokens": round(hapax_ratio_tokens, 4),
    }


def compute_size_equalized_metrics(
    words: Sequence[Tuple[str, ...]], target_n: int, reps: int = SUBSAMPLE_REPS, seed: int = SEED
) -> Dict[str, object]:
    rng = random.Random(seed)
    words_list = list(words)
    if len(words_list) <= target_n:
        m = compute_metrics(words_list)
        return {"target_n": target_n, "reps": 1, "note": "corpus_size == target_n (no subsampling needed)", "mean": m, "std": {}}

    samples = []
    for _ in range(reps):
        sub = rng.sample(words_list, target_n)
        samples.append(compute_metrics(sub))

    scalar_keys = [
        "n_sign_tokens", "n_distinct_signs", "n_word_types",
        "H_sign", "H_init", "H_med", "H_final", "MI_sign_pos",
        "H_bigram_cond", "TTR", "hapax_ratio_types", "hapax_ratio_tokens",
    ]
    wl_keys = ["mean", "median", "pct_2", "pct_3", "pct_4", "pct_5plus"]

    mean_out: Dict[str, object] = {"n_words": target_n, "word_length": {}}
    std_out: Dict[str, object] = {"word_length": {}}

    for k in scalar_keys:
        vals = [s[k] for s in samples]
        mean_out[k] = round(statistics.mean(vals), 4)
        std_out[k] = round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0

    for k in wl_keys:
        vals = [s["word_length"][k] for s in samples]
        mean_out["word_length"][k] = round(statistics.mean(vals), 4)
        std_out["word_length"][k] = round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0

    return {"target_n": target_n, "reps": reps, "mean": mean_out, "std": std_out}


# ---------------------------------------------------------------------------
# 3. Sukhotin's Vowel-Consonant Algorithm
# ---------------------------------------------------------------------------

def run_sukhotin(words: Sequence[Tuple[str, ...]]) -> Dict[str, object]:
    """Classic Sukhotin (1962) iterative algorithm on symmetric adjacent-sign co-occurrence matrix."""
    adj: Dict[str, Counter] = defaultdict(Counter)
    signs_set = set()
    sign_freq: Counter = Counter()

    for w in words:
        for s in w:
            signs_set.add(s)
            sign_freq[s] += 1
        for a, b in zip(w, w[1:]):
            if a != b:
                adj[a][b] += 1
                adj[b][a] += 1

    # Initial row sums (zero diagonal)
    scores: Dict[str, int] = {s: sum(adj[s].values()) for s in signs_set}
    consonants = set(signs_set)
    selected_vowels: List[Dict[str, object]] = []

    while consonants:
        # Deterministic tie-breaking by (-score, -freq, sign)
        best = max(consonants, key=lambda s: (scores[s], sign_freq[s], s))
        best_score = scores[best]
        if best_score <= 0:
            break
        consonants.remove(best)
        selected_vowels.append({
            "rank": len(selected_vowels) + 1,
            "sign": best,
            "score_at_selection": best_score,
            "freq": sign_freq[best],
        })
        for j in consonants:
            if adj[j][best]:
                scores[j] -= 2 * adj[j][best]

    return {
        "total_signs": len(signs_set),
        "n_predicted_vowels": len(selected_vowels),
        "predicted_vowels": selected_vowels,
    }


def evaluate_sukhotin_vowels(
    sukhotin_res: Dict[str, object], true_vowels: set
) -> Dict[str, object]:
    pred_list = [x["sign"] for x in sukhotin_res["predicted_vowels"]]
    pred_set = set(pred_list)
    tp = sorted(pred_set & true_vowels)
    fp = sorted(pred_set - true_vowels)
    fn = sorted(true_vowels - pred_set)
    prec = len(tp) / len(pred_set) if pred_set else 0.0
    rec = len(tp) / len(true_vowels) if true_vowels else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0

    # Also evaluate top-5 and top-10 precision/recall
    top5 = pred_list[:5]
    top10 = pred_list[:10]
    tp5 = [s for s in top5 if s in true_vowels]
    tp10 = [s for s in top10 if s in true_vowels]

    # Exact rank of each true vowel
    rank_map = {x["sign"]: x["rank"] for x in sukhotin_res["predicted_vowels"]}
    true_vowel_ranks = {v: rank_map.get(v, None) for v in sorted(true_vowels)}

    return {
        "true_vowels": sorted(true_vowels),
        "n_predicted_total": len(pred_list),
        "tp": tp,
        "fn": fn,
        "precision_all_selected": round(prec, 4),
        "recall_all_selected": round(rec, 4),
        "f1_all_selected": round(f1, 4),
        "top5_predicted": top5,
        "top5_hits": tp5,
        "top5_precision": round(len(tp5) / 5.0, 4) if top5 else 0.0,
        "top5_recall": round(len(tp5) / len(true_vowels), 4),
        "top10_predicted": top10,
        "top10_hits": tp10,
        "top10_precision": round(len(tp10) / min(10, len(pred_list)), 4) if top10 else 0.0,
        "top10_recall": round(len(tp10) / len(true_vowels), 4),
        "true_vowel_ranks": true_vowel_ranks,
    }


# ---------------------------------------------------------------------------
# 4. Cross-Script Structural Alignment + 10,000 Permutations
# ---------------------------------------------------------------------------

def build_positional_and_transitions(words: Sequence[Tuple[str, ...]]) -> Tuple[Dict[str, Tuple[float, float, float]], Counter, Dict[str, Counter]]:
    pos_counts: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0])
    freq: Counter = Counter()
    bg: Dict[str, Counter] = defaultdict(Counter)

    for w in words:
        if len(w) < 2:
            continue
        pos_counts[w[0]][0] += 1
        pos_counts[w[-1]][2] += 1
        freq[w[0]] += 1
        freq[w[-1]] += 1
        for s in w[1:-1]:
            pos_counts[s][1] += 1
            freq[s] += 1
        for a, b in zip(w, w[1:]):
            bg[a][b] += 1

    profiles: Dict[str, Tuple[float, float, float]] = {}
    for s, (c0, c1, c2) in pos_counts.items():
        tot = c0 + c1 + c2
        profiles[s] = (c0 / tot, c1 / tot, c2 / tot)

    return profiles, freq, bg


def cosine_sim(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:
    dot = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    na = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    nb = math.sqrt(b[0] * b[0] + b[1] * b[1] + b[2] * b[2])
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    dx2 = 0.0
    dy2 = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        dy = y - my
        num += dx * dy
        dx2 += dx * dx
        dy2 += dy * dy
    denom = math.sqrt(dx2 * dy2)
    return num / denom if denom > 0.0 else 0.0


def run_alignment_test(
    name: str,
    pairs: List[Tuple[str, str]],
    prof1: Dict[str, Tuple[float, float, float]],
    freq1: Counter,
    bg1: Dict[str, Counter],
    prof2: Dict[str, Tuple[float, float, float]],
    freq2: Counter,
    bg2: Dict[str, Counter],
    min_freq: int = 3,
    n_perm: int = N_PERMUTATIONS,
    seed: int = SEED,
) -> Dict[str, object]:
    """Run positional-profile + Mantel transition-matrix correlation with 10,000 permutations."""
    # Filter to pairs present with freq >= min_freq in both scripts
    active = [(s1, s2) for (s1, s2) in pairs if freq1[s1] >= min_freq and freq2[s2] >= min_freq]
    k = len(active)
    if k < 3:
        return {"name": name, "n_pairs_input": len(pairs), "n_pairs_active": k, "error": "too_few_active_pairs"}

    v1 = [prof1[s1] for s1, _ in active]
    v2 = [prof2[s2] for _, s2 in active]

    # Precompute pairwise cosine matrix cos_mat[i][j] = cos(v1[i], v2[j]) for fast permutation
    cos_mat = [[cosine_sim(v1[i], v2[j]) for j in range(k)] for i in range(k)]
    obs_cos = sum(cos_mat[i][i] for i in range(k)) / k

    flat1 = [x for vec in v1 for x in vec]
    flat2 = [x for vec in v2 for x in vec]
    obs_pos_r = pearson_r(flat1, flat2)

    # Build row-normalized cognate-subset transition matrices T1, T2
    s1_list = [s1 for s1, _ in active]
    s2_list = [s2 for _, s2 in active]

    def build_t(s_list: List[str], bg: Dict[str, Counter]) -> List[List[float]]:
        mat = [[0.0] * k for _ in range(k)]
        for i, si in enumerate(s_list):
            row_sum = sum(bg[si][sj] for sj in s_list)
            if row_sum > 0:
                for j, sj in enumerate(s_list):
                    mat[i][j] = bg[si][sj] / row_sum
        return mat

    t1 = build_t(s1_list, bg1)
    t2 = build_t(s2_list, bg2)

    # Off-diagonal flattened vectors
    t1_off = [t1[i][j] for i in range(k) for j in range(k) if i != j]
    t2_off = [t2[i][j] for i in range(k) for j in range(k) if i != j]
    obs_mantel_r = pearson_r(t1_off, t2_off)

    # Precompute mean and std of t1_off and t2_off (invariant under simultaneous row/col permutation!)
    m_off = len(t1_off)
    mean1 = sum(t1_off) / m_off
    mean2 = sum(t2_off) / m_off
    t1_centered = [x - mean1 for x in t1_off]
    sd1 = math.sqrt(sum(x * x for x in t1_centered))
    t2_centered_mat = [[t2[i][j] - mean2 for j in range(k)] for i in range(k)]
    sd2 = math.sqrt(sum((t2[i][j] - mean2) ** 2 for i in range(k) for j in range(k) if i != j))
    denom_mantel = sd1 * sd2

    # Precompute mean and std of flat1 and flat2 (also invariant under vector permutation!)
    n_flat = len(flat1)
    mf1 = sum(flat1) / n_flat
    mf2 = sum(flat2) / n_flat
    f1_c = [(v[0] - mf1, v[1] - mf1, v[2] - mf1) for v in v1]
    f2_c = [(v[0] - mf2, v[1] - mf2, v[2] - mf2) for v in v2]
    dot_c_mat = [
        [f1_c[i][0] * f2_c[j][0] + f1_c[i][1] * f2_c[j][1] + f1_c[i][2] * f2_c[j][2] for j in range(k)]
        for i in range(k)
    ]
    denom_pos = math.sqrt(sum(x * x for v in f1_c for x in v) * sum(x * x for v in f2_c for x in v))

    # Index pairs for off-diagonal Mantel
    off_idx = [(i, j) for i in range(k) for j in range(k) if i != j]

    rng = random.Random(seed)
    perm = list(range(k))
    null_cos: List[float] = []
    null_pos_r: List[float] = []
    null_mantel: List[float] = []

    ge_cos = 0
    ge_pos_r = 0
    ge_mantel = 0

    for _ in range(n_perm):
        rng.shuffle(perm)
        # Positional cosine & Pearson r
        c_sum = 0.0
        p_num = 0.0
        for i in range(k):
            pi = perm[i]
            c_sum += cos_mat[i][pi]
            p_num += dot_c_mat[i][pi]
        c_val = c_sum / k
        r_pos = p_num / denom_pos if denom_pos > 0.0 else 0.0

        null_cos.append(c_val)
        null_pos_r.append(r_pos)
        if c_val >= obs_cos:
            ge_cos += 1
        if r_pos >= obs_pos_r:
            ge_pos_r += 1

        # Mantel transition-matrix correlation
        if denom_mantel > 0.0:
            m_num = 0.0
            for idx_flat, (i, j) in enumerate(off_idx):
                m_num += t1_centered[idx_flat] * t2_centered_mat[perm[i]][perm[j]]
            r_man = m_num / denom_mantel
        else:
            r_man = 0.0
        null_mantel.append(r_man)
        if r_man >= obs_mantel_r:
            ge_mantel += 1

    def summarize(obs: float, nulls: List[float], ge_cnt: int) -> Dict[str, float]:
        nm = statistics.mean(nulls)
        ns = statistics.stdev(nulls) if len(nulls) > 1 else 0.0
        z = (obs - nm) / ns if ns > 0.0 else 0.0
        p = (1 + ge_cnt) / (n_perm + 1)
        return {
            "observed": round(obs, 4),
            "null_mean": round(nm, 4),
            "null_std": round(ns, 4),
            "Z": round(z, 3),
            "p_value": round(p, 5),
        }

    # Per-pair diagnostic breakdown
    pair_details = []
    for i, (s1, s2) in enumerate(active):
        pair_details.append({
            "sign_1": s1,
            "sign_2": s2,
            "freq_1": freq1[s1],
            "freq_2": freq2[s2],
            "prof_1": [round(x, 3) for x in v1[i]],
            "prof_2": [round(x, 3) for x in v2[i]],
            "cosine": round(cos_mat[i][i], 4),
        })
    pair_details.sort(key=lambda x: -x["cosine"])

    return {
        "name": name,
        "n_pairs_input": len(pairs),
        "n_pairs_active": k,
        "min_freq": min_freq,
        "n_permutations": n_perm,
        "positional_cosine": summarize(obs_cos, null_cos, ge_cos),
        "positional_pearson_r": summarize(obs_pos_r, null_pos_r, ge_pos_r),
        "mantel_transition_r": summarize(obs_mantel_r, null_mantel, ge_mantel),
        "nonzero_transitions_1": sum(1 for x in t1_off if x > 0),
        "nonzero_transitions_2": sum(1 for x in t2_off if x > 0),
        "total_off_diag_cells": m_off,
        "pair_details": pair_details,
    }


# ---------------------------------------------------------------------------
# 5. Task 4C.3: Cypro-Minoan Audit
# ---------------------------------------------------------------------------

def audit_cypro_minoan() -> Dict[str, object]:
    with open(AEGEAN_DIR / "cypro_minoan_catalogue.json", encoding="utf-8") as f:
        cat = json.load(f)
    with open(AEGEAN_DIR / "cypro_minoan_grid.json", encoding="utf-8") as f:
        grid = json.load(f)
    with open(AEGEAN_DIR / "cypro_minoan_MANIFEST.json", encoding="utf-8") as f:
        manifest = json.load(f)

    subcorpus_counts = Counter(str(v.get("subcorpus")) for v in cat.values())
    script_counts = Counter(str(v.get("script")) for v in cat.values())
    inclusion_counts = Counter(str(v.get("inclusion_status")) for v in cat.values())
    site_counts = Counter(v.get("site") or "Unknown/None" for v in cat.values())

    obj_type_counts: Counter = Counter()
    material_counts: Counter = Counter()
    dates_all: List[float] = []
    dates_by_sub: Dict[str, List[float]] = defaultdict(list)

    cm2_docs = []
    for siglum, rec in cat.items():
        ht = rec.get("hochymin_type")
        if isinstance(ht, dict):
            obj_label = ht.get("gloss") or ht.get("object") or ht.get("key_code") or "Unknown"
            mat_label = ht.get("material") or "Unknown"
        else:
            obj_label = "Unknown/None"
            mat_label = "Unknown/None"
        obj_type_counts[obj_label] += 1
        material_counts[mat_label] += 1

        sc = str(rec.get("subcorpus"))
        dmid = rec.get("date_midpoint_bce")
        if dmid is not None:
            dates_all.append(float(dmid))
            dates_by_sub[sc].append(float(dmid))

        if rec.get("subcorpus") == "CM 2":
            cm2_docs.append({
                "siglum": siglum,
                "site": rec.get("site"),
                "object_type": obj_label,
                "date_range_bce": rec.get("date_range_bce"),
                "date_midpoint_bce": dmid,
                "text_status": rec.get("text_status"),
            })

    def date_summary(vals: List[float]) -> Dict[str, object]:
        if not vals:
            return {"count": 0}
        return {
            "count": len(vals),
            "earliest_bce": max(vals),
            "latest_bce": min(vals),
            "mean_bce": round(statistics.mean(vals), 1),
            "median_bce": round(statistics.median(vals), 1),
        }

    subcorpus_grids_summary = {}
    for sc, g in grid.get("subcorpus_grids", {}).items():
        attested = g.get("attested_ruled_signs", 0)
        attested_n = attested if isinstance(attested, int) else len(attested)
        filled_raw = g.get("filled_cells", 0)
        filled = filled_raw if isinstance(filled_raw, int) else len(filled_raw)
        empty_raw = g.get("empty_cells", 0)
        empty = empty_raw if isinstance(empty_raw, int) else len(empty_raw)
        tot = filled + empty
        subcorpus_grids_summary[sc] = {
            "attested_ruled_signs": attested_n,
            "filled_cells": filled,
            "empty_cells": empty,
            "grid_coverage_pct": round(100.0 * filled / tot, 2) if tot else 0.0,
        }

    return {
        "catalogue": {
            "total_documents": len(cat),
            "by_subcorpus": dict(subcorpus_counts.most_common()),
            "by_script": dict(script_counts.most_common()),
            "by_inclusion_status": dict(inclusion_counts.most_common()),
            "top_sites": [{"site": s, "count": c} for s, c in site_counts.most_common(12)],
            "top_object_types": [{"object_type": o, "count": c} for o, c in obj_type_counts.most_common(12)],
            "by_material": dict(material_counts.most_common()),
            "date_midpoint_bce_overall": date_summary(dates_all),
            "date_midpoint_bce_by_subcorpus": {sc: date_summary(vs) for sc, vs in sorted(dates_by_sub.items())},
            "cm2_records": cm2_docs,
        },
        "valerio_grid": {
            "ruled_sign_count": grid.get("ruled_sign_count"),
            "unvalued_sign_count": grid.get("unvalued_sign_count"),
            "n_allograph_pairs": len(grid.get("allograph_pairs", [])),
            "allograph_pairs": grid.get("allograph_pairs", []),
            "global_empty_cells_count": len(grid.get("global_empty_cells", [])),
            "global_empty_cells": grid.get("global_empty_cells", []),
            "subcorpus_grids": subcorpus_grids_summary,
        },
        "p3_sequence_blocker": {
            "status": "BLOCKED_NO_OPEN_SEQUENCES",
            "cm2_metadata_records_count": len(cm2_docs),
            "reason": manifest.get("policy", {}).get("text"),
            "implication": (
                "Full Cypro-Minoan sign sequences (including CM 2 tablets ENKO Atab 001-003) "
                "cannot be redistributed openly because Valerio 2016 Appendix A is a doctoral thesis "
                "restricted to private research and teaching use only. Therefore V3R1T4S "
                "cypro-minoan-signary-crossscript.md p3 (sequence-level CM2/LA/LB structural test) "
                "is formally data-blocked in open-corpus replication."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Main Orchestration
# ---------------------------------------------------------------------------

def main() -> None:
    print("Loading Aegean Triad corpora...")
    ch_data = load_ch_corpus()
    la_sigla = load_la_sigla()
    la_corp = load_la_kaphtor_corpus(set(la_sigla["phon_to_codes"].keys()))
    lb_data = load_lb_corpus()

    ch_words = ch_data["words_ge2"]
    la_sigla_code = la_sigla["words_code_ge2"]
    la_sigla_phon = la_sigla["words_phon_ge2"]
    la_corp_words = la_corp["words_ge2"]
    lb_words = lb_data["words_ge2"]

    min_n = min(len(ch_words), len(la_sigla_code), len(lb_words))
    print(f"Loaded word counts (len>=2): CH={len(ch_words)}, LA_SigLA={len(la_sigla_code)}, LA_Kaphtor={len(la_corp_words)}, LB={len(lb_words)} | min_N={min_n}")

    # Task 4C.1: Fingerprints
    fingerprints = {
        "corpus_counts": {
            "CH": {"words_ge2": len(ch_words), "standalone_1": len(ch_data["standalone_1"]), "records_used": ch_data["records_used"]},
            "LA_sigla_strict": {"words_ge2": len(la_sigla_code), "standalone_1": len(la_sigla["standalone_code_1"])},
            "LA_kaphtor_corpus": {"words_ge2": len(la_corp_words), "standalone_1": len(la_corp["standalone_1"])},
            "LB_damos_clean": {"words_ge2": len(lb_words), "standalone_1": len(lb_data["standalone_1"])},
            "size_equalized_N": min_n,
        },
        "full_corpus": {
            "CH": compute_metrics(ch_words),
            "LA_sigla_strict": compute_metrics(la_sigla_code),
            "LA_kaphtor_corpus": compute_metrics(la_corp_words),
            "LB_damos_clean": compute_metrics(lb_words),
        },
        "size_equalized": {
            "CH": compute_size_equalized_metrics(ch_words, min_n, SUBSAMPLE_REPS, SEED),
            "LA_sigla_strict": compute_size_equalized_metrics(la_sigla_code, min_n, SUBSAMPLE_REPS, SEED),
            "LA_kaphtor_corpus": compute_size_equalized_metrics(la_corp_words, min_n, SUBSAMPLE_REPS, SEED),
            "LB_damos_clean": compute_size_equalized_metrics(lb_words, min_n, SUBSAMPLE_REPS, SEED),
        },
    }

    # Task 4C.1b: Sukhotin Vowel-Consonant Algorithm
    print("Running Sukhotin's algorithm across LB, LA, CH...")
    suk_lb = run_sukhotin(lb_words)
    suk_la_sigla = run_sukhotin(la_sigla_phon)
    suk_la_corp = run_sukhotin(la_corp_words)
    suk_ch = run_sukhotin(ch_words)

    # Load ch_la_correspondences.json for CH Sukhotin cross-check & Task 4C.2
    with open(AEGEAN_DIR / "ch_la_correspondences.json", encoding="utf-8") as f:
        corr_json = json.load(f)
    corr_records = corr_json.get("records", [])

    ch_to_corr: Dict[str, List[Dict[str, object]]] = defaultdict(list)
    for r in corr_records:
        ch_num = str(r.get("ch_number", "")).zfill(3)
        ch_to_corr[ch_num].append({
            "linear_a_sign": r.get("linear_a_sign"),
            "linear_b_value": norm_phon(r.get("linear_b_value")),
            "confidence": r.get("confidence"),
            "source": r.get("source"),
        })

    ch_sukhotin_crosscheck = []
    vowels_set = {"a", "e", "i", "o", "u"}
    for item in suk_ch["predicted_vowels"]:
        ch_num = item["sign"]
        matches = ch_to_corr.get(ch_num, [])
        is_vowel_match = any((m["linear_b_value"] in vowels_set) for m in matches)
        ch_sukhotin_crosscheck.append({
            "rank": item["rank"],
            "ch_sign": ch_num,
            "score": item["score_at_selection"],
            "freq": item["freq"],
            "correspondences": matches,
            "maps_to_la_vowel": is_vowel_match,
        })

    # Also find where all CH signs that map to LA vowels (a, e, i, o, u) landed in Sukhotin
    ch_vowel_candidates = {}
    suk_ch_rank_map = {x["sign"]: x["rank"] for x in suk_ch["predicted_vowels"]}
    for r in corr_records:
        val = norm_phon(r.get("linear_b_value"))
        if val in vowels_set:
            ch_num = str(r.get("ch_number", "")).zfill(3)
            ch_vowel_candidates[f"CH_{ch_num}->{r.get('linear_a_sign')}({val})"] = {
                "confidence": r.get("confidence"),
                "source": r.get("source", "")[:50],
                "sukhotin_rank": suk_ch_rank_map.get(ch_num, None),
                "selected_by_sukhotin": ch_num in suk_ch_rank_map,
            }

    sukhotin_results = {
        "LB": {
            "evaluation": evaluate_sukhotin_vowels(suk_lb, vowels_set),
            "top15_predicted": suk_lb["predicted_vowels"][:15],
        },
        "LA_sigla_strict": {
            "evaluation": evaluate_sukhotin_vowels(suk_la_sigla, vowels_set),
            "top15_predicted": suk_la_sigla["predicted_vowels"][:15],
        },
        "LA_kaphtor_corpus": {
            "evaluation": evaluate_sukhotin_vowels(suk_la_corp, vowels_set),
            "top15_predicted": suk_la_corp["predicted_vowels"][:15],
        },
        "CH": {
            "total_signs": suk_ch["total_signs"],
            "n_predicted_vowels": suk_ch["n_predicted_vowels"],
            "predicted_vowels_crosschecked": ch_sukhotin_crosscheck,
            "known_ch_vowel_cognates_in_sukhotin": ch_vowel_candidates,
        },
    }

    # Task 4C.2: Cross-Script Structural Alignment (10,000 Permutations)
    print("Running 10,000-permutation structural alignment tests...")
    prof_ch, freq_ch, bg_ch = build_positional_and_transitions(ch_words)
    prof_la_code, freq_la_code, bg_la_code = build_positional_and_transitions(la_sigla_code)
    prof_la_phon, freq_la_phon, bg_la_phon = build_positional_and_transitions(la_sigla_phon)
    prof_la_corp, freq_la_corp, bg_la_corp = build_positional_and_transitions(la_corp_words)
    prof_lb, freq_lb, bg_lb = build_positional_and_transitions(lb_words)

    # Positive Control: LA <-> LB agreed homomorphs
    shared_la_lb = sorted(set(la_sigla["phon_to_codes"].keys()) & set(freq_lb.keys()))
    la_lb_pairs = [(s, s) for s in shared_la_lb]
    ctrl_sigla_lb = run_alignment_test(
        "Positive_Control_LA_SigLA_vs_LB",
        la_lb_pairs, prof_la_phon, freq_la_phon, bg_la_phon, prof_lb, freq_lb, bg_lb,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED,
    )
    ctrl_corp_lb = run_alignment_test(
        "Positive_Control_LA_Kaphtor_vs_LB",
        la_lb_pairs, prof_la_corp, freq_la_corp, bg_la_corp, prof_lb, freq_lb, bg_lb,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 1,
    )

    # Test 1: CH <-> LA Core (Ferrara, Montecchi & Valerio 2022 + HIGH)
    fmv_high_pairs_code: List[Tuple[str, str]] = []
    fmv_high_pairs_phon: List[Tuple[str, str]] = []
    for r in corr_records:
        src = r.get("source", "")
        if "Ferrara-Montecchi-Valerio 2022" in src and r.get("confidence") == "HIGH":
            ch_num = str(r["ch_number"]).zfill(3)
            la_code = r["linear_a_sign"]
            la_val = norm_phon(r.get("linear_b_value"))
            fmv_high_pairs_code.append((ch_num, la_code))
            if la_val and la_val != "?":
                fmv_high_pairs_phon.append((ch_num, la_val))

    test1_ch_la_sigla = run_alignment_test(
        "Test1_CH_vs_LA_SigLA_FMV2022_HIGH",
        fmv_high_pairs_code, prof_ch, freq_ch, bg_ch, prof_la_code, freq_la_code, bg_la_code,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 2,
    )
    test1_ch_la_corp = run_alignment_test(
        "Test1_CH_vs_LA_Kaphtor_FMV2022_HIGH",
        fmv_high_pairs_phon, prof_ch, freq_ch, bg_ch, prof_la_corp, freq_la_corp, bg_la_corp,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 3,
    )

    # Test 2: CH <-> LA Full (all 40 records, deduplicated 1-to-1 by confidence & FMV priority for Mantel)
    conf_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "CANDIDATE": 3, "NEAR_MISS_PENDING_PALAEOGRAPHY": 4}
    sorted_corr = sorted(
        corr_records,
        key=lambda r: (
            conf_rank.get(r.get("confidence", ""), 9),
            0 if "Ferrara-Montecchi-Valerio 2022" in r.get("source", "") else 1,
            str(r.get("ch_number", "")).zfill(3),
        ),
    )
    seen_ch, seen_la_code = set(), set()
    full_pairs_code_1to1: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_code = r["linear_a_sign"]
        if ch_num not in seen_ch and la_code not in seen_la_code:
            seen_ch.add(ch_num)
            seen_la_code.add(la_code)
            full_pairs_code_1to1.append((ch_num, la_code))

    seen_ch_p, seen_la_p = set(), set()
    full_pairs_phon_1to1: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_val = norm_phon(r.get("linear_b_value"))
        if la_val and la_val != "?" and ch_num not in seen_ch_p and la_val not in seen_la_p:
            seen_ch_p.add(ch_num)
            seen_la_p.add(la_val)
            full_pairs_phon_1to1.append((ch_num, la_val))

    test2_ch_la_sigla = run_alignment_test(
        "Test2_CH_vs_LA_SigLA_Full_1to1",
        full_pairs_code_1to1, prof_ch, freq_ch, bg_ch, prof_la_code, freq_la_code, bg_la_code,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 4,
    )
    test2_ch_la_corp = run_alignment_test(
        "Test2_CH_vs_LA_Kaphtor_Full_1to1",
        full_pairs_phon_1to1, prof_ch, freq_ch, bg_ch, prof_la_corp, freq_la_corp, bg_la_corp,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 5,
    )

    # Also test CH <-> LB directly on FMV2022 HIGH and Full 1-to-1 as a Triad bonus!
    test_ch_lb_core = run_alignment_test(
        "Bonus_CH_vs_LB_FMV2022_HIGH",
        fmv_high_pairs_phon, prof_ch, freq_ch, bg_ch, prof_lb, freq_lb, bg_lb,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 6,
    )
    test_ch_lb_full = run_alignment_test(
        "Bonus_CH_vs_LB_Full_1to1",
        full_pairs_phon_1to1, prof_ch, freq_ch, bg_ch, prof_lb, freq_lb, bg_lb,
        min_freq=3, n_perm=N_PERMUTATIONS, seed=SEED + 7,
    )

    alignment_results = {
        "positive_control_LA_SigLA_vs_LB": ctrl_sigla_lb,
        "positive_control_LA_Kaphtor_vs_LB": ctrl_corp_lb,
        "test1_CH_vs_LA_SigLA_FMV2022_HIGH": test1_ch_la_sigla,
        "test1_CH_vs_LA_Kaphtor_FMV2022_HIGH": test1_ch_la_corp,
        "test2_CH_vs_LA_SigLA_Full_1to1": test2_ch_la_sigla,
        "test2_CH_vs_LA_Kaphtor_Full_1to1": test2_ch_la_corp,
        "bonus_CH_vs_LB_FMV2022_HIGH": test_ch_lb_core,
        "bonus_CH_vs_LB_Full_1to1": test_ch_lb_full,
    }

    # Task 4C.3: Cypro-Minoan Audit
    print("Auditing Cypro-Minoan catalogue & Valerio grid...")
    cm_audit = audit_cypro_minoan()

    output = {
        "meta": {
            "seed": SEED,
            "subsample_reps": SUBSAMPLE_REPS,
            "n_permutations": N_PERMUTATIONS,
            "stdlib_only": True,
        },
        "task_4c1_fingerprints": fingerprints,
        "task_4c1_sukhotin": sukhotin_results,
        "task_4c2_alignment": alignment_results,
        "task_4c3_cypro_minoan": cm_audit,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Saved complete results to {OUT_JSON}")

    # Print concise executive summary to stdout
    print("\n=== SUMMARY ===")
    for k, m in fingerprints["full_corpus"].items():
        print(f"  {k:18s}: N={m['n_words']:4d}, len={m['word_length']['mean']:.2f}, H_init={m['H_init']:.3f}, H_med={m['H_med']:.3f}, H_fin={m['H_final']:.3f}, MI={m['MI_sign_pos']:.3f}, H_bg={m['H_bigram_cond']:.3f}, TTR={m['TTR']:.3f}")
    print("\n--- Size-equalized (N =", min_n, ") ---")
    for k, d in fingerprints["size_equalized"].items():
        m = d["mean"]
        print(f"  {k:18s}: len={m['word_length']['mean']:.2f}, H_init={m['H_init']:.3f}, H_med={m['H_med']:.3f}, H_fin={m['H_final']:.3f}, MI={m['MI_sign_pos']:.3f}, H_bg={m['H_bigram_cond']:.3f}, TTR={m['TTR']:.3f}")
    print("\n--- Sukhotin ---")
    for k in ("LB", "LA_sigla_strict", "LA_kaphtor_corpus"):
        ev = sukhotin_results[k]["evaluation"]
        print(f"  {k:18s}: n_pred={ev['n_predicted_total']}, TP={ev['tp']}, P={ev['precision_all_selected']:.3f}, R={ev['recall_all_selected']:.3f}, top5={ev['top5_predicted']}, vowel_ranks={ev['true_vowel_ranks']}")
    print("  CH top 12 Sukhotin:", [(x["ch_sign"], x["maps_to_la_vowel"], [m["linear_b_value"] for m in x["correspondences"]]) for x in ch_sukhotin_crosscheck[:12]])
    print("  CH known vowel cognates:", ch_vowel_candidates)
    print("\n--- Alignment (10,000 perms) ---")
    for k, r in alignment_results.items():
        if "error" in r:
            print(f"  {k}: ERROR {r['error']}")
            continue
        pc = r["positional_cosine"]
        pr = r["positional_pearson_r"]
        mr = r["mantel_transition_r"]
        print(
            f"  {k:38s} (k={r['n_pairs_active']:2d}): "
            f"cos={pc['observed']:.3f} (Z={pc['Z']:+.2f}, p={pc['p_value']:.4f}) | "
            f"pos_r={pr['observed']:.3f} (Z={pr['Z']:+.2f}, p={pr['p_value']:.4f}) | "
            f"Mantel_r={mr['observed']:.3f} (Z={mr['Z']:+.2f}, p={mr['p_value']:.4f})"
        )


if __name__ == "__main__":
    main()
