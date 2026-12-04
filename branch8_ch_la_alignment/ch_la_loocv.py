#!/usr/bin/env python3
"""
Branch 8: Constrained CH <-> LA Cross-Script Sign-Value Alignment via LOOCV.

Pure Python 3.13 stdlib ONLY (zero third-party dependencies).
Deterministic seed = 20261203, 10,000 permutations for primary LOOCV tests.

Strict Guardrails:
  1. Zero semantic leakage: reads ONLY pinned epigraphic corpora, paleographic
     correspondence tables, and read-only corpus loaders in branch4_structural.
  2. Strict LOOCV anti-leakage: when scoring held-out pair (s1_i, s2_i),
     strictly exclude (s1_i, s2_i) from the anchor-neighborhood basis (use ONLY
     the remaining k - 1 anchors).
  3. Frozen feature weights: feature weights for F_joint are calibrated and
     FROZEN strictly on LA <-> LB positive-control LOOCV (Task 8.1) BEFORE
     evaluating CH <-> LA (Tasks 8.2-8.4).

Outputs:
  - reports/branch8_ch_la_alignment.json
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
from typing import Dict, List, Optional, Sequence, Set, Tuple

SEED = 20261203
N_PERM_LOOCV = 10000
N_PERM_SUPPORT = 5000
N_SUBSAMPLE_CHRONO = 200

ROOT = Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
DATA_DIR = ROOT / "data" / "pinned"
AEGEAN_DIR = DATA_DIR / "aegean_scripts"
OUT_JSON = ROOT / "reports" / "branch8_ch_la_alignment.json"

sys.path.insert(0, str(ROOT / "branch4_structural"))
import cross_script_alignment as csa  # noqa: E402


# ---------------------------------------------------------------------------
# 1. Support, Period, and Metadata-Preserving Corpus Loaders
# ---------------------------------------------------------------------------

def classify_ch_support(category: Optional[str], object_type: Optional[str]) -> str:
    """Classify CH document into 3 administrative macro-classes:
    'seal_nodule', 'bar_tablet', 'other_vessel' (or 'unknown').
    """
    cat = (category or "").strip().lower()
    obj = (object_type or "").strip().lower()

    # Accounting bars, medallions, lames, tablets, cones
    if any(k in obj for k in (
        "barre", "médaillon", "medaillon", "lame", "tablette", "cone",
        "(he)", "(hf)", "(hg)", "(hh)", "(hi)", "(hd)",
    )):
        return "bar_tablet"

    # Seals, prisms, nodules, sealings, boulettes, rondelles
    if cat in ("sceaux", "empreintes") or any(k in obj for k in (
        "prisme", "cachet", "nodule", "scellé", "scelle", "boulette",
        "rondelle", "cylindre", "discoïde", "discoide", "gable", "(s)", "(i)", "(ha)",
    )):
        return "seal_nodule"

    if cat == "autres" or any(k in obj for k in ("vase", "couvercle", "anse", "pendule")):
        return "other_vessel"

    if cat == "archives":
        return "bar_tablet"

    return "unknown"


def classify_la_support(support: Optional[str]) -> str:
    """Classify LA document into 3 aligned administrative macro-classes:
    'seal_nodule', 'bar_tablet', 'other_vessel' (or 'unknown').
    """
    s = (support or "").strip().lower()
    if not s:
        return "unknown"
    if any(k in s for k in ("nodule", "roundel", "sealing")):
        return "seal_nodule"
    if any(k in s for k in ("tablet", "lames", "bar")):
        return "bar_tablet"
    return "other_vessel"


def classify_la_period(period: Optional[str]) -> str:
    """Classify LA period/context into 'protopalatial' (MM II-III), 'neopalatial' (LM I), or 'other'."""
    p = (period or "").strip().upper()
    if not p or p in ("UNKNOWN", "N/A"):
        return "other"
    # Extract leading period token before any apparatus note
    p_head = p.split(".")[0].strip()
    if "LM" in p_head and "MM" in p_head:
        return "transitional"
    if p_head.startswith("MM II") or p_head.startswith("MMIII") or p_head.startswith("MM III") or p_head.startswith("MMII"):
        return "protopalatial"
    if p_head.startswith("LM I") or p_head.startswith("LMI"):
        return "neopalatial"
    return "other"


def classify_la_region(site: Optional[str]) -> str:
    s = (site or "").strip().lower()
    if s in ("malia", "mallia", "phaistos"):
        return "mallia_phaistos"
    if s in ("haghia triada", "zakros", "khania"):
        return "ht_za_kh"
    return "other"


def load_ch_with_meta() -> Dict[str, object]:
    """Load CH corpus preserving document support/site metadata; verified identical to csa.load_ch_corpus."""
    path = AEGEAN_DIR / "cretan_hieroglyphic_inscriptions.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    words_ge2: List[Tuple[str, ...]] = []
    words_ge2_meta: List[Dict[str, str]] = []
    standalone_1: List[Tuple[str, ...]] = []
    standalone_1_meta: List[Dict[str, str]] = []

    for rec in data.get("records", []):
        rid = str(rec.get("id", ""))
        if rid in ("ARKALOCHORI_AXE", "ARCHANES_FORMULA"):
            continue
        sup = classify_ch_support(rec.get("category"), rec.get("object_type"))
        meta = {
            "id": rid,
            "support_class": sup,
            "category": str(rec.get("category") or ""),
            "object_type": str(rec.get("object_type") or ""),
            "site": str(rec.get("site") or ""),
        }
        seqs = rec.get("sign_sequences") or []
        for s in seqs:
            seq_str = s.get("sequence", "") if isinstance(s, dict) else str(s)
            if not seq_str or "vacat" in seq_str.lower() or "AA" in seq_str:
                continue
            chunks = re.split(r"[\s|/]+", seq_str)
            for c in chunks:
                if not c:
                    continue
                c_clean = re.sub(r"[\[\]\(\)<>?!'\".,;:•·+]", "", c)
                if not c_clean or c_clean in ("X", "x", "vacat", "vestigia", "-"):
                    continue
                if "-" in c_clean:
                    parts = [p for p in c_clean.split("-") if p]
                    valid = [p for p in parts if re.fullmatch(r"0\d\d", p) and 1 <= int(p) <= 99]
                    if len(valid) == len(parts) and len(valid) >= 2:
                        words_ge2.append(tuple(valid))
                        words_ge2_meta.append(meta)
                else:
                    if re.fullmatch(r"0\d\d", c_clean) and 1 <= int(c_clean) <= 99:
                        standalone_1.append((c_clean,))
                        standalone_1_meta.append(meta)

    return {
        "words_ge2": words_ge2,
        "words_ge2_meta": words_ge2_meta,
        "standalone_1": standalone_1,
        "standalone_1_meta": standalone_1_meta,
    }


def load_la_sigla_with_meta() -> Dict[str, object]:
    """Load LA SigLA strict edge-intact words preserving support, period, and site metadata."""
    path = DATA_DIR / "kaphtor_sigla_db.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    code_to_phon: Dict[str, str] = {}
    phon_to_codes: Dict[str, Set[str]] = defaultdict(set)

    for doc in data.get("documents", {}).values():
        for p in doc.get("positions", []):
            if p.get("role") == "syllabogram" and p.get("read") and not p.get("erased") and not p.get("hidden"):
                for s in p.get("signs", []):
                    code = s.get("sign_id") or s.get("code")
                    phon = csa.norm_phon(s.get("phon"))
                    if code and phon:
                        code_to_phon[code] = phon
                        phon_to_codes[phon].add(code)

    words_code_ge2: List[Tuple[str, ...]] = []
    words_phon_ge2: List[Tuple[str, ...]] = []
    words_ge2_meta: List[Dict[str, str]] = []
    standalone_code_1: List[Tuple[str, ...]] = []
    standalone_phon_1: List[Tuple[str, ...]] = []
    standalone_1_meta: List[Dict[str, str]] = []

    for doc_id, doc in data.get("documents", {}).items():
        meta = {
            "id": doc_id,
            "support_class": classify_la_support(doc.get("support")),
            "support_raw": str(doc.get("support") or ""),
            "period_class": classify_la_period(doc.get("period")),
            "period_raw": str(doc.get("period") or ""),
            "site": str(doc.get("site") or ""),
            "region_class": classify_la_region(doc.get("site")),
        }
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        for w in doc.get("words", []):
            if tuple(w.get("sigla_word_flag", [])) != (0, 0):
                continue
            codes: List[str] = []
            phons: List[str] = []
            ok = True
            for pid in w.get("positions", []):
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
                if not code:
                    ok = False
                    break
                phon = csa.norm_phon(s.get("phon"))
                codes.append(code)
                phons.append(phon if phon else code)
            if ok:
                if len(codes) >= 2:
                    words_code_ge2.append(tuple(codes))
                    words_phon_ge2.append(tuple(phons))
                    words_ge2_meta.append(meta)
                elif len(codes) == 1:
                    standalone_code_1.append(tuple(codes))
                    standalone_phon_1.append(tuple(phons))
                    standalone_1_meta.append(meta)

    return {
        "words_code_ge2": words_code_ge2,
        "words_phon_ge2": words_phon_ge2,
        "words_ge2_meta": words_ge2_meta,
        "standalone_code_1": standalone_code_1,
        "standalone_phon_1": standalone_phon_1,
        "standalone_1_meta": standalone_1_meta,
        "code_to_phon": code_to_phon,
        "phon_to_codes": {k: sorted(v) for k, v in phon_to_codes.items()},
    }


def load_la_kaphtor_with_meta(valid_syllabogram_phons: Set[str]) -> Dict[str, object]:
    """Load LA Kaphtor corpus preserving support, period/context, and site metadata."""
    path = DATA_DIR / "kaphtor_corpus.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    words_ge2: List[Tuple[str, ...]] = []
    words_ge2_meta: List[Dict[str, str]] = []
    standalone_1: List[Tuple[str, ...]] = []
    standalone_1_meta: List[Dict[str, str]] = []

    for doc_id, doc in data.items():
        meta = {
            "id": doc_id,
            "support_class": classify_la_support(doc.get("support")),
            "support_raw": str(doc.get("support") or ""),
            "period_class": classify_la_period(doc.get("context")),
            "period_raw": str(doc.get("context") or ""),
            "site": str(doc.get("site") or ""),
            "region_class": classify_la_region(doc.get("site")),
        }
        for tw in doc.get("transliteratedWords") or []:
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
            norm_parts: List[str] = []
            ok = True
            for p in parts_raw:
                if p.upper() in csa.KNOWN_LOGOGRAMS:
                    ok = False
                    break
                if re.fullmatch(r"\*[0-9]+[A-Za-z]?", p):
                    norm_parts.append(p.upper())
                else:
                    pn = csa.norm_phon(p)
                    if pn and (pn in valid_syllabogram_phons or re.fullmatch(r"[a-z]{1,3}[234]?", pn)):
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
                words_ge2_meta.append(meta)
            elif len(norm_parts) == 1:
                standalone_1.append(tuple(norm_parts))
                standalone_1_meta.append(meta)

    return {
        "words_ge2": words_ge2,
        "words_ge2_meta": words_ge2_meta,
        "standalone_1": standalone_1,
        "standalone_1_meta": standalone_1_meta,
    }


# ---------------------------------------------------------------------------
# 2. Structural Feature Extractors (Zero Semantic Leakage)
# ---------------------------------------------------------------------------

def vec_cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = 0.0
    na = 0.0
    nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / math.sqrt(na * nb)


def shannon_entropy_counter(counts: Counter) -> float:
    tot = sum(counts.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / tot
            h -= p * math.log2(p)
    return h


class CorpusFeatures:
    """Precomputed structural statistics for a single script corpus."""

    def __init__(
        self,
        name: str,
        words_ge2: Sequence[Tuple[str, ...]],
        standalone_1: Sequence[Tuple[str, ...]],
        words_ge2_meta: Optional[Sequence[Dict[str, str]]] = None,
        standalone_1_meta: Optional[Sequence[Dict[str, str]]] = None,
        min_freq_active: int = 3,
    ) -> None:
        self.name = name
        self.words_ge2 = list(words_ge2)
        self.standalone_1 = list(standalone_1)

        self.freq_ge2: Counter = Counter()
        self.freq_1: Counter = Counter()
        pos_counts: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0])
        len_counts: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0, 0])  # len 2, 3, 4, >=5
        self.bg: Dict[str, Counter] = defaultdict(Counter)
        self.left_nb: Dict[str, Counter] = defaultdict(Counter)
        self.right_nb: Dict[str, Counter] = defaultdict(Counter)
        self.out_deg: Counter = Counter()
        self.in_deg: Counter = Counter()
        self.total_bg = 0

        sup_counts: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0])  # seal_nodule, bar_tablet, other_vessel
        sup_idx_map = {"seal_nodule": 0, "bar_tablet": 1, "other_vessel": 2}

        for idx, w in enumerate(self.words_ge2):
            L = len(w)
            if L < 2:
                continue
            lbucket = 0 if L == 2 else (1 if L == 3 else (2 if L == 4 else 3))
            sup_c = sup_idx_map.get(words_ge2_meta[idx]["support_class"]) if words_ge2_meta else None

            pos_counts[w[0]][0] += 1
            pos_counts[w[-1]][2] += 1
            for s in w[1:-1]:
                pos_counts[s][1] += 1

            for s in w:
                self.freq_ge2[s] += 1
                len_counts[s][lbucket] += 1
                if sup_c is not None:
                    sup_counts[s][sup_c] += 1

            # Boundary-aware neighbors for branching entropy
            self.left_nb[w[0]]["<BOS>"] += 1
            self.right_nb[w[-1]]["<EOS>"] += 1
            for a, b in zip(w, w[1:]):
                self.bg[a][b] += 1
                self.out_deg[a] += 1
                self.in_deg[b] += 1
                self.total_bg += 1
                self.right_nb[a][b] += 1
                self.left_nb[b][a] += 1

        for idx, (s,) in enumerate(self.standalone_1):
            self.freq_1[s] += 1
            if standalone_1_meta:
                sup_c = sup_idx_map.get(standalone_1_meta[idx]["support_class"])
                if sup_c is not None:
                    sup_counts[s][sup_c] += 1

        # Feature 1: F_pos = (P_init, P_med, P_final)
        self.f_pos: Dict[str, Tuple[float, float, float]] = {}
        for s, (c0, c1, c2) in pos_counts.items():
            tot = c0 + c1 + c2
            self.f_pos[s] = (c0 / tot, c1 / tot, c2 / tot)

        # Feature 2: F_len = (P(len=2|ge2), P(len=3|ge2), P(len=4|ge2), P(len>=5|ge2), P_standalone)
        self.f_len: Dict[str, Tuple[float, float, float, float, float]] = {}
        for s, lc in len_counts.items():
            tot_ge2 = sum(lc)
            c1 = self.freq_1[s]
            p_stand = c1 / (c1 + tot_ge2) if (c1 + tot_ge2) > 0 else 0.0
            self.f_len[s] = (lc[0] / tot_ge2, lc[1] / tot_ge2, lc[2] / tot_ge2, lc[3] / tot_ge2, p_stand)

        # Feature 4: F_entropy raw = (H_left, H_right, rel_freq_rank)
        # Standardized across all active signs (freq_ge2 >= min_freq_active)
        self.active_signs = sorted(s for s, f in self.freq_ge2.items() if f >= min_freq_active)
        self.h_left: Dict[str, float] = {}
        self.h_right: Dict[str, float] = {}
        for s in self.freq_ge2:
            self.h_left[s] = shannon_entropy_counter(self.left_nb[s])
            self.h_right[s] = shannon_entropy_counter(self.right_nb[s])

        # Relative frequency percentile rank among active signs
        sorted_by_freq = sorted(self.active_signs, key=lambda s: (self.freq_ge2[s], s))
        n_act = len(sorted_by_freq)
        self.rel_freq_rank: Dict[str, float] = {}
        for i, s in enumerate(sorted_by_freq):
            self.rel_freq_rank[s] = i / max(1, n_act - 1)
        # Assign rank for non-active signs too (0.0)
        for s in self.freq_ge2:
            if s not in self.rel_freq_rank:
                self.rel_freq_rank[s] = 0.0

        def z_params(vals: List[float]) -> Tuple[float, float]:
            if len(vals) < 2:
                return (0.0, 1.0)
            m = statistics.mean(vals)
            sd = statistics.stdev(vals)
            return (m, sd if sd > 1e-12 else 1.0)

        hl_m, hl_sd = z_params([self.h_left[s] for s in self.active_signs])
        hr_m, hr_sd = z_params([self.h_right[s] for s in self.active_signs])
        rf_m, rf_sd = z_params([self.rel_freq_rank[s] for s in self.active_signs])

        self.f_ent_z: Dict[str, Tuple[float, float, float]] = {}
        for s in self.freq_ge2:
            self.f_ent_z[s] = (
                (self.h_left[s] - hl_m) / hl_sd,
                (self.h_right[s] - hr_m) / hr_sd,
                (self.rel_freq_rank[s] - rf_m) / rf_sd,
            )

        # Feature 5 (CH <-> LA specific): F_sup = (P_seal_nodule, P_bar_tablet, P_other_vessel)
        self.f_sup: Dict[str, Tuple[float, float, float]] = {}
        self.sup_counts = sup_counts
        for s, sc in sup_counts.items():
            tot = sum(sc)
            if tot > 0:
                self.f_sup[s] = (sc[0] / tot, sc[1] / tot, sc[2] / tot)
            else:
                self.f_sup[s] = (0.0, 0.0, 0.0)

    def ppmi(self, a: str, b: str) -> float:
        c = self.bg[a][b]
        if c <= 0 or self.total_bg <= 0:
            return 0.0
        oa = self.out_deg[a]
        ib = self.in_deg[b]
        if oa <= 0 or ib <= 0:
            return 0.0
        val = (c * self.total_bg) / (oa * ib)
        return math.log2(val) if val > 1.0 else 0.0

    def anchor_nb_vec(self, sign: str, anchors: Sequence[str], mode: str = "ppmi") -> List[float]:
        """Compute 2*len(anchors) vector: [left_anchors..., right_anchors...]."""
        vec: List[float] = []
        if mode == "ppmi":
            for anc in anchors:
                vec.append(self.ppmi(anc, sign))
            for anc in anchors:
                vec.append(self.ppmi(sign, anc))
        else:
            # Conditional probability P(left=anc | sign) and P(right=anc | sign)
            in_tot = self.in_deg[sign]
            out_tot = self.out_deg[sign]
            for anc in anchors:
                vec.append(self.bg[anc][sign] / in_tot if in_tot > 0 else 0.0)
            for anc in anchors:
                vec.append(self.bg[sign][anc] / out_tot if out_tot > 0 else 0.0)
        return vec


def sim_pos(c1: CorpusFeatures, s1: str, c2: CorpusFeatures, s2: str) -> float:
    return vec_cosine(c1.f_pos[s1], c2.f_pos[s2])


def sim_len(c1: CorpusFeatures, s1: str, c2: CorpusFeatures, s2: str) -> float:
    return vec_cosine(c1.f_len[s1], c2.f_len[s2])


def sim_ent(c1: CorpusFeatures, s1: str, c2: CorpusFeatures, s2: str) -> float:
    z1 = c1.f_ent_z[s1]
    z2 = c2.f_ent_z[s2]
    d = math.sqrt((z1[0] - z2[0]) ** 2 + (z1[1] - z2[1]) ** 2 + (z1[2] - z2[2]) ** 2)
    return 1.0 / (1.0 + d)


def sim_sup(c1: CorpusFeatures, s1: str, c2: CorpusFeatures, s2: str) -> float:
    v1 = c1.f_sup.get(s1, (0.0, 0.0, 0.0))
    v2 = c2.f_sup.get(s2, (0.0, 0.0, 0.0))
    return vec_cosine(v1, v2)


# ---------------------------------------------------------------------------
# 3. Leakage-Free LOOCV Retrieval Engine & Exact 10,000-Permutation Tests
# ---------------------------------------------------------------------------

def midranks_desc(scores: Sequence[float]) -> List[float]:
    """Return 1-indexed midranks (descending: highest score = rank 1.0)."""
    n = len(scores)
    order = sorted(range(n), key=lambda j: -scores[j])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(scores[order[j + 1]] - scores[order[i]]) <= 1e-12:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for idx in range(i, j + 1):
            ranks[order[idx]] = avg_rank
        i = j + 1
    return ranks


def compute_loocv_matrices(
    pairs: Sequence[Tuple[str, str]],
    c1: CorpusFeatures,
    c2: CorpusFeatures,
    include_sup: bool = False,
    nb_mode: str = "ppmi",
) -> Dict[str, List[List[float]]]:
    """Build k x k similarity matrices for each feature family.
    For F_anchor_nb, row i STRICTLY excludes anchor pair i (uses only remaining k-1 anchors).
    """
    k = len(pairs)
    s1_list = [p[0] for p in pairs]
    s2_list = [p[1] for p in pairs]

    mats: Dict[str, List[List[float]]] = {
        "F_pos": [[sim_pos(c1, s1_list[i], c2, s2_list[j]) for j in range(k)] for i in range(k)],
        "F_len": [[sim_len(c1, s1_list[i], c2, s2_list[j]) for j in range(k)] for i in range(k)],
        "F_entropy": [[sim_ent(c1, s1_list[i], c2, s2_list[j]) for j in range(k)] for i in range(k)],
    }
    if include_sup:
        mats["F_sup"] = [[sim_sup(c1, s1_list[i], c2, s2_list[j]) for j in range(k)] for i in range(k)]

    # F_anchor_nb: strict LOOCV exclusion of anchor i for row i!
    nb_mat = [[0.0] * k for _ in range(k)]
    for i in range(k):
        anc1 = [s1_list[m] for m in range(k) if m != i]
        anc2 = [s2_list[m] for m in range(k) if m != i]
        v1 = c1.anchor_nb_vec(s1_list[i], anc1, mode=nb_mode)
        for j in range(k):
            v2 = c2.anchor_nb_vec(s2_list[j], anc2, mode=nb_mode)
            nb_mat[i][j] = vec_cosine(v1, v2)
    mats["F_anchor_nb"] = nb_mat
    return mats


def combine_matrices(mats: Dict[str, List[List[float]]], weights: Dict[str, float]) -> List[List[float]]:
    k = len(next(iter(mats.values())))
    out = [[0.0] * k for _ in range(k)]
    w_sum = sum(weights.values())
    if w_sum <= 0:
        return out
    for fname, w in weights.items():
        if w == 0.0:
            continue
        wn = w / w_sum
        m = mats[fname]
        for i in range(k):
            row_o = out[i]
            row_m = m[i]
            for j in range(k):
                row_o[j] += wn * row_m[j]
    return out


def evaluate_matrix_loocv(
    sim_mat: List[List[float]],
    pairs: Sequence[Tuple[str, str]],
    n_perm: int = N_PERM_LOOCV,
    seed: int = SEED,
) -> Dict[str, object]:
    """Evaluate LOOCV retrieval metrics + 10,000-draw sign-label permutation test."""
    k = len(pairs)
    rank_mat = [midranks_desc(sim_mat[i]) for i in range(k)]

    true_ranks = [rank_mat[i][i] for i in range(k)]
    obs_top1 = sum(1 for r in true_ranks if r <= 1.0) / k
    obs_top3 = sum(1 for r in true_ranks if r <= 3.0) / k
    obs_top5 = sum(1 for r in true_ranks if r <= 5.0) / k
    obs_mrr = sum(1.0 / r for r in true_ranks) / k
    obs_mean_rank = sum(true_ranks) / k

    # Precompute reciprocal rank matrix for ultra-fast exact permutation
    rr_mat = [[1.0 / rank_mat[i][j] for j in range(k)] for i in range(k)]

    rng = random.Random(seed)
    perm = list(range(k))
    null_mrr: List[float] = []
    null_mr: List[float] = []
    ge_mrr = 0
    le_mr = 0

    for _ in range(n_perm):
        rng.shuffle(perm)
        s_rr = 0.0
        s_rk = 0.0
        for i in range(k):
            pi = perm[i]
            s_rr += rr_mat[i][pi]
            s_rk += rank_mat[i][pi]
        mrr_p = s_rr / k
        mr_p = s_rk / k
        null_mrr.append(mrr_p)
        null_mr.append(mr_p)
        if mrr_p >= obs_mrr - 1e-12:
            ge_mrr += 1
        if mr_p <= obs_mean_rank + 1e-12:
            le_mr += 1

    mrr_mean = statistics.mean(null_mrr)
    mrr_std = statistics.stdev(null_mrr) if len(null_mrr) > 1 else 0.0
    mrr_z = (obs_mrr - mrr_mean) / mrr_std if mrr_std > 0 else 0.0
    mrr_p = (1 + ge_mrr) / (n_perm + 1)

    mr_mean = statistics.mean(null_mr)
    mr_std = statistics.stdev(null_mr) if len(null_mr) > 1 else 0.0
    mr_z = (mr_mean - obs_mean_rank) / mr_std if mr_std > 0 else 0.0  # positive Z = better (lower) rank
    mr_p = (1 + le_mr) / (n_perm + 1)

    # Per-sign breakdown
    per_sign = []
    for i, (s1, s2) in enumerate(pairs):
        row = sim_mat[i]
        best_j = max(range(k), key=lambda j: row[j])
        per_sign.append({
            "sign_1": s1,
            "sign_2": s2,
            "true_rank": round(true_ranks[i], 2),
            "true_sim": round(row[i], 4),
            "top1_pred": pairs[best_j][1],
            "top1_sim": round(row[best_j], 4),
        })
    per_sign.sort(key=lambda x: (x["true_rank"], -x["true_sim"]))

    return {
        "k": k,
        "top1_acc": round(obs_top1, 4),
        "top3_acc": round(obs_top3, 4),
        "top5_acc": round(obs_top5, 4),
        "top1_hits": sum(1 for r in true_ranks if r <= 1.0),
        "top3_hits": sum(1 for r in true_ranks if r <= 3.0),
        "top5_hits": sum(1 for r in true_ranks if r <= 5.0),
        "MRR": round(obs_mrr, 4),
        "MRR_null_mean": round(mrr_mean, 4),
        "MRR_null_std": round(mrr_std, 4),
        "MRR_Z": round(mrr_z, 3),
        "MRR_p": round(mrr_p, 5),
        "mean_rank": round(obs_mean_rank, 3),
        "mean_rank_null_mean": round(mr_mean, 3),
        "mean_rank_null_std": round(mr_std, 3),
        "mean_rank_Z": round(mr_z, 3),
        "mean_rank_p": round(mr_p, 5),
        "n_permutations": n_perm,
        "per_sign": per_sign,
    }


def evaluate_nb_full_reindex_perm(
    pairs: Sequence[Tuple[str, str]],
    c1: CorpusFeatures,
    c2: CorpusFeatures,
    nb_mode: str = "ppmi",
    n_perm: int = 2000,
    seed: int = SEED + 500,
) -> Dict[str, float]:
    """Exact full-reindexing permutation check for F_anchor_nb (permutes anchor basis simultaneously!)."""
    k = len(pairs)
    s1_list = [p[0] for p in pairs]
    s2_list = [p[1] for p in pairs]

    # Precompute full k x k left/right PPMI or cond_prob matrices for fast reindexing
    def build_lr(c: CorpusFeatures, slist: List[str]) -> Tuple[List[List[float]], List[List[float]]]:
        L = [[0.0] * k for _ in range(k)]
        R = [[0.0] * k for _ in range(k)]
        for i, si in enumerate(slist):
            in_t = c.in_deg[si]
            out_t = c.out_deg[si]
            for m, sm in enumerate(slist):
                if nb_mode == "ppmi":
                    L[i][m] = c.ppmi(sm, si)
                    R[i][m] = c.ppmi(si, sm)
                else:
                    L[i][m] = c.bg[sm][si] / in_t if in_t > 0 else 0.0
                    R[i][m] = c.bg[si][sm] / out_t if out_t > 0 else 0.0
        return L, R

    L1, R1 = build_lr(c1, s1_list)
    L2, R2 = build_lr(c2, s2_list)

    # Precompute squared norms excluding each anchor m
    norm1_excl = [[0.0] * k for _ in range(k)]
    norm2_excl = [[0.0] * k for _ in range(k)]
    for i in range(k):
        tot1 = sum(L1[i][m] ** 2 + R1[i][m] ** 2 for m in range(k))
        tot2 = sum(L2[i][m] ** 2 + R2[i][m] ** 2 for m in range(k))
        for m in range(k):
            v1 = tot1 - (L1[i][m] ** 2 + R1[i][m] ** 2)
            v2 = tot2 - (L2[i][m] ** 2 + R2[i][m] ** 2)
            norm1_excl[i][m] = math.sqrt(v1) if v1 > 1e-15 else 0.0
            norm2_excl[i][m] = math.sqrt(v2) if v2 > 1e-15 else 0.0

    def mrr_for_perm(perm: List[int]) -> Tuple[float, float]:
        rr_sum = 0.0
        rk_sum = 0.0
        for i in range(k):
            n1 = norm1_excl[i][i]
            pi_i = perm[i]
            scores = [0.0] * k
            if n1 > 0.0:
                l1_i = L1[i]
                r1_i = R1[i]
                for j in range(k):
                    n2 = norm2_excl[j][pi_i]
                    if n2 > 0.0:
                        l2_j = L2[j]
                        r2_j = R2[j]
                        dot = 0.0
                        for m in range(k):
                            if m != i:
                                pm = perm[m]
                                dot += l1_i[m] * l2_j[pm] + r1_i[m] * r2_j[pm]
                        scores[j] = dot / (n1 * n2)
            rks = midranks_desc(scores)
            rk = rks[pi_i]
            rr_sum += 1.0 / rk
            rk_sum += rk
        return rr_sum / k, rk_sum / k

    obs_mrr, obs_mr = mrr_for_perm(list(range(k)))
    rng = random.Random(seed)
    perm = list(range(k))
    null_mrr = []
    null_mr = []
    ge_mrr = 0
    le_mr = 0
    for _ in range(n_perm):
        rng.shuffle(perm)
        mrr_p, mr_p = mrr_for_perm(perm)
        null_mrr.append(mrr_p)
        null_mr.append(mr_p)
        if mrr_p >= obs_mrr - 1e-12:
            ge_mrr += 1
        if mr_p <= obs_mr + 1e-12:
            le_mr += 1

    mm = statistics.mean(null_mrr)
    ms = statistics.stdev(null_mrr) if len(null_mrr) > 1 else 0.0
    mrm = statistics.mean(null_mr)
    mrs = statistics.stdev(null_mr) if len(null_mr) > 1 else 0.0
    return {
        "n_perm": n_perm,
        "obs_MRR": round(obs_mrr, 4),
        "MRR_Z": round((obs_mrr - mm) / ms, 3) if ms > 0 else 0.0,
        "MRR_p": round((1 + ge_mrr) / (n_perm + 1), 5),
        "obs_mean_rank": round(obs_mr, 3),
        "mean_rank_Z": round((mrm - obs_mr) / mrs, 3) if mrs > 0 else 0.0,
        "mean_rank_p": round((1 + le_mr) / (n_perm + 1), 5),
    }


# ---------------------------------------------------------------------------
# 4. Statistical Helpers (Mann-Whitney U, Spearman, Pearson + Permutation)
# ---------------------------------------------------------------------------

def mann_whitney_u(xs: Sequence[float], ys: Sequence[float], n_perm: int = 10000, seed: int = SEED) -> Dict[str, float]:
    """Exact two-group Mann-Whitney U test (testing xs > ys) with tie-corrected Z and permutation p."""
    nx, ny = len(xs), len(ys)
    if nx == 0 or ny == 0:
        return {"n_x": nx, "n_y": ny, "error": "empty_group"}

    u_x = 0.0
    for x in xs:
        for y in ys:
            if x > y:
                u_x += 1.0
            elif x == y:
                u_x += 0.5
    auc = u_x / (nx * ny)

    # Normal approximation with tie correction
    combined = list(xs) + list(ys)
    n = nx + ny
    counts = Counter(combined)
    tie_term = sum(t ** 3 - t for t in counts.values() if t > 1)
    mu = nx * ny / 2.0
    var = (nx * ny / 12.0) * ((n + 1) - tie_term / (n * (n - 1))) if n > 1 else 0.0
    z = (u_x - mu) / math.sqrt(var) if var > 0 else 0.0
    p_one_norm = 0.5 * math.erfc(z / math.sqrt(2.0))
    p_two_norm = min(1.0, 2.0 * min(p_one_norm, 1.0 - p_one_norm))

    # Exact permutation p-value (one-sided: mean(xs) >= mean(ys) / U_x >= obs)
    rng = random.Random(seed)
    idx_all = list(range(n))
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(idx_all)
        x_idx = idx_all[:nx]
        y_idx = idx_all[nx:]
        u_p = 0.0
        for i in x_idx:
            xi = combined[i]
            for j in y_idx:
                yj = combined[j]
                if xi > yj:
                    u_p += 1.0
                elif xi == yj:
                    u_p += 0.5
        if u_p >= u_x - 1e-12:
            ge += 1
    p_perm_one = (1 + ge) / (n_perm + 1)

    return {
        "n_x": nx,
        "n_y": ny,
        "mean_x": round(statistics.mean(xs), 4),
        "median_x": round(statistics.median(xs), 4),
        "mean_y": round(statistics.mean(ys), 4),
        "median_y": round(statistics.median(ys), 4),
        "U": round(u_x, 2),
        "AUC": round(auc, 4),
        "Z": round(z, 3),
        "p_one_sided_norm": round(p_one_norm, 5),
        "p_two_sided_norm": round(p_two_norm, 5),
        "p_one_sided_perm": round(p_perm_one, 5),
    }


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    rx = midranks_desc(xs)
    ry = midranks_desc(ys)
    return csa.pearson_r(rx, ry)


def perm_corr_test(
    xs: Sequence[float], ys: Sequence[float], n_perm: int = N_PERM_SUPPORT, seed: int = SEED
) -> Dict[str, float]:
    n = len(xs)
    if n < 3:
        return {"n": n, "error": "too_few_points"}
    obs_r = csa.pearson_r(xs, ys)
    obs_rho = spearman_rho(xs, ys)
    rng = random.Random(seed)
    ys_p = list(ys)
    ge_r = 0
    ge_rho = 0
    null_r = []
    null_rho = []
    for _ in range(n_perm):
        rng.shuffle(ys_p)
        rp = csa.pearson_r(xs, ys_p)
        rhop = spearman_rho(xs, ys_p)
        null_r.append(rp)
        null_rho.append(rhop)
        if rp >= obs_r - 1e-12:
            ge_r += 1
        if rhop >= obs_rho - 1e-12:
            ge_rho += 1
    rm, rs = statistics.mean(null_r), statistics.stdev(null_r)
    rhom, rhos = statistics.mean(null_rho), statistics.stdev(null_rho)
    return {
        "n": n,
        "pearson_r": round(obs_r, 4),
        "pearson_Z": round((obs_r - rm) / rs, 3) if rs > 0 else 0.0,
        "pearson_p_one": round((1 + ge_r) / (n_perm + 1), 5),
        "spearman_rho": round(obs_rho, 4),
        "spearman_Z": round((obs_rho - rhom) / rhos, 3) if rhos > 0 else 0.0,
        "spearman_p_one": round((1 + ge_rho) / (n_perm + 1), 5),
        "n_permutations": n_perm,
    }


# ---------------------------------------------------------------------------
# 5. Scoring Arbitrary Pair (ch, la) Against a Candidate Pool (Anti-Leakage)
# ---------------------------------------------------------------------------

def score_pair_with_anchors(
    ch_sign: str,
    la_sign: str,
    c_ch: CorpusFeatures,
    c_la: CorpusFeatures,
    anchors: Sequence[Tuple[str, str]],
    weights: Dict[str, float],
    nb_mode: str = "ppmi",
    include_sup: bool = False,
) -> Dict[str, float]:
    """Score (ch_sign, la_sign) strictly excluding ch_sign and la_sign from the anchor basis."""
    filt_anc = [(a, b) for (a, b) in anchors if a != ch_sign and b != la_sign]
    anc_ch = [a for a, _ in filt_anc]
    anc_la = [b for _, b in filt_anc]

    sp = sim_pos(c_ch, ch_sign, c_la, la_sign)
    sl = sim_len(c_ch, ch_sign, c_la, la_sign)
    se = sim_ent(c_ch, ch_sign, c_la, la_sign)
    v1 = c_ch.anchor_nb_vec(ch_sign, anc_ch, mode=nb_mode)
    v2 = c_la.anchor_nb_vec(la_sign, anc_la, mode=nb_mode)
    sn = vec_cosine(v1, v2)
    ss = sim_sup(c_ch, ch_sign, c_la, la_sign) if include_sup else 0.0

    comp = {"F_pos": sp, "F_len": sl, "F_anchor_nb": sn, "F_entropy": se}
    if include_sup:
        comp["F_sup"] = ss
    w_sum = sum(weights.get(k, 0.0) for k in comp)
    joint = sum(weights.get(k, 0.0) * v for k, v in comp.items()) / w_sum if w_sum > 0 else 0.0

    out = {k: round(v, 4) for k, v in comp.items()}
    out["F_joint"] = round(joint, 4)
    out["n_anchors_used"] = len(filt_anc)
    return out


# ---------------------------------------------------------------------------
# 6. Main Orchestration
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.time()
    print("=== Branch 8: Constrained CH <-> LA Cross-Script Alignment via LOOCV ===")

    # 1. Load corpora and verify 100% identity with branch4_structural loaders
    ch_meta = load_ch_with_meta()
    la_sigla_meta = load_la_sigla_with_meta()
    la_kap_meta = load_la_kaphtor_with_meta(set(la_sigla_meta["phon_to_codes"].keys()))
    lb_data = csa.load_lb_corpus()

    # Exact consistency assertions against branch4_structural
    ch_ref = csa.load_ch_corpus()
    sigla_ref = csa.load_la_sigla()
    kap_ref = csa.load_la_kaphtor_corpus(set(sigla_ref["phon_to_codes"].keys()))
    assert ch_meta["words_ge2"] == ch_ref["words_ge2"], "CH words_ge2 mismatch!"
    assert ch_meta["standalone_1"] == ch_ref["standalone_1"], "CH standalone_1 mismatch!"
    assert la_sigla_meta["words_code_ge2"] == sigla_ref["words_code_ge2"], "SigLA code mismatch!"
    assert la_sigla_meta["words_phon_ge2"] == sigla_ref["words_phon_ge2"], "SigLA phon mismatch!"
    assert la_kap_meta["words_ge2"] == kap_ref["words_ge2"], "Kaphtor words mismatch!"
    print("Verified 100% identical word streams against branch4_structural/cross_script_alignment.py.")

    # Build CorpusFeatures objects
    cf_ch = CorpusFeatures(
        "CH", ch_meta["words_ge2"], ch_meta["standalone_1"],
        ch_meta["words_ge2_meta"], ch_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_la_sigla_code = CorpusFeatures(
        "LA_SigLA_code", la_sigla_meta["words_code_ge2"], la_sigla_meta["standalone_code_1"],
        la_sigla_meta["words_ge2_meta"], la_sigla_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_la_sigla_phon = CorpusFeatures(
        "LA_SigLA_phon", la_sigla_meta["words_phon_ge2"], la_sigla_meta["standalone_phon_1"],
        la_sigla_meta["words_ge2_meta"], la_sigla_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_la_kap = CorpusFeatures(
        "LA_Kaphtor", la_kap_meta["words_ge2"], la_kap_meta["standalone_1"],
        la_kap_meta["words_ge2_meta"], la_kap_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_lb = CorpusFeatures(
        "LB_DAMOS", lb_data["words_ge2"], lb_data["standalone_1"], None, None, min_freq_active=3,
    )

    code_to_phon = la_sigla_meta["code_to_phon"]
    phon_to_codes = la_sigla_meta["phon_to_codes"]

    # -----------------------------------------------------------------------
    # TASK 8.1: LA <-> LB Positive-Control LOOCV & Frozen Feature Selection
    # -----------------------------------------------------------------------
    print("\n--- Task 8.1: LA (SigLA strict) <-> LB (DAMOS clean) LOOCV Benchmark ---")
    shared_la_lb = sorted(
        s for s in (set(phon_to_codes.keys()) & set(cf_lb.freq_ge2.keys()))
        if cf_la_sigla_phon.freq_ge2[s] >= 3 and cf_lb.freq_ge2[s] >= 3
    )
    la_lb_pairs = [(s, s) for s in shared_la_lb]
    print(f"Active LA <-> LB pairs (freq >= 3): k = {len(la_lb_pairs)}")

    # Compare PPMI vs cond_prob on LA <-> LB ONLY to pick anchor_nb representation
    mats_lalb_ppmi = compute_loocv_matrices(la_lb_pairs, cf_la_sigla_phon, cf_lb, include_sup=False, nb_mode="ppmi")
    mats_lalb_cond = compute_loocv_matrices(la_lb_pairs, cf_la_sigla_phon, cf_lb, include_sup=False, nb_mode="cond")
    res_nb_ppmi = evaluate_matrix_loocv(mats_lalb_ppmi["F_anchor_nb"], la_lb_pairs, N_PERM_LOOCV, SEED + 10)
    res_nb_cond = evaluate_matrix_loocv(mats_lalb_cond["F_anchor_nb"], la_lb_pairs, N_PERM_LOOCV, SEED + 11)
    nb_mode_frozen = "ppmi" if res_nb_ppmi["MRR"] >= res_nb_cond["MRR"] else "cond"
    mats_lalb = mats_lalb_ppmi if nb_mode_frozen == "ppmi" else mats_lalb_cond
    print(f"  Anchor-NB representation check on LA<->LB: PPMI MRR={res_nb_ppmi['MRR']} (Z={res_nb_ppmi['MRR_Z']}) vs CondProb MRR={res_nb_cond['MRR']} (Z={res_nb_cond['MRR_Z']}) -> FROZEN: {nb_mode_frozen}")

    feat_names = ["F_pos", "F_len", "F_anchor_nb", "F_entropy"]
    lalb_indiv: Dict[str, Dict[str, object]] = {}
    for idx_f, fn in enumerate(feat_names):
        res = evaluate_matrix_loocv(mats_lalb[fn], la_lb_pairs, N_PERM_LOOCV, SEED + 20 + idx_f)
        lalb_indiv[fn] = res
        print(
            f"  {fn:12s}: Top1={res['top1_acc']:.3f} ({res['top1_hits']}/{res['k']}), "
            f"Top3={res['top3_acc']:.3f}, Top5={res['top5_acc']:.3f}, "
            f"MRR={res['MRR']:.4f} (Z={res['MRR_Z']:+.2f}, p={res['MRR_p']:.5f}), "
            f"MeanRk={res['mean_rank']:.2f} (Z={res['mean_rank_Z']:+.2f})"
        )

    # Full-reindexing permutation verification for F_anchor_nb on LA <-> LB (1,000 perms for speed)
    nb_reindex_lalb = evaluate_nb_full_reindex_perm(la_lb_pairs, cf_la_sigla_phon, cf_lb, nb_mode=nb_mode_frozen, n_perm=1000, seed=SEED + 99)
    print(f"  F_anchor_nb exact full-reindex perm check (1,000 perms): MRR={nb_reindex_lalb['obs_MRR']} (Z={nb_reindex_lalb['MRR_Z']:+.2f}, p={nb_reindex_lalb['MRR_p']:.4f})")

    # Positive-signal features on LA <-> LB (MRR_Z > 1.96)
    pos_signal_feats = [fn for fn in feat_names if lalb_indiv[fn]["MRR_Z"] > 1.96]
    if not pos_signal_feats:
        pos_signal_feats = list(feat_names)

    # Equal-weight combination of positive-signal features
    weights_equal = {fn: (1.0 / len(pos_signal_feats) if fn in pos_signal_feats else 0.0) for fn in feat_names}
    mat_lalb_eq = combine_matrices(mats_lalb, weights_equal)
    res_lalb_eq = evaluate_matrix_loocv(mat_lalb_eq, la_lb_pairs, N_PERM_LOOCV, SEED + 30)

    # LA <-> LB calibrated weights: proportional to MRR lift (MRR - MRR_null_mean) for positive-signal features
    lifts = {
        fn: max(0.0, lalb_indiv[fn]["MRR"] - lalb_indiv[fn]["MRR_null_mean"]) if fn in pos_signal_feats else 0.0
        for fn in feat_names
    }
    lift_sum = sum(lifts.values())
    weights_cal = {fn: round(lifts[fn] / lift_sum, 4) for fn in feat_names}
    # Normalize exact sum to 1.0
    w_tot = sum(weights_cal.values())
    weights_cal = {fn: round(w / w_tot, 6) for fn, w in weights_cal.items()}
    mat_lalb_cal = combine_matrices(mats_lalb, weights_cal)
    res_lalb_cal = evaluate_matrix_loocv(mat_lalb_cal, la_lb_pairs, N_PERM_LOOCV, SEED + 31)

    print(f"  FROZEN positive-signal features: {pos_signal_feats}")
    print(f"  FROZEN equal weights:      {weights_equal}")
    print(f"  FROZEN calibrated weights: {weights_cal}")
    print(
        f"  F_joint_equal: Top1={res_lalb_eq['top1_acc']:.3f} ({res_lalb_eq['top1_hits']}/{res_lalb_eq['k']}), "
        f"Top3={res_lalb_eq['top3_acc']:.3f}, Top5={res_lalb_eq['top5_acc']:.3f}, "
        f"MRR={res_lalb_eq['MRR']:.4f} (Z={res_lalb_eq['MRR_Z']:+.2f}, p={res_lalb_eq['MRR_p']:.5f}), "
        f"MeanRk={res_lalb_eq['mean_rank']:.2f}"
    )
    print(
        f"  F_joint_cal:   Top1={res_lalb_cal['top1_acc']:.3f} ({res_lalb_cal['top1_hits']}/{res_lalb_cal['k']}), "
        f"Top3={res_lalb_cal['top3_acc']:.3f}, Top5={res_lalb_cal['top5_acc']:.3f}, "
        f"MRR={res_lalb_cal['MRR']:.4f} (Z={res_lalb_cal['MRR_Z']:+.2f}, p={res_lalb_cal['MRR_p']:.5f}), "
        f"MeanRk={res_lalb_cal['mean_rank']:.2f}"
    )

    task81 = {
        "k_active": len(la_lb_pairs),
        "nb_mode_comparison": {
            "ppmi": {k: res_nb_ppmi[k] for k in ("top1_acc", "top3_acc", "top5_acc", "MRR", "MRR_Z", "MRR_p", "mean_rank")},
            "cond_prob": {k: res_nb_cond[k] for k in ("top1_acc", "top3_acc", "top5_acc", "MRR", "MRR_Z", "MRR_p", "mean_rank")},
            "frozen_nb_mode": nb_mode_frozen,
        },
        "nb_full_reindex_perm_check": nb_reindex_lalb,
        "individual_features": lalb_indiv,
        "positive_signal_features": pos_signal_feats,
        "frozen_weights_equal": weights_equal,
        "frozen_weights_calibrated": weights_cal,
        "F_joint_equal": res_lalb_eq,
        "F_joint_calibrated": res_lalb_cal,
    }

    # -----------------------------------------------------------------------
    # Load ch_la_correspondences.json
    # -----------------------------------------------------------------------
    with open(AEGEAN_DIR / "ch_la_correspondences.json", encoding="utf-8") as f:
        corr_json = json.load(f)
    corr_records = corr_json.get("records", [])

    # Build FMV 2022 HIGH core & Full 1-to-1 consensus pair lists (same logic as cross_script_alignment.py)
    fmv_high_code: List[Tuple[str, str]] = []
    fmv_high_phon: List[Tuple[str, str]] = []
    for r in corr_records:
        if "Ferrara-Montecchi-Valerio 2022" in r.get("source", "") and r.get("confidence") == "HIGH":
            ch_num = str(r["ch_number"]).zfill(3)
            la_code = r["linear_a_sign"]
            la_val = csa.norm_phon(r.get("linear_b_value"))
            fmv_high_code.append((ch_num, la_code))
            if la_val and la_val != "?":
                fmv_high_phon.append((ch_num, la_val))

    conf_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "CANDIDATE": 3, "NEAR_MISS_PENDING_PALAEOGRAPHY": 4}
    sorted_corr = sorted(
        corr_records,
        key=lambda r: (
            conf_rank.get(r.get("confidence", ""), 9),
            0 if "Ferrara-Montecchi-Valerio 2022" in r.get("source", "") else 1,
            str(r.get("ch_number", "")).zfill(3),
        ),
    )
    seen_ch, seen_la = set(), set()
    full_1to1_code: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_code = r["linear_a_sign"]
        if ch_num not in seen_ch and la_code not in seen_la:
            seen_ch.add(ch_num)
            seen_la.add(la_code)
            full_1to1_code.append((ch_num, la_code))

    seen_ch_p, seen_la_p = set(), set()
    full_1to1_phon: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_val = csa.norm_phon(r.get("linear_b_value"))
        if la_val and la_val != "?" and ch_num not in seen_ch_p and la_val not in seen_la_p:
            seen_ch_p.add(ch_num)
            seen_la_p.add(la_val)
            full_1to1_phon.append((ch_num, la_val))

    # -----------------------------------------------------------------------
    # TASK 8.2: Strict LOOCV Validation on CH <-> LA (Frozen Weights + F_sup)
    # -----------------------------------------------------------------------
    print("\n--- Task 8.2: Strict LOOCV Validation on CH <-> LA ---")

    # Pre-specified un-tuned F_sup addition (0.85 * F_joint_cal + 0.15 * F_sup)
    weights_cal_plus_sup = {fn: round(0.85 * w, 6) for fn, w in weights_cal.items()}
    weights_cal_plus_sup["F_sup"] = 0.15

    def run_ch_la_suite(
        label: str,
        raw_pairs: List[Tuple[str, str]],
        c_la: CorpusFeatures,
        seed_base: int,
    ) -> Dict[str, object]:
        active = [(a, b) for (a, b) in raw_pairs if cf_ch.freq_ge2[a] >= 3 and c_la.freq_ge2[b] >= 3]
        mats = compute_loocv_matrices(active, cf_ch, c_la, include_sup=True, nb_mode=nb_mode_frozen)

        out: Dict[str, object] = {"k_active": len(active), "active_pairs": active, "features": {}}
        for idx_f, fn in enumerate(["F_pos", "F_len", "F_anchor_nb", "F_entropy", "F_sup"]):
            out["features"][fn] = evaluate_matrix_loocv(mats[fn], active, N_PERM_LOOCV, seed_base + idx_f)

        # Full-reindexing permutation check for F_anchor_nb (2,000 perms)
        out["nb_full_reindex_perm_check"] = evaluate_nb_full_reindex_perm(
            active, cf_ch, c_la, nb_mode=nb_mode_frozen, n_perm=2000, seed=seed_base + 50
        )

        mat_eq = combine_matrices(mats, weights_equal)
        mat_cal = combine_matrices(mats, weights_cal)
        mat_cal_sup = combine_matrices(mats, weights_cal_plus_sup)

        out["F_joint_equal"] = evaluate_matrix_loocv(mat_eq, active, N_PERM_LOOCV, seed_base + 10)
        out["F_joint_calibrated"] = evaluate_matrix_loocv(mat_cal, active, N_PERM_LOOCV, seed_base + 11)
        out["F_joint_cal_plus_sup"] = evaluate_matrix_loocv(mat_cal_sup, active, N_PERM_LOOCV, seed_base + 12)

        print(f"  [{label}] k={len(active)}:")
        for tag, r in [
            ("F_pos", out["features"]["F_pos"]),
            ("F_len", out["features"]["F_len"]),
            ("F_anchor_nb", out["features"]["F_anchor_nb"]),
            ("F_entropy", out["features"]["F_entropy"]),
            ("F_sup", out["features"]["F_sup"]),
            ("F_joint_equal", out["F_joint_equal"]),
            ("F_joint_cal", out["F_joint_calibrated"]),
            ("F_joint_cal+sup", out["F_joint_cal_plus_sup"]),
        ]:
            print(
                f"    {tag:16s}: Top1={r['top1_acc']:.3f} ({r['top1_hits']}/{r['k']}), "
                f"Top3={r['top3_acc']:.3f}, Top5={r['top5_acc']:.3f}, "
                f"MRR={r['MRR']:.4f} (Z={r['MRR_Z']:+.2f}, p={r['MRR_p']:.5f}), "
                f"MeanRk={r['mean_rank']:.2f} (Z={r['mean_rank_Z']:+.2f})"
            )
        return out

    task82 = {
        "weights_cal_plus_sup": weights_cal_plus_sup,
        "FMV2022_HIGH_LA_SigLA": run_ch_la_suite("FMV2022_HIGH vs LA_SigLA", fmv_high_code, cf_la_sigla_code, SEED + 100),
        "FMV2022_HIGH_LA_Kaphtor": run_ch_la_suite("FMV2022_HIGH vs LA_Kaphtor", fmv_high_phon, cf_la_kap, SEED + 200),
        "Full_1to1_LA_SigLA": run_ch_la_suite("Full_1to1 vs LA_SigLA", full_1to1_code, cf_la_sigla_code, SEED + 300),
        "Full_1to1_LA_Kaphtor": run_ch_la_suite("Full_1to1 vs LA_Kaphtor", full_1to1_phon, cf_la_kap, SEED + 400),
    }

    # -----------------------------------------------------------------------
    # TASK 8.3: Quantitative Arbitration of Scholarly Disputes & Goal 27
    # -----------------------------------------------------------------------
    print("\n--- Task 8.3: Scholarly Disputes, Goal 27 Candidates & Goal 26 Meta-Validation ---")
    # Anchor basis = active FMV 2022 HIGH pairs (strictly excluding sign(s) under test)
    fmv_anchors_sigla = task82["FMV2022_HIGH_LA_SigLA"]["active_pairs"]
    fmv_anchors_kap = task82["FMV2022_HIGH_LA_Kaphtor"]["active_pairs"]

    active_la_sigla = cf_la_sigla_code.active_signs
    active_la_kap = cf_la_kap.active_signs
    active_ch = cf_ch.active_signs

    def rank_la_for_ch(ch_s: str, target_la: str, c_la: CorpusFeatures, anchors: List[Tuple[str, str]], pool: List[str]) -> Dict[str, object]:
        if cf_ch.freq_ge2[ch_s] == 0 or c_la.freq_ge2[target_la] == 0:
            return {"error": "zero_freq", "ch_freq": cf_ch.freq_ge2[ch_s], "la_freq": c_la.freq_ge2[target_la]}
        cand_pool = sorted(set(pool) | {target_la})
        scored = []
        for la_c in cand_pool:
            sc = score_pair_with_anchors(ch_s, la_c, cf_ch, c_la, anchors, weights_cal, nb_mode_frozen, include_sup=True)
            scored.append((la_c, sc))
        ranks = midranks_desc([sc["F_joint"] for _, sc in scored])
        target_idx = next(i for i, (la_c, _) in enumerate(scored) if la_c == target_la)
        t_sc = scored[target_idx][1]
        best_idx = max(range(len(scored)), key=lambda i: scored[i][1]["F_joint"])
        return {
            "ch_sign": ch_s,
            "la_sign": target_la,
            "ch_freq": cf_ch.freq_ge2[ch_s],
            "la_freq": c_la.freq_ge2[target_la],
            "ch_pos": [round(x, 3) for x in cf_ch.f_pos[ch_s]],
            "la_pos": [round(x, 3) for x in c_la.f_pos[target_la]],
            "scores": t_sc,
            "rank_in_la_pool": round(ranks[target_idx], 2),
            "la_pool_size": len(cand_pool),
            "percentile": round(100.0 * (1.0 - (ranks[target_idx] - 1.0) / max(1, len(cand_pool) - 1)), 1),
            "best_la_match": scored[best_idx][0],
            "best_la_score": scored[best_idx][1]["F_joint"],
        }

    def rank_ch_for_la(target_ch: str, la_s: str, c_la: CorpusFeatures, anchors: List[Tuple[str, str]], pool_ch: List[str]) -> Dict[str, object]:
        if cf_ch.freq_ge2[target_ch] == 0 or c_la.freq_ge2[la_s] == 0:
            return {"error": "zero_freq", "ch_freq": cf_ch.freq_ge2[target_ch], "la_freq": c_la.freq_ge2[la_s]}
        cand_pool = sorted(set(pool_ch) | {target_ch})
        scored = []
        for ch_c in cand_pool:
            sc = score_pair_with_anchors(ch_c, la_s, cf_ch, c_la, anchors, weights_cal, nb_mode_frozen, include_sup=True)
            scored.append((ch_c, sc))
        ranks = midranks_desc([sc["F_joint"] for _, sc in scored])
        target_idx = next(i for i, (ch_c, _) in enumerate(scored) if ch_c == target_ch)
        return {
            "rank_in_ch_pool": round(ranks[target_idx], 2),
            "ch_pool_size": len(cand_pool),
            "percentile": round(100.0 * (1.0 - (ranks[target_idx] - 1.0) / max(1, len(cand_pool) - 1)), 1),
        }

    # Dispute 1: CH 007 -> AB09 (se) [Ferrara] vs AB73 (mi) [Davis]
    d1_ferrara_sigla = rank_la_for_ch("007", "AB09", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d1_davis_sigla = rank_la_for_ch("007", "AB73", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d1_ferrara_kap = rank_la_for_ch("007", "se", cf_la_kap, fmv_anchors_kap, active_la_kap)
    d1_davis_kap = rank_la_for_ch("007", "mi", cf_la_kap, fmv_anchors_kap, active_la_kap)

    # Dispute 2: AB54 (wa) -> CH 037 [Ferrara] vs CH 041 [Davis]
    d2_ferrara_sigla = rank_la_for_ch("037", "AB54", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d2_ferrara_sigla["reverse_rank"] = rank_ch_for_la("037", "AB54", cf_la_sigla_code, fmv_anchors_sigla, active_ch)
    d2_davis_sigla = rank_la_for_ch("041", "AB54", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d2_davis_sigla["reverse_rank"] = rank_ch_for_la("041", "AB54", cf_la_sigla_code, fmv_anchors_sigla, active_ch)
    d2_ferrara_kap = rank_la_for_ch("037", "wa", cf_la_kap, fmv_anchors_kap, active_la_kap)
    d2_davis_kap = rank_la_for_ch("041", "wa", cf_la_kap, fmv_anchors_kap, active_la_kap)

    # Dispute 3: AB38 (e) -> CH 028 [Ferrara] vs CH 094 [Davis]
    d3_ferrara_sigla = rank_la_for_ch("028", "AB38", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d3_ferrara_sigla["reverse_rank"] = rank_ch_for_la("028", "AB38", cf_la_sigla_code, fmv_anchors_sigla, active_ch)
    d3_davis_sigla = rank_la_for_ch("094", "AB38", cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
    d3_davis_sigla["reverse_rank"] = rank_ch_for_la("094", "AB38", cf_la_sigla_code, fmv_anchors_sigla, active_ch)
    d3_ferrara_kap = rank_la_for_ch("028", "e", cf_la_kap, fmv_anchors_kap, active_la_kap)
    d3_davis_kap = rank_la_for_ch("094", "e", cf_la_kap, fmv_anchors_kap, active_la_kap)

    disputes = {
        "dispute_1_CH007_se_vs_mi": {
            "ferrara_2022_AB09_se_sigla": d1_ferrara_sigla,
            "davis_2024_AB73_mi_sigla": d1_davis_sigla,
            "ferrara_2022_se_kaphtor": d1_ferrara_kap,
            "davis_2024_mi_kaphtor": d1_davis_kap,
        },
        "dispute_2_AB54_wa_CH037_vs_CH041": {
            "ferrara_2022_CH037_sigla": d2_ferrara_sigla,
            "davis_2024_CH041_sigla": d2_davis_sigla,
            "ferrara_2022_CH037_kaphtor": d2_ferrara_kap,
            "davis_2024_CH041_kaphtor": d2_davis_kap,
        },
        "dispute_3_AB38_e_CH028_vs_CH094": {
            "ferrara_2022_CH028_sigla": d3_ferrara_sigla,
            "davis_2024_CH094_sigla": d3_davis_sigla,
            "ferrara_2022_CH028_kaphtor": d3_ferrara_kap,
            "davis_2024_CH094_kaphtor": d3_davis_kap,
        },
    }

    # Goal 27 candidates (including 056->AB51 du, 013->AB27 re, 031->AB27 re, 054->AB80 ma, 052->AB24 ne)
    g27_targets = [
        ("056", "AB51", "du", "Goal27_CANDIDATE"),
        ("013", "AB27", "re", "Goal27_CANDIDATE_merger_013"),
        ("031", "AB27", "re", "FMV2022_HIGH_merger_031"),
        ("054", "AB80", "ma", "Goal27_NEAR_MISS_Goal29_CANDIDATE"),
        ("052", "AB24", "ne", "Goal27_CANDIDATE_firmed"),
    ]
    g27_results = []
    for ch_s, la_c, la_p, tag in g27_targets:
        r_sig = rank_la_for_ch(ch_s, la_c, cf_la_sigla_code, fmv_anchors_sigla, active_la_sigla)
        r_kap = rank_la_for_ch(ch_s, la_p, cf_la_kap, fmv_anchors_kap, active_la_kap)
        g27_results.append({
            "tag": tag,
            "ch_sign": ch_s,
            "la_code": la_c,
            "la_phon": la_p,
            "LA_SigLA": r_sig,
            "LA_Kaphtor": r_kap,
        })

    # Also test merged (013+031) -> AB27 (re) by creating a synthetic merged CH corpus!
    merged_words = [tuple("013+031" if s in ("013", "031") else s for s in w) for w in ch_meta["words_ge2"]]
    merged_stand = [tuple("013+031" if s in ("013", "031") else s for s in w) for w in ch_meta["standalone_1"]]
    cf_ch_merged = CorpusFeatures("CH_merged_013_031", merged_words, merged_stand, ch_meta["words_ge2_meta"], ch_meta["standalone_1_meta"])
    anc_no_31_sig = [(a, b) for a, b in fmv_anchors_sigla if a != "031" and b != "AB27"]
    anc_no_31_kap = [(a, b) for a, b in fmv_anchors_kap if a != "031" and b != "re"]
    merged_sc_sig = score_pair_with_anchors("013+031", "AB27", cf_ch_merged, cf_la_sigla_code, anc_no_31_sig, weights_cal, nb_mode_frozen, include_sup=True)
    merged_sc_kap = score_pair_with_anchors("013+031", "re", cf_ch_merged, cf_la_kap, anc_no_31_kap, weights_cal, nb_mode_frozen, include_sup=True)

    # Meta-validation against goal26_verdict (SUPPORTED vs CONTRA_INDICATED, plus INDETERMINATE)
    g26_scored = []
    for r in corr_records:
        gv = r.get("goal26_verdict")
        if not isinstance(gv, dict):
            continue
        verdict = gv.get("verdict")
        ch_s = str(r["ch_number"]).zfill(3)
        la_c = r["linear_a_sign"]
        la_p = csa.norm_phon(r.get("linear_b_value"))
        if cf_ch.freq_ge2[ch_s] >= 3 and cf_la_sigla_code.freq_ge2[la_c] >= 3:
            sc_sig = score_pair_with_anchors(ch_s, la_c, cf_ch, cf_la_sigla_code, fmv_anchors_sigla, weights_cal, nb_mode_frozen, include_sup=True)
        else:
            sc_sig = None
        if la_p and la_p != "?" and cf_ch.freq_ge2[ch_s] >= 3 and cf_la_kap.freq_ge2[la_p] >= 3:
            sc_kap = score_pair_with_anchors(ch_s, la_p, cf_ch, cf_la_kap, fmv_anchors_kap, weights_cal, nb_mode_frozen, include_sup=True)
        else:
            sc_kap = None
        g26_scored.append({
            "id": r["id"],
            "ch_sign": ch_s,
            "la_code": la_c,
            "la_phon": la_p,
            "goal26_verdict": verdict,
            "goal26_composite": gv.get("composite"),
            "goal26_p": gv.get("p_value"),
            "ch_freq": cf_ch.freq_ge2[ch_s],
            "la_sigla_freq": cf_la_sigla_code.freq_ge2[la_c],
            "score_sigla": sc_sig,
            "score_kaphtor": sc_kap,
        })

    sup_sig = [x["score_sigla"]["F_joint"] for x in g26_scored if x["goal26_verdict"] == "SUPPORTED" and x["score_sigla"]]
    con_sig = [x["score_sigla"]["F_joint"] for x in g26_scored if x["goal26_verdict"] == "CONTRA_INDICATED" and x["score_sigla"]]
    ind_sig = [x["score_sigla"]["F_joint"] for x in g26_scored if x["goal26_verdict"] == "INDETERMINATE" and x["score_sigla"]]

    sup_kap = [x["score_kaphtor"]["F_joint"] for x in g26_scored if x["goal26_verdict"] == "SUPPORTED" and x["score_kaphtor"]]
    con_kap = [x["score_kaphtor"]["F_joint"] for x in g26_scored if x["goal26_verdict"] == "CONTRA_INDICATED" and x["score_kaphtor"]]

    mwu_sig = mann_whitney_u(sup_sig, con_sig, n_perm=10000, seed=SEED + 600)
    mwu_kap = mann_whitney_u(sup_kap, con_kap, n_perm=10000, seed=SEED + 601)

    # Also test correlation between our F_joint and Goal 26 composite score across all scored records with non-null composite
    g26_pairs_sig = [(x["score_sigla"]["F_joint"], x["goal26_composite"]) for x in g26_scored if x["score_sigla"] and x["goal26_composite"] is not None]
    g26_corr_sig = perm_corr_test([a for a, _ in g26_pairs_sig], [b for _, b in g26_pairs_sig], n_perm=5000, seed=SEED + 602)

    print(f"  Goal 26 SUPPORTED vs CONTRA_INDICATED (LA_SigLA): U={mwu_sig['U']}, AUC={mwu_sig['AUC']}, Z={mwu_sig['Z']}, p_perm={mwu_sig['p_one_sided_perm']} (mean {mwu_sig['mean_x']} vs {mwu_sig['mean_y']})")
    print(f"  Goal 26 SUPPORTED vs CONTRA_INDICATED (LA_Kaphtor): U={mwu_kap['U']}, AUC={mwu_kap['AUC']}, Z={mwu_kap['Z']}, p_perm={mwu_kap['p_one_sided_perm']} (mean {mwu_kap['mean_x']} vs {mwu_kap['mean_y']})")
    print(f"  Correlation(F_joint, Goal26_composite) on n={g26_corr_sig['n']}: r={g26_corr_sig['pearson_r']} (p={g26_corr_sig['pearson_p_one']}), rho={g26_corr_sig['spearman_rho']} (p={g26_corr_sig['spearman_p_one']})")

    task83 = {
        "disputes": disputes,
        "goal27_candidates": g27_results,
        "goal27_merger_013_031": {
            "ch_freq_merged": cf_ch_merged.freq_ge2["013+031"],
            "LA_SigLA_AB27": merged_sc_sig,
            "LA_Kaphtor_re": merged_sc_kap,
        },
        "goal26_meta_validation": {
            "mann_whitney_SUPPORTED_vs_CONTRA_SigLA": mwu_sig,
            "mann_whitney_SUPPORTED_vs_CONTRA_Kaphtor": mwu_kap,
            "indeterminate_mean_SigLA": round(statistics.mean(ind_sig), 4) if ind_sig else None,
            "corr_with_goal26_composite_SigLA": g26_corr_sig,
            "records": g26_scored,
        },
    }

    # -----------------------------------------------------------------------
    # TASK 8.4: Ranked Discovery Atlas + Chronological & Support Bridges
    # -----------------------------------------------------------------------
    print("\n--- Task 8.4: Unmapped CH Discovery Atlas & Back-Applicability Bridges ---")
    mapped_ch_all = {str(r["ch_number"]).zfill(3) for r in corr_records}
    unmapped_ch_ge10 = sorted(
        [s for s, f in cf_ch.freq_ge2.items() if s not in mapped_ch_all and f >= 10],
        key=lambda s: (-cf_ch.freq_ge2[s], s),
    )
    print(f"  Unmapped CH signs with freq >= 10 (in len>=2 words): {len(unmapped_ch_ge10)} -> {unmapped_ch_ge10}")

    discovery_atlas = []
    for ch_s in unmapped_ch_ge10:
        pos = cf_ch.f_pos[ch_s]
        sup = cf_ch.f_sup.get(ch_s, (0.0, 0.0, 0.0))
        pure_vowel_flag = pos[0] >= 0.65

        # Score against ALL active LA SigLA signs (including AB and A3xx)
        sig_cands = []
        for la_c in active_la_sigla:
            sc = score_pair_with_anchors(ch_s, la_c, cf_ch, cf_la_sigla_code, fmv_anchors_sigla, weights_cal, nb_mode_frozen, include_sup=True)
            sig_cands.append({
                "la_code": la_c,
                "la_phon": code_to_phon.get(la_c, "UNMAPPED"),
                "la_freq": cf_la_sigla_code.freq_ge2[la_c],
                "la_pos": [round(x, 3) for x in cf_la_sigla_code.f_pos[la_c]],
                "la_sup": [round(x, 3) for x in cf_la_sigla_code.f_sup.get(la_c, (0.0, 0.0, 0.0))],
                **sc,
            })
        sig_cands.sort(key=lambda x: -x["F_joint"])

        # Also score against ALL active LA Kaphtor signs (including *301, *304, *306, *311, *188, etc.)
        kap_cands = []
        for la_p in active_la_kap:
            sc = score_pair_with_anchors(ch_s, la_p, cf_ch, cf_la_kap, fmv_anchors_kap, weights_cal, nb_mode_frozen, include_sup=True)
            kap_cands.append({
                "la_sign": la_p,
                "la_freq": cf_la_kap.freq_ge2[la_p],
                "la_pos": [round(x, 3) for x in cf_la_kap.f_pos[la_p]],
                "la_sup": [round(x, 3) for x in cf_la_kap.f_sup.get(la_p, (0.0, 0.0, 0.0))],
                **sc,
            })
        kap_cands.sort(key=lambda x: -x["F_joint"])

        # Top A3xx / unmapped LA candidates specifically
        a3xx_sig = [c for c in sig_cands if c["la_phon"] == "UNMAPPED"][:3]
        a3xx_kap = [c for c in kap_cands if c["la_sign"].startswith("*")][:3]

        entry = {
            "ch_sign": ch_s,
            "freq_ge2": cf_ch.freq_ge2[ch_s],
            "freq_standalone": cf_ch.freq_1[ch_s],
            "pos_profile": [round(x, 3) for x in pos],
            "pure_vowel_initial_flag": pure_vowel_flag,
            "support_profile": {
                "seal_nodule": round(sup[0], 3),
                "bar_tablet": round(sup[1], 3),
                "other_vessel": round(sup[2], 3),
                "counts": cf_ch.sup_counts[ch_s],
            },
            "top5_LA_SigLA": sig_cands[:5],
            "top5_LA_Kaphtor": kap_cands[:5],
            "top3_unmapped_A3xx_SigLA": a3xx_sig,
            "top3_unmapped_star_Kaphtor": a3xx_kap,
        }
        discovery_atlas.append(entry)
        top1_s = sig_cands[0]
        print(
            f"    CH {ch_s} (n={cf_ch.freq_ge2[ch_s]:3d}, pos={[round(x,2) for x in pos]}, "
            f"V-flag={str(pure_vowel_flag):5s}, seal={sup[0]:.2f}/bar={sup[1]:.2f}): "
            f"Top1_SigLA={top1_s['la_code']}({top1_s['la_phon']}) [{top1_s['F_joint']:.3f}]"
        )

    # --- Task 8.4b: Back-Application to Branch 5.3 (Chronological & Regional Continuity) ---
    print("\n  [Task 8.4b] Chronological & Regional Continuity (Protopalatial vs Neopalatial):")

    def filter_words_by_meta(
        words: Sequence[Tuple[str, ...]],
        metas: Sequence[Dict[str, str]],
        key: str,
        val: str,
    ) -> List[Tuple[str, ...]]:
        return [w for w, m in zip(words, metas) if m.get(key) == val]

    def ch_to_subcorpus_alignment(
        ch_words: Sequence[Tuple[str, ...]],
        la_words: Sequence[Tuple[str, ...]],
        pairs: Sequence[Tuple[str, str]],
        min_freq: int = 3,
    ) -> Dict[str, object]:
        p1, f1, _ = csa.build_positional_and_transitions(ch_words)
        p2, f2, _ = csa.build_positional_and_transitions(la_words)
        active = [(a, b) for a, b in pairs if f1[a] >= min_freq and f2[b] >= min_freq]
        k = len(active)
        if k < 3:
            return {"n_words_la": len(la_words), "k_active": k, "mean_cos": None, "pos_r": None}
        cos_vals = [csa.cosine_sim(p1[a], p2[b]) for a, b in active]
        flat1 = [x for a, _ in active for x in p1[a]]
        flat2 = [x for _, b in active for x in p2[b]]
        return {
            "n_words_la": len(la_words),
            "k_active": k,
            "mean_cos": round(statistics.mean(cos_vals), 4),
            "pos_r": round(csa.pearson_r(flat1, flat2), 4),
        }

    def size_equalized_chrono_compare(
        label: str,
        la_words_A: List[Tuple[str, ...]],
        la_words_B: List[Tuple[str, ...]],
        pairs: Sequence[Tuple[str, str]],
        min_freq: int = 2,
        n_reps: int = N_SUBSAMPLE_CHRONO,
        seed: int = SEED + 700,
    ) -> Dict[str, object]:
        """Compare CH positional alignment to LA subcorpus A vs subcorpus B, size-equalized to min(|A|, |B|)."""
        target_n = min(len(la_words_A), len(la_words_B))
        p_ch, f_ch, _ = csa.build_positional_and_transitions(ch_meta["words_ge2"])
        rng = random.Random(seed)

        def eval_sub(sub: List[Tuple[str, ...]]) -> Tuple[int, Optional[float], Optional[float]]:
            p2, f2, _ = csa.build_positional_and_transitions(sub)
            active = [(a, b) for a, b in pairs if f_ch[a] >= min_freq and f2[b] >= min_freq]
            k = len(active)
            if k < 3:
                return (k, None, None)
            mc = statistics.mean(csa.cosine_sim(p_ch[a], p2[b]) for a, b in active)
            f1 = [x for a, _ in active for x in p_ch[a]]
            f2v = [x for _, b in active for x in p2[b]]
            return (k, mc, csa.pearson_r(f1, f2v))

        full_A = ch_to_subcorpus_alignment(ch_meta["words_ge2"], la_words_A, pairs, min_freq=min_freq)
        full_B = ch_to_subcorpus_alignment(ch_meta["words_ge2"], la_words_B, pairs, min_freq=min_freq)

        cos_A, cos_B, r_A, r_B, k_A, k_B = [], [], [], [], [], []
        for _ in range(n_reps):
            sub_A = la_words_A if len(la_words_A) <= target_n else rng.sample(la_words_A, target_n)
            sub_B = la_words_B if len(la_words_B) <= target_n else rng.sample(la_words_B, target_n)
            ka, ca, ra = eval_sub(sub_A)
            kb, cb, rb = eval_sub(sub_B)
            k_A.append(ka)
            k_B.append(kb)
            if ca is not None:
                cos_A.append(ca)
                r_A.append(ra)
            if cb is not None:
                cos_B.append(cb)
                r_B.append(rb)

        # Also compare on the COMMON active pair set (pairs with freq >= min_freq in CH, A, and B)
        pA_full, fA_full, _ = csa.build_positional_and_transitions(la_words_A)
        pB_full, fB_full, _ = csa.build_positional_and_transitions(la_words_B)
        common_pairs = [(a, b) for a, b in pairs if f_ch[a] >= min_freq and fA_full[b] >= min_freq and fB_full[b] >= min_freq]
        common_A_cos = round(statistics.mean(csa.cosine_sim(p_ch[a], pA_full[b]) for a, b in common_pairs), 4) if common_pairs else None
        common_B_cos = round(statistics.mean(csa.cosine_sim(p_ch[a], pB_full[b]) for a, b in common_pairs), 4) if common_pairs else None

        res = {
            "label": label,
            "min_freq": min_freq,
            "n_words_A": len(la_words_A),
            "n_words_B": len(la_words_B),
            "size_equalized_N": target_n,
            "reps": n_reps,
            "full_A": full_A,
            "full_B": full_B,
            "common_active_k": len(common_pairs),
            "common_A_mean_cos": common_A_cos,
            "common_B_mean_cos": common_B_cos,
            "equalized_A": {
                "mean_k": round(statistics.mean(k_A), 2),
                "mean_cos": round(statistics.mean(cos_A), 4) if cos_A else None,
                "std_cos": round(statistics.stdev(cos_A), 4) if len(cos_A) > 1 else 0.0,
                "mean_pos_r": round(statistics.mean(r_A), 4) if r_A else None,
            },
            "equalized_B": {
                "mean_k": round(statistics.mean(k_B), 2),
                "mean_cos": round(statistics.mean(cos_B), 4) if cos_B else None,
                "std_cos": round(statistics.stdev(cos_B), 4) if len(cos_B) > 1 else 0.0,
                "mean_pos_r": round(statistics.mean(r_B), 4) if r_B else None,
            },
            "win_rate_A_over_B_cos": round(
                sum(1 for ca, cb in zip(cos_A, cos_B) if ca > cb) / max(1, min(len(cos_A), len(cos_B))), 4
            ),
        }
        print(
            f"    {label:38s} (N_eq={target_n:3d}, min_f={min_freq}): "
            f"A cos={res['equalized_A']['mean_cos']} (k={res['equalized_A']['mean_k']}) vs "
            f"B cos={res['equalized_B']['mean_cos']} (k={res['equalized_B']['mean_k']}) | "
            f"common(k={len(common_pairs)}): A={common_A_cos} vs B={common_B_cos}"
        )
        return res

    sig_proto = filter_words_by_meta(la_sigla_meta["words_code_ge2"], la_sigla_meta["words_ge2_meta"], "period_class", "protopalatial")
    sig_neo = filter_words_by_meta(la_sigla_meta["words_code_ge2"], la_sigla_meta["words_ge2_meta"], "period_class", "neopalatial")
    sig_mp = filter_words_by_meta(la_sigla_meta["words_code_ge2"], la_sigla_meta["words_ge2_meta"], "region_class", "mallia_phaistos")
    sig_ht = filter_words_by_meta(la_sigla_meta["words_code_ge2"], la_sigla_meta["words_ge2_meta"], "region_class", "ht_za_kh")

    kap_proto = filter_words_by_meta(la_kap_meta["words_ge2"], la_kap_meta["words_ge2_meta"], "period_class", "protopalatial")
    kap_neo = filter_words_by_meta(la_kap_meta["words_ge2"], la_kap_meta["words_ge2_meta"], "period_class", "neopalatial")
    kap_mp = filter_words_by_meta(la_kap_meta["words_ge2"], la_kap_meta["words_ge2_meta"], "region_class", "mallia_phaistos")
    kap_ht = filter_words_by_meta(la_kap_meta["words_ge2"], la_kap_meta["words_ge2_meta"], "region_class", "ht_za_kh")

    chrono_results = {
        "SigLA_Proto_vs_Neo_FMV_min2": size_equalized_chrono_compare("SigLA Proto vs Neo (FMV)", sig_proto, sig_neo, fmv_high_code, min_freq=2, seed=SEED + 701),
        "SigLA_Proto_vs_Neo_Full_min2": size_equalized_chrono_compare("SigLA Proto vs Neo (Full)", sig_proto, sig_neo, full_1to1_code, min_freq=2, seed=SEED + 702),
        "SigLA_MalliaPhaistos_vs_HTZAKH_Full_min2": size_equalized_chrono_compare("SigLA Malia/Phaistos vs HT/ZA/KH", sig_mp, sig_ht, full_1to1_code, min_freq=2, seed=SEED + 703),
        "Kaphtor_Proto_vs_Neo_FMV_min2": size_equalized_chrono_compare("Kaphtor Proto vs Neo (FMV)", kap_proto, kap_neo, fmv_high_phon, min_freq=2, seed=SEED + 704),
        "Kaphtor_Proto_vs_Neo_Full_min2": size_equalized_chrono_compare("Kaphtor Proto vs Neo (Full)", kap_proto, kap_neo, full_1to1_phon, min_freq=2, seed=SEED + 705),
        "Kaphtor_MalliaPhaistos_vs_HTZAKH_Full_min2": size_equalized_chrono_compare("Kaphtor Malia/Phaistos vs HT/ZA/KH", kap_mp, kap_ht, full_1to1_phon, min_freq=2, seed=SEED + 706),
        "Kaphtor_Proto_vs_Neo_Full_min3": size_equalized_chrono_compare("Kaphtor Proto vs Neo (Full, min3)", kap_proto, kap_neo, full_1to1_phon, min_freq=3, seed=SEED + 707),
    }

    # --- Task 8.4c: Back-Application to Branches 4A/5/6 (Administrative Support Transfer) ---
    print("\n  [Task 8.4c] Administrative Support Transfer (5,000-draw permutation tests):")

    def test_support_transfer(
        label: str,
        pairs: Sequence[Tuple[str, str]],
        c_la: CorpusFeatures,
        seed: int,
    ) -> Dict[str, object]:
        active = [(a, b) for a, b in pairs if cf_ch.freq_ge2[a] >= 3 and c_la.freq_ge2[b] >= 3]
        ch_seal = [cf_ch.f_sup.get(a, (0.0, 0.0, 0.0))[0] for a, _ in active]
        la_seal = [c_la.f_sup.get(b, (0.0, 0.0, 0.0))[0] for _, b in active]
        ch_bar = [cf_ch.f_sup.get(a, (0.0, 0.0, 0.0))[1] for a, _ in active]
        la_tab = [c_la.f_sup.get(b, (0.0, 0.0, 0.0))[1] for _, b in active]

        t_seal = perm_corr_test(ch_seal, la_seal, n_perm=N_PERM_SUPPORT, seed=seed)
        t_bar = perm_corr_test(ch_bar, la_tab, n_perm=N_PERM_SUPPORT, seed=seed + 1)
        print(
            f"    {label:28s} (k={len(active):2d}): "
            f"seal/nodule r={t_seal['pearson_r']:+.3f} (p={t_seal['pearson_p_one']:.4f}), rho={t_seal['spearman_rho']:+.3f} (p={t_seal['spearman_p_one']:.4f}) | "
            f"bar/tablet r={t_bar['pearson_r']:+.3f} (p={t_bar['pearson_p_one']:.4f})"
        )
        return {
            "k_active": len(active),
            "seal_nodule_transfer": t_seal,
            "bar_tablet_transfer": t_bar,
            "pair_support_table": [
                {
                    "ch_sign": a,
                    "la_sign": b,
                    "ch_seal_nod": round(ch_seal[i], 3),
                    "la_seal_nod": round(la_seal[i], 3),
                    "ch_bar_tab": round(ch_bar[i], 3),
                    "la_bar_tab": round(la_tab[i], 3),
                }
                for i, (a, b) in enumerate(active)
            ],
        }

    support_transfer = {
        "FMV2022_HIGH_SigLA": test_support_transfer("FMV2022_HIGH vs SigLA", fmv_high_code, cf_la_sigla_code, SEED + 800),
        "Full_1to1_SigLA": test_support_transfer("Full_1to1 vs SigLA", full_1to1_code, cf_la_sigla_code, SEED + 810),
        "FMV2022_HIGH_Kaphtor": test_support_transfer("FMV2022_HIGH vs Kaphtor", fmv_high_phon, cf_la_kap, SEED + 820),
        "Full_1to1_Kaphtor": test_support_transfer("Full_1to1 vs Kaphtor", full_1to1_phon, cf_la_kap, SEED + 830),
    }

    task84 = {
        "unmapped_ch_discovery_atlas": discovery_atlas,
        "chronological_regional_continuity": chrono_results,
        "administrative_support_transfer": support_transfer,
    }

    # Assemble & write final JSON
    output = {
        "meta": {
            "branch": "Branch 8 — Constrained CH <-> LA Cross-Script Sign-Value Alignment via LOOCV",
            "seed": SEED,
            "n_permutations_loocv": N_PERM_LOOCV,
            "n_permutations_support": N_PERM_SUPPORT,
            "n_subsample_chrono": N_SUBSAMPLE_CHRONO,
            "stdlib_only": True,
            "runtime_seconds": round(time.time() - t0, 2),
        },
        "task_8_1_la_lb_calibration": task81,
        "task_8_2_ch_la_loocv": task82,
        "task_8_3_disputes_and_goal27": task83,
        "task_8_4_discovery_and_bridges": task84,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\nSaved complete Branch 8 JSON to {OUT_JSON} in {output['meta']['runtime_seconds']}s.")


if __name__ == "__main__":
    main()
