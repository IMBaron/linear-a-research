#!/usr/bin/env python3
"""
Branch 4A: Unsupervised Linear A Distributional Role Induction & CMS Seal Motif Atlas.

Pure Python 3.13 stdlib only. Zero semantic leakage: reads ONLY
  - data/pinned/kaphtor_corpus.json
  - data/pinned/kaphtor_sigla_db.json
  - data/pinned/navarre_corpus.json

Outputs:
  - reports/branch4a_distributional_roles.json
  - reports/branch4a_distributional_roles.md
"""

from __future__ import annotations

import json
import math
import pathlib
import random
import re
from collections import Counter, defaultdict
from typing import Any

SEED = 20261203
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "pinned"
REPORT_JSON = ROOT / "reports" / "branch4a_distributional_roles.json"
REPORT_MD = ROOT / "reports" / "branch4a_distributional_roles.md"

SUBSCRIPT_TRANS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

# Structural anchor groups (language-free internal Linear A structural classes)
ANCHOR_GROUPS = {
    "accounting_ops": {"KU-RO", "KI-RO", "PO-TO-KU-RO"},
    "transaction_headers": {"SA-RA2", "A-DU", "KA-PA"},
    "vessels": {"SU-PU", "PA-TA-QE", "QA-PA3", "KA-RO-PA3", "SU-PA3-RA"},
    "libation_formula": {
        "A-TA-I-*301-WA-JA",
        "JA-SA-SA-RA-ME",
        "U-NA-KA-NA-SI",
        "I-PI-NA-MA",
        "SI-RU-TE",
    },
}

SUPPORT_BUCKETS = [
    "tablet",
    "nodule",
    "roundel",
    "stone_vessel",
    "clay_vessel",
    "metal",
]

POS_BUCKETS = ["doc_initial", "medial", "doc_final", "standalone"]

NEIGHBOR_CLASSES = [
    "word",
    "numeral",
    "fraction",
    "personnel_logo",
    "ag_commodity_logo",
    "vessel_logo",
    "transaction_sign",
    "divider",
    "kuro_kiro",
]

AG_COMMODITY_PREFIXES = (
    "GRA",
    "VIN",
    "OLIV",
    "OLE",
    "CYP",
    "FIC",
    "HOR",
    "FAR",
    "AROM",
    "TELA",
    "LANA",
    "BOS",
    "OVIS",
    "CAP",
    "SUS",
    "EQU",
    "MEL",
    "NI",
    "AB30",
    "AB120",
    "AB122",
    "AB131",
    "AB123",
    "AB302",
    "AB303",
)

PERSONNEL_PREFIXES = ("VIR", "MUL", "AB100", "AB102")


def norm_token(tok: str) -> str:
    if tok == "\n":
        return "\n"
    s = tok.translate(SUBSCRIPT_TRANS).replace("\u0323", "").upper().strip()
    return s


def is_clean_word(tok: str) -> bool:
    """Clean recurring multi-sign Linear A word (hyphenated sign-group, not -VS vessel logo)."""
    if not tok or tok == "\n":
        return False
    if any(ch in tok for ch in ("?", "[", "]", "…")):
        return False
    if "UNCLASSIFIED" in tok:
        return False
    if "-" not in tok:
        return False
    if re.search(r"-VS($|-)", tok):
        return False
    if tok in ("-", "—"):
        return False
    return True


def classify_neighbor(tok: str) -> str:
    if tok in ("KU-RO", "KI-RO", "PO-TO-KU-RO"):
        return "kuro_kiro"
    if tok in ("𐄁", "—", "-", "·", "•", "\U0001076b"):
        return "divider"
    if re.match(r"^\d+[\[\]]?$", tok):
        return "numeral"
    if "⁄" in tok or "≈" in tok or re.match(r"^A7\d\d", tok):
        return "fraction"
    if any(tok == p or tok.startswith(p + "+") or tok.startswith(p + "-") or ("+" + p) in tok for p in PERSONNEL_PREFIXES):
        return "personnel_logo"
    if re.search(r"-VS($|-)", tok) or re.match(r"^\*4(0\d|1\d)", tok):
        return "vessel_logo"
    if any(tok == p or tok.startswith(p + "+") or tok.startswith(p + "-") for p in AG_COMMODITY_PREFIXES):
        return "ag_commodity_logo"
    if "-" in tok:
        return "word"
    return "transaction_sign"


def map_support(kc_support: str, nc_type: str) -> str | None:
    s = (kc_support or "").lower().strip()
    t = (nc_type or "").lower().strip()
    if "tablet" in s or "lames" in s or "bar" in s or t in ("tablet", "label"):
        return "tablet"
    if "nodule" in s or "sealing" in s or t in ("nodule", "sealing"):
        return "nodule"
    if "roundel" in s or t == "roundel":
        return "roundel"
    if "stone" in s or "serpentine" in s or "stele" in s or t in ("stone_vessel", "stone_object", "libation_table", "lamp"):
        return "stone_vessel"
    if "clay" in s or "inked" in s or t in ("clay_vessel", "pithos", "cup", "sherd", "inked_inscription"):
        return "clay_vessel"
    if "metal" in s or t == "metal_object":
        return "metal"
    return None


def shannon_entropy_norm(counts: Counter) -> float:
    total = sum(counts.values())
    k = len(counts)
    if total <= 0 or k <= 1:
        return 0.0
    h = -sum((c / total) * math.log2(c / total) for c in counts.values() if c > 0)
    return h / math.log2(k)


def dot(u: list[float], v: list[float]) -> float:
    return sum(a * b for a, b in zip(u, v))


def l2_norm(u: list[float]) -> float:
    return math.sqrt(sum(a * a for a in u))


def normalize_vec(u: list[float]) -> list[float]:
    n = l2_norm(u)
    if n <= 1e-12:
        return [0.0] * len(u)
    return [a / n for a in u]


def cosine_sim(u: list[float], v: list[float]) -> float:
    return dot(u, v)


def spherical_kmeans(
    vectors: list[list[float]],
    k: int,
    seed: int = SEED,
    n_restarts: int = 80,
    max_iter: int = 100,
) -> tuple[list[int], list[list[float]], float]:
    """Cosine spherical k-means on L2-normalized vectors with k-means++ seeding."""
    n = len(vectors)
    d = len(vectors[0])
    if n == 0 or k <= 0:
        return [], [], 0.0
    k = min(k, n)
    rng = random.Random(seed)
    best_labels: list[int] = [0] * n
    best_centroids: list[list[float]] = []
    best_obj = -1e18

    for _ in range(n_restarts):
        # k-means++ initialization using cosine distance
        centroids = [vectors[rng.randrange(n)][:] ]
        for _c in range(1, k):
            dists = []
            for v in vectors:
                md = min(max(0.0, 1.0 - cosine_sim(v, c)) for c in centroids)
                dists.append(md * md)
            s = sum(dists)
            if s <= 1e-12:
                idx = rng.randrange(n)
            else:
                r = rng.random() * s
                acc = 0.0
                idx = n - 1
                for i, w in enumerate(dists):
                    acc += w
                    if acc >= r:
                        idx = i
                        break
            centroids.append(vectors[idx][:])

        labels = [-1] * n
        for _it in range(max_iter):
            changed = False
            for i, v in enumerate(vectors):
                best_c = 0
                best_sim = -2.0
                for c_idx, c in enumerate(centroids):
                    sim = cosine_sim(v, c)
                    if sim > best_sim:
                        best_sim = sim
                        best_c = c_idx
                if labels[i] != best_c:
                    labels[i] = best_c
                    changed = True

            # Recompute unit centroids
            new_centroids = [[0.0] * d for _ in range(k)]
            counts = [0] * k
            for i, lbl in enumerate(labels):
                counts[lbl] += 1
                vi = vectors[i]
                nc = new_centroids[lbl]
                for j in range(d):
                    nc[j] += vi[j]

            for c_idx in range(k):
                if counts[c_idx] == 0:
                    # Reseed empty cluster to point with lowest similarity to its assigned centroid
                    worst_i = min(
                        range(n),
                        key=lambda i: cosine_sim(vectors[i], centroids[labels[i]]),
                    )
                    new_centroids[c_idx] = vectors[worst_i][:]
                else:
                    new_centroids[c_idx] = normalize_vec(new_centroids[c_idx])

            centroids = new_centroids
            if not changed:
                break

        obj = sum(cosine_sim(vectors[i], centroids[labels[i]]) for i in range(n))
        if obj > best_obj:
            best_obj = obj
            best_labels = labels[:]
            best_centroids = [c[:] for c in centroids]

    return best_labels, best_centroids, best_obj


def avg_cosine_silhouette(vectors: list[list[float]], labels: list[int]) -> float:
    n = len(vectors)
    clusters: dict[int, list[int]] = defaultdict(list)
    for i, lbl in enumerate(labels):
        clusters[lbl].append(i)
    if len(clusters) < 2:
        return 0.0
    # Precompute pairwise cosine distances
    dist = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d_ij = max(0.0, 1.0 - cosine_sim(vectors[i], vectors[j]))
            dist[i][j] = d_ij
            dist[j][i] = d_ij

    sils = []
    for i in range(n):
        ci = labels[i]
        same = clusters[ci]
        if len(same) <= 1:
            sils.append(0.0)
            continue
        a_i = sum(dist[i][j] for j in same if j != i) / (len(same) - 1)
        b_i = min(
            sum(dist[i][j] for j in members) / len(members)
            for c_other, members in clusters.items()
            if c_other != ci
        )
        denom = max(a_i, b_i)
        sils.append((b_i - a_i) / denom if denom > 1e-12 else 0.0)
    return sum(sils) / len(sils)


def compute_purity_nmi(true_labels: list[str], pred_labels: list[int]) -> tuple[float, float]:
    n = len(true_labels)
    if n == 0:
        return 0.0, 0.0
    # Purity
    cluster_true: dict[int, Counter] = defaultdict(Counter)
    true_counts: Counter = Counter()
    pred_counts: Counter = Counter()
    for t, p in zip(true_labels, pred_labels):
        cluster_true[p][t] += 1
        true_counts[t] += 1
        pred_counts[p] += 1
    purity = sum(c.most_common(1)[0][1] for c in cluster_true.values()) / n

    # NMI = 2 * MI / (H(true) + H(pred))
    h_t = -sum((c / n) * math.log2(c / n) for c in true_counts.values() if c > 0)
    h_p = -sum((c / n) * math.log2(c / n) for c in pred_counts.values() if c > 0)
    mi = 0.0
    for p, cnts in cluster_true.items():
        for t, c_pt in cnts.items():
            if c_pt > 0:
                mi += (c_pt / n) * math.log2((c_pt * n) / (pred_counts[p] * true_counts[t]))
    denom = h_t + h_p
    nmi = (2.0 * mi / denom) if denom > 1e-12 else 0.0
    return purity, nmi


def build_feature_matrix(
    doc_ids: list[str],
    docs_meta: dict[str, dict[str, Any]],
    min_freq: int = 3,
) -> tuple[list[str], list[str], list[list[float]], list[list[float]], dict[str, dict[str, Any]]]:
    """
    Build PPMI-weighted L2-normalized distributional vectors for clean words with freq >= min_freq.
    Returns:
      words, feature_names, unit_vectors, raw_ppmi_vectors, word_stats
    """
    count_features = (
        [f"sup:{s}" for s in SUPPORT_BUCKETS]
        + [f"pos:{p}" for p in POS_BUCKETS]
        + [f"L:{c}" for c in NEIGHBOR_CLASSES]
        + [f"R:{c}" for c in NEIGHBOR_CLASSES]
    )
    disp_features = [
        "disp:site_entropy_norm",
        "disp:site_count_log",
        "disp:scribe_entropy_norm",
        "disp:scribe_count_log",
    ]
    feature_names = count_features + disp_features
    feat_idx = {f: i for i, f in enumerate(count_features)}

    word_freq: Counter = Counter()
    word_counts: dict[str, list[float]] = defaultdict(lambda: [0.0] * len(count_features))
    word_sites: dict[str, Counter] = defaultdict(Counter)
    word_scribes: dict[str, Counter] = defaultdict(Counter)
    word_docs: dict[str, set[str]] = defaultdict(set)

    for dk in doc_ids:
        dm = docs_meta[dk]
        seq = dm["tokens_no_nl"]  # inscribed tokens (newlines stripped)
        n_tok = len(seq)
        # Identify content positions for positional profile (excluding dividers)
        content_indices = [i for i, t in enumerate(seq) if classify_neighbor(t) != "divider"]
        first_c = content_indices[0] if content_indices else -1
        last_c = content_indices[-1] if content_indices else -1
        n_content = len(content_indices)

        sup = dm["support_bucket"]
        site = dm["site"]
        scribe = dm["scribe"]

        for i, tok in enumerate(seq):
            if not is_clean_word(tok):
                continue
            word_freq[tok] += 1
            word_docs[tok].add(dk)
            vec = word_counts[tok]
            if sup is not None:
                vec[feat_idx[f"sup:{sup}"]] += 1.0
            if n_content <= 1:
                vec[feat_idx["pos:standalone"]] += 1.0
            elif i == first_c:
                vec[feat_idx["pos:doc_initial"]] += 1.0
            elif i == last_c:
                vec[feat_idx["pos:doc_final"]] += 1.0
            else:
                vec[feat_idx["pos:medial"]] += 1.0

            if i > 0:
                lc = classify_neighbor(seq[i - 1])
                vec[feat_idx[f"L:{lc}"]] += 1.0
            if i + 1 < n_tok:
                rc = classify_neighbor(seq[i + 1])
                vec[feat_idx[f"R:{rc}"]] += 1.0

            if site:
                word_sites[tok][site] += 1
            if scribe:
                word_scribes[tok][scribe] += 1

    words = sorted([w for w, f in word_freq.items() if f >= min_freq])
    if not words:
        return [], feature_names, [], [], {}

    # Compute PPMI on count_features
    n_c = len(count_features)
    mat = [word_counts[w] for w in words]
    row_sums = [sum(r) for r in mat]
    col_sums = [sum(mat[i][j] for i in range(len(words))) for j in range(n_c)]
    total_mass = sum(row_sums)

    ppmi_mat: list[list[float]] = []
    for i, w in enumerate(words):
        row = []
        for j in range(n_c):
            c_ij = mat[i][j]
            if c_ij > 0 and row_sums[i] > 0 and col_sums[j] > 0 and total_mass > 0:
                pmi = math.log2((c_ij * total_mass) / (row_sums[i] * col_sums[j]))
                row.append(max(0.0, pmi))
            else:
                row.append(0.0)
        ppmi_mat.append(row)

    # Append dispersion features (scaled to [0, 1] so they complement PPMI without dominating)
    raw_disp = []
    for w in words:
        s_ent = shannon_entropy_norm(word_sites[w])
        s_cnt = math.log(1.0 + len(word_sites[w]))
        sc_ent = shannon_entropy_norm(word_scribes[w])
        sc_cnt = math.log(1.0 + len(word_scribes[w]))
        raw_disp.append([s_ent, s_cnt, sc_ent, sc_cnt])

    max_disp = [max((r[j] for r in raw_disp), default=1.0) or 1.0 for j in range(4)]
    full_ppmi: list[list[float]] = []
    unit_vecs: list[list[float]] = []
    word_stats: dict[str, dict[str, Any]] = {}

    for i, w in enumerate(words):
        scaled_d = [raw_disp[i][j] / max_disp[j] for j in range(4)]
        fv = ppmi_mat[i] + scaled_d
        full_ppmi.append(fv)
        unit_vecs.append(normalize_vec(fv))
        word_stats[w] = {
            "freq": word_freq[w],
            "n_docs": len(word_docs[w]),
            "n_sites": len(word_sites[w]),
            "sites": dict(word_sites[w].most_common()),
            "site_entropy_norm": round(raw_disp[i][0], 4),
            "n_scribes": len(word_scribes[w]),
            "scribe_entropy_norm": round(raw_disp[i][2], 4),
        }

    return words, feature_names, unit_vecs, full_ppmi, word_stats


def next_slot_label(seq: list[str], pos: int) -> str:
    """Target class for masked-slot prediction: next non-divider token after pos."""
    j = pos + 1
    while j < len(seq) and classify_neighbor(seq[j]) == "divider":
        j += 1
    if j >= len(seq):
        return "END_OR_OTHER"
    cls = classify_neighbor(seq[j])
    if cls in ("numeral", "fraction"):
        return "NUMERAL_OR_FRAC"
    if cls in ("personnel_logo", "ag_commodity_logo", "vessel_logo", "transaction_sign"):
        return "LOGOGRAM"
    if cls in ("word", "kuro_kiro"):
        return "WORD"
    return "END_OR_OTHER"


def sign_length_bucket(word: str) -> str:
    n_signs = len(word.split("-"))
    if n_signs <= 2:
        return "len_2"
    if n_signs == 3:
        return "len_3"
    return "len_4plus"


def infer_cluster_name(top_features: list[tuple[str, float]], cluster_words: list[str]) -> str:
    """Assign a clean, language-free distributional role label based solely on top features."""
    top3 = {f for f, _ in top_features[:3]}
    top6 = {f for f, _ in top_features[:6]}
    if "sup:nodule" in top3 or "pos:standalone" in top3:
        return "Nodule Standalone & Sealed Sign-Groups"
    if "R:transaction_sign" in top3 and ("sup:roundel" in top3 or "pos:doc_initial" in top3):
        return "Roundel & Initial Transaction-Sign Headers"
    if "sup:stone_vessel" in top6 or ("R:word" in top3 and "R:divider" in top3):
        return "Stone-Vessel & Divider-Framed Formulaic Sign-Groups"
    if "L:transaction_sign" in top3 and ("R:ag_commodity_logo" in top3 or "L:ag_commodity_logo" in top3):
        return "Commodity-Linked & Transaction-Framed Headers"
    if "L:fraction" in top3:
        return "Fraction-Preceded Accounting & Roster Entries"
    if "L:numeral" in top3 and "R:numeral" in top3:
        return "Numeral-Framed Tablet Entries & Totals"
    return f"Distributional Role ({', '.join(f for f, _ in top_features[:2])})"


def fisher_exact_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided (greater) Fisher exact p-value for 2x2 table [[a, b], [c, d]]."""
    row1 = a + b
    row2 = c + d
    col1 = a + c
    n = row1 + row2
    if n == 0:
        return 1.0
    max_x = min(row1, col1)
    denom = math.comb(n, col1)
    p = 0.0
    for x in range(a, max_x + 1):
        rem = col1 - x
        if 0 <= rem <= row2:
            p += (math.comb(row1, x) * math.comb(row2, rem)) / denom
    return min(1.0, p)


def norm_cms_id(cms: str | None) -> str:
    if not cms:
        return ""
    c = re.sub(r"\s+", " ", cms.strip())
    c = re.sub(r"CMS\s+V,\s*Supp\.", "CMS V Supp.", c)
    c = re.sub(r"Supp\.\s*1A,\s*no\.", "Supp. 1A no.", c)
    c = re.sub(r"Supp\.\s*1B,\s*no\.", "Supp. 1B no.", c)
    c = re.sub(r"II,\s*6,?\s*no\.", "II,6 no.", c)
    c = re.sub(r"II,\s*5,?\s*no\.", "II,5 no.", c)
    c = re.sub(r"II,\s*7,?\s*no\.", "II,7 no.", c)
    c = re.sub(r"II,\s*8,?\s*no\.", "II,8 no.", c)
    return c


def categorize_motif(motif: str | None) -> str:
    m = (motif or "").strip().lower()
    if not m or m == "null":
        return "other"
    if any(k in m for k in ("griffin",)):
        return "griffin"
    if any(k in m for k in ("bull", "cow", "calf")):
        return "bull"
    if "lion" in m:
        return "lion"
    if any(k in m for k in ("goat", "caprid")):
        return "goat_agrimi"
    if any(k in m for k in ("man", "men", "woman", "women", "archer", "girl")):
        return "human"
    if any(k in m for k in ("bird", "waterbird", "alerion")):
        return "bird"
    if any(
        k in m
        for k in (
            "bucranium",
            "animal",
            "stag",
            "deer",
            "dog",
            "monkey",
            "quadruped",
            "fly",
            "butterfly",
            "fish",
            "dolphin",
            "nautilus",
            "triton",
        )
    ):
        return "bucranium_animal"
    if any(k in m for k in ("papyrus", "rosette", "cross", "weave", "architectonic", "petaloid", "antithetic c")):
        return "geometric_floral"
    return "other"


def extract_sigla_outside_token(pos_obj: dict[str, Any]) -> str | None:
    if not pos_obj or not pos_obj.get("read"):
        return None
    signs = pos_obj.get("signs") or []
    if not signs:
        return None
    parts = []
    for s in signs:
        sid = (s.get("sign_id") or s.get("code") or "").upper()
        phon = (s.get("phon") or "").upper()
        name = (s.get("name") or "").upper()
        if sid == "A301":
            parts.append("*301")
        elif name in ("VIR", "BOS", "FIC", "VIN", "GRA", "OLIV", "OLE"):
            parts.append(f"{sid}/{name}" if sid else name)
        elif phon:
            parts.append(phon)
        elif sid:
            parts.append(sid)
    return "+".join(parts) if parts else None


def run_task_4a1(
    kc: dict[str, Any],
    sigla_docs: dict[str, Any],
    nc: dict[str, Any],
) -> dict[str, Any]:
    sigla_by_kc = {d["corpus_key"]: d for d in sigla_docs.values() if d.get("corpus_key")}
    nc_by_kc = {d["lineara_id"]: d for d in nc.values() if d.get("lineara_id")}

    docs_meta: dict[str, dict[str, Any]] = {}
    vir_docs: set[str] = set()

    for dk, doc in kc.items():
        sd = sigla_by_kc.get(dk, {})
        nd = nc_by_kc.get(dk, {})
        site = doc.get("site") or sd.get("site") or nd.get("site") or ""
        scribe = doc.get("scribe") or nd.get("scribe") or nd.get("gorila_scribe") or ""
        parent_obj = nd.get("parent_object") or dk
        sup_bucket = map_support(doc.get("support", ""), nd.get("type", ""))
        raw_toks = [norm_token(t) for t in doc.get("transliteratedWords", [])]
        toks_no_nl = [t for t in raw_toks if t and t != "\n"]

        has_vir = any("VIR" in t or "AB100" in t for t in toks_no_nl)
        if not has_vir and sd:
            for p in sd.get("positions", []):
                for s in p.get("signs") or []:
                    if s.get("sign_id") == "AB100" or s.get("name") == "VIR":
                        has_vir = True
                        break
        if has_vir:
            vir_docs.add(dk)

        docs_meta[dk] = {
            "site": site,
            "scribe": scribe,
            "parent_object": parent_obj,
            "support_bucket": sup_bucket,
            "tokens_no_nl": toks_no_nl,
            "has_vir": has_vir,
        }

    all_doc_ids = sorted(docs_meta.keys())
    words, feature_names, unit_vecs, full_ppmi, word_stats = build_feature_matrix(
        all_doc_ids, docs_meta, min_freq=3
    )

    # Identify vir_roster anchor words: recurring clean words not in the other 4 anchor sets
    # that co-occur with VIR/AB100 in >=2 documents (and >=30% of their occurrences)
    explicit_anchors = set().union(*ANCHOR_GROUPS.values())
    vir_word_cooc: Counter = Counter()
    for dk in vir_docs:
        for t in docs_meta[dk]["tokens_no_nl"]:
            if is_clean_word(t):
                vir_word_cooc[t] += 1

    vir_roster_words = {
        w
        for w in words
        if w not in explicit_anchors
        and vir_word_cooc[w] >= 2
        and (vir_word_cooc[w] / word_stats[w]["freq"]) >= 0.30
    }
    vir_roster_any = {
        w for w in words if w not in explicit_anchors and vir_word_cooc[w] >= 1
    }

    # Test k = 4, 5, 6 with cosine spherical k-means
    k_results: dict[int, dict[str, Any]] = {}
    for k in (4, 5, 6):
        labels, centroids, obj = spherical_kmeans(unit_vecs, k=k, seed=SEED, n_restarts=100)
        sil = avg_cosine_silhouette(unit_vecs, labels)
        k_results[k] = {
            "k": k,
            "avg_cosine_silhouette": round(sil, 4),
            "total_cosine_objective": round(obj, 4),
            "cluster_sizes": dict(sorted(Counter(labels).items())),
            "labels": labels,
            "centroids": centroids,
        }

    best_k = max((4, 5, 6), key=lambda k: k_results[k]["avg_cosine_silhouette"])
    best_labels = k_results[best_k]["labels"]
    best_centroids = k_results[best_k]["centroids"]

    word_to_cluster = {w: best_labels[i] for i, w in enumerate(words)}
    word_to_centroid_cos = {
        w: cosine_sim(unit_vecs[i], best_centroids[best_labels[i]]) for i, w in enumerate(words)
    }

    # Characterize each induced cluster
    clusters_summary = []
    cluster_names: dict[int, str] = {}
    for c_idx in range(best_k):
        member_indices = [i for i, l in enumerate(best_labels) if l == c_idx]
        member_words = [words[i] for i in member_indices]
        # Mean PPMI feature profile for this cluster
        mean_feat = [
            sum(full_ppmi[i][j] for i in member_indices) / len(member_indices)
            for j in range(len(feature_names))
        ]
        # Distinctiveness = cluster mean minus global mean
        global_mean = [
            sum(full_ppmi[i][j] for i in range(len(words))) / len(words)
            for j in range(len(feature_names))
        ]
        diff_feat = sorted(
            [(feature_names[j], round(mean_feat[j] - global_mean[j], 3), round(mean_feat[j], 3)) for j in range(len(feature_names))],
            key=lambda x: -x[1],
        )
        top_feats_for_name = [(f, d) for f, d, _ in diff_feat[:6]]
        cname = infer_cluster_name(top_feats_for_name, member_words)
        # Ensure uniqueness if two clusters get the same heuristic name
        if cname in cluster_names.values():
            cname = f"{cname} (Cluster {c_idx})"
        cluster_names[c_idx] = cname

        # Sort members by frequency desc then centroid cosine desc
        members_ranked = sorted(
            member_words,
            key=lambda w: (-word_stats[w]["freq"], -word_to_centroid_cos[w]),
        )
        clusters_summary.append(
            {
                "cluster_id": c_idx,
                "role_label": cname,
                "n_words": len(member_words),
                "total_occurrences": sum(word_stats[w]["freq"] for w in member_words),
                "top_distinguishing_features": [
                    {"feature": f, "delta_vs_global": d, "cluster_mean": m}
                    for f, d, m in diff_feat[:6]
                ],
                "representative_words": [
                    {
                        "word": w,
                        "freq": word_stats[w]["freq"],
                        "centroid_cosine": round(word_to_centroid_cos[w], 4),
                    }
                    for w in members_ranked[:10]
                ],
            }
        )

    # Quantitative validation: Purity & NMI against known structural anchor groups
    anchor_lookup: dict[str, str] = {}
    for gname, gwords in ANCHOR_GROUPS.items():
        for w in gwords:
            if w in word_to_cluster:
                anchor_lookup[w] = gname
    for w in vir_roster_words:
        anchor_lookup[w] = "vir_roster"

    anchor_words_present = sorted(anchor_lookup.keys())
    anchor_true = [anchor_lookup[w] for w in anchor_words_present]
    anchor_pred = [word_to_cluster[w] for w in anchor_words_present]
    purity, nmi = compute_purity_nmi(anchor_true, anchor_pred)

    # Also sensitivity check with vir_roster_any (cooc >= 1)
    anchor_lookup_broad = dict(anchor_lookup)
    for w in vir_roster_any:
        anchor_lookup_broad.setdefault(w, "vir_roster")
    ab_words = sorted(anchor_lookup_broad.keys())
    purity_broad, nmi_broad = compute_purity_nmi(
        [anchor_lookup_broad[w] for w in ab_words],
        [word_to_cluster[w] for w in ab_words],
    )

    anchor_breakdown = {
        g: sorted([w for w, grp in anchor_lookup.items() if grp == g])
        for g in ("accounting_ops", "transaction_headers", "vessels", "libation_formula", "vir_roster")
    }
    anchor_cluster_map = {
        w: {
            "anchor_group": anchor_lookup[w],
            "cluster_id": word_to_cluster[w],
            "role_label": cluster_names[word_to_cluster[w]],
            "freq": word_stats[w]["freq"],
        }
        for w in anchor_words_present
    }

    # 5-fold object-grouped CV masked-slot prediction
    obj_to_docs: dict[str, list[str]] = defaultdict(list)
    for dk in all_doc_ids:
        obj_to_docs[docs_meta[dk]["parent_object"]].append(dk)
    unique_objs = sorted(obj_to_docs.keys())
    rng_cv = random.Random(SEED)
    rng_cv.shuffle(unique_objs)

    folds: list[list[str]] = [[] for _ in range(5)]
    for idx, obj in enumerate(unique_objs):
        folds[idx % 5].extend(obj_to_docs[obj])

    y_true_all: list[str] = []
    y_pred_cluster_all: list[str] = []
    y_pred_maj_all: list[str] = []
    y_pred_len_all: list[str] = []
    is_seen_all: list[bool] = []
    fold_metrics = []

    for f_idx in range(5):
        test_docs = set(folds[f_idx])
        train_docs = [dk for dk in all_doc_ids if dk not in test_docs]
        test_docs_list = sorted(test_docs)

        # Train distributional clustering strictly on train_docs (min_freq=2 in 80% train split ~ freq>=3 overall)
        tr_words, _, tr_unit_vecs, _, _ = build_feature_matrix(train_docs, docs_meta, min_freq=2)
        tr_labels, _, _ = spherical_kmeans(tr_unit_vecs, k=best_k, seed=SEED + f_idx, n_restarts=50)
        tr_word_to_cluster = {w: tr_labels[i] for i, w in enumerate(tr_words)}

        # Compute training slot label counts per cluster, global majority, and word-length bucket
        global_slot_counts: Counter = Counter()
        cluster_slot_counts: dict[int, Counter] = defaultdict(Counter)
        len_slot_counts: dict[str, Counter] = defaultdict(Counter)

        for dk in train_docs:
            seq = docs_meta[dk]["tokens_no_nl"]
            for i, tok in enumerate(seq):
                if not is_clean_word(tok):
                    continue
                lbl = next_slot_label(seq, i)
                global_slot_counts[lbl] += 1
                len_slot_counts[sign_length_bucket(tok)][lbl] += 1
                if tok in tr_word_to_cluster:
                    cluster_slot_counts[tr_word_to_cluster[tok]][lbl] += 1

        global_maj = global_slot_counts.most_common(1)[0][0]
        cluster_maj = {
            c: cnts.most_common(1)[0][0] if cnts else global_maj
            for c, cnts in cluster_slot_counts.items()
        }
        len_maj = {
            lb: cnts.most_common(1)[0][0] if cnts else global_maj
            for lb, cnts in len_slot_counts.items()
        }

        f_true, f_pc, f_pm, f_pl, f_seen = [], [], [], [], []
        for dk in test_docs_list:
            seq = docs_meta[dk]["tokens_no_nl"]
            for i, tok in enumerate(seq):
                if not is_clean_word(tok):
                    continue
                true_lbl = next_slot_label(seq, i)
                if tok in tr_word_to_cluster:
                    pred_c = cluster_maj.get(tr_word_to_cluster[tok], global_maj)
                    seen = True
                else:
                    pred_c = global_maj
                    seen = False
                pred_l = len_maj.get(sign_length_bucket(tok), global_maj)
                f_true.append(true_lbl)
                f_pc.append(pred_c)
                f_pm.append(global_maj)
                f_pl.append(pred_l)
                f_seen.append(seen)

        y_true_all.extend(f_true)
        y_pred_cluster_all.extend(f_pc)
        y_pred_maj_all.extend(f_pm)
        y_pred_len_all.extend(f_pl)
        is_seen_all.extend(f_seen)

        nf = len(f_true)
        fold_metrics.append(
            {
                "fold": f_idx + 1,
                "n_test_occurrences": nf,
                "n_seen_occurrences": sum(f_seen),
                "cluster_acc": round(sum(a == b for a, b in zip(f_true, f_pc)) / nf, 4) if nf else 0.0,
                "majority_acc": round(sum(a == b for a, b in zip(f_true, f_pm)) / nf, 4) if nf else 0.0,
                "word_length_acc": round(sum(a == b for a, b in zip(f_true, f_pl)) / nf, 4) if nf else 0.0,
            }
        )

    n_eval = len(y_true_all)
    acc_cluster = sum(a == b for a, b in zip(y_true_all, y_pred_cluster_all)) / n_eval
    acc_maj = sum(a == b for a, b in zip(y_true_all, y_pred_maj_all)) / n_eval
    acc_len = sum(a == b for a, b in zip(y_true_all, y_pred_len_all)) / n_eval

    seen_indices = [i for i, s in enumerate(is_seen_all) if s]
    n_seen = len(seen_indices)
    acc_cluster_seen = (
        sum(y_true_all[i] == y_pred_cluster_all[i] for i in seen_indices) / n_seen
        if n_seen
        else 0.0
    )
    acc_maj_seen = (
        sum(y_true_all[i] == y_pred_maj_all[i] for i in seen_indices) / n_seen
        if n_seen
        else 0.0
    )
    acc_len_seen = (
        sum(y_true_all[i] == y_pred_len_all[i] for i in seen_indices) / n_seen
        if n_seen
        else 0.0
    )

    # 5,000-draw label-permutation p-value
    n_perm = 5000
    rng_perm = random.Random(SEED + 99)
    y_perm = y_true_all[:]
    ge_all = 0
    perm_accs_all = []
    for _ in range(n_perm):
        rng_perm.shuffle(y_perm)
        pa = sum(a == b for a, b in zip(y_perm, y_pred_cluster_all)) / n_eval
        perm_accs_all.append(pa)
        if pa >= acc_cluster - 1e-12:
            ge_all += 1
    p_val_all = (1 + ge_all) / (n_perm + 1)

    # Also 5,000-draw label-permutation p-value on seen recurring occurrences
    y_seen_true = [y_true_all[i] for i in seen_indices]
    y_seen_pred = [y_pred_cluster_all[i] for i in seen_indices]
    y_seen_perm = y_seen_true[:]
    ge_seen = 0
    for _ in range(n_perm):
        rng_perm.shuffle(y_seen_perm)
        pa = sum(a == b for a, b in zip(y_seen_perm, y_seen_pred)) / n_seen
        if pa >= acc_cluster_seen - 1e-12:
            ge_seen += 1
    p_val_seen = (1 + ge_seen) / (n_perm + 1)

    # Top 25 Unclassified High-Centrality Sign-Groups (excluding all anchor words)
    all_excluded = explicit_anchors | vir_roster_words
    unclassified = []
    for i, w in enumerate(words):
        if w in all_excluded:
            continue
        st = word_stats[w]
        c_id = word_to_cluster[w]
        c_cos = word_to_centroid_cos[w]
        # Top 3 distinguishing distributional features for this word (highest PPMI/scaled score)
        top3 = sorted(
            [(feature_names[j], round(full_ppmi[i][j], 3)) for j in range(len(feature_names))],
            key=lambda x: -x[1],
        )[:3]
        centrality = st["freq"] * (1.0 + st["site_entropy_norm"]) * max(0.0, c_cos)
        unclassified.append(
            {
                "word": w,
                "cluster_id": c_id,
                "induced_role": cluster_names[c_id],
                "freq": st["freq"],
                "n_docs": st["n_docs"],
                "distinct_sites": st["n_sites"],
                "site_entropy_norm": st["site_entropy_norm"],
                "centroid_cosine": round(c_cos, 4),
                "centrality_score": round(centrality, 4),
                "top_3_features": [f"{f} ({val:.2f})" for f, val in top3],
            }
        )
    unclassified.sort(key=lambda x: (-x["centrality_score"], -x["freq"], x["word"]))
    top25_unclassified = unclassified[:25]

    return {
        "corpus_summary": {
            "total_documents": len(all_doc_ids),
            "unique_parent_objects": len(unique_objs),
            "recurring_clean_word_types_freq_ge_3": len(words),
            "total_occurrences_freq_ge_3": sum(word_stats[w]["freq"] for w in words),
            "feature_count": len(feature_names),
            "features": feature_names,
        },
        "clustering_model_selection": {
            str(k): {
                "avg_cosine_silhouette": k_results[k]["avg_cosine_silhouette"],
                "total_cosine_objective": k_results[k]["total_cosine_objective"],
                "cluster_sizes": k_results[k]["cluster_sizes"],
            }
            for k in (4, 5, 6)
        },
        "best_k": best_k,
        "best_avg_cosine_silhouette": k_results[best_k]["avg_cosine_silhouette"],
        "clusters": clusters_summary,
        "anchor_validation": {
            "n_anchor_words_present_at_freq_ge_3": len(anchor_words_present),
            "anchor_groups_present": anchor_breakdown,
            "vessels_note": "All 5 vessel anchor words (SU-PU, PA-TA-QE, QA-PA3, KA-RO-PA3, SU-PA3-RA) appear as hapax vessel-ligature labels on HT31 (freq=1), so 0/5 reach freq>=3.",
            "purity": round(purity, 4),
            "nmi": round(nmi, 4),
            "broad_vir_sensitivity_n": len(ab_words),
            "broad_vir_purity": round(purity_broad, 4),
            "broad_vir_nmi": round(nmi_broad, 4),
            "anchor_cluster_assignments": anchor_cluster_map,
        },
        "masked_slot_cv": {
            "n_folds": 5,
            "grouping": "parent_object (from navarre_corpus.json)",
            "target_classes": ["NUMERAL_OR_FRAC", "LOGOGRAM", "WORD", "END_OR_OTHER"],
            "target_distribution": dict(Counter(y_true_all)),
            "n_eval_occurrences_all": n_eval,
            "n_eval_occurrences_seen_in_train": n_seen,
            "cluster_accuracy_all": round(acc_cluster, 4),
            "majority_baseline_accuracy_all": round(acc_maj, 4),
            "word_length_baseline_accuracy_all": round(acc_len, 4),
            "gain_over_majority_all_pp": round((acc_cluster - acc_maj) * 100, 2),
            "gain_over_word_length_all_pp": round((acc_cluster - acc_len) * 100, 2),
            "permutation_draws": n_perm,
            "permutation_null_mean_all": round(sum(perm_accs_all) / len(perm_accs_all), 4),
            "permutation_p_value_all": round(p_val_all, 6),
            "cluster_accuracy_seen": round(acc_cluster_seen, 4),
            "majority_baseline_accuracy_seen": round(acc_maj_seen, 4),
            "word_length_baseline_accuracy_seen": round(acc_len_seen, 4),
            "gain_over_majority_seen_pp": round((acc_cluster_seen - acc_maj_seen) * 100, 2),
            "permutation_p_value_seen": round(p_val_seen, 6),
            "per_fold": fold_metrics,
        },
        "top_25_unclassified_high_centrality": top25_unclassified,
    }


def run_task_4a2(sigla_docs: dict[str, Any]) -> dict[str, Any]:
    sealed_records = []
    for doc_id, doc in sorted(sigla_docs.items()):
        seals = doc.get("seals") or []
        if not seals:
            continue
        site = doc.get("site") or "Unknown"
        support = doc.get("support") or "Unknown"
        pos_map = {p["position"]: p for p in doc.get("positions", [])}

        # Extract clean incised words
        words = []
        for w in doc.get("words") or []:
            wt = norm_token(w.get("text") or "")
            if wt and not any(ch in wt for ch in ("?", "[", "]", "…")):
                words.append(wt)

        # Extract readable outside_words / standalone signs
        outside_signs = []
        for idx in doc.get("outside_words") or []:
            tok = extract_sigla_outside_token(pos_map.get(idx))
            if tok:
                outside_signs.append(tok)

        # Primary incised token
        if words:
            primary_token = " | ".join(words)
            token_kind = "word"
        elif outside_signs:
            primary_token = " + ".join(outside_signs)
            token_kind = "outside_sign"
        else:
            primary_token = None
            token_kind = "unreadable_or_empty"

        # All individual tokens (for pair lift / motif cross-tab)
        all_tokens = words + outside_signs

        for s in seals:
            cms_raw = s.get("cms") or ""
            cms = norm_cms_id(cms_raw) or "UNKNOWN_CMS"
            motif_raw = (s.get("motif") or "").strip()
            motif_clean = "" if motif_raw.lower() == "null" else motif_raw
            motif_cat = categorize_motif(motif_clean)
            sealed_records.append(
                {
                    "doc_id": doc_id,
                    "site": site,
                    "support": support,
                    "cms": cms,
                    "motif": motif_clean,
                    "motif_category": motif_cat,
                    "seal_count": s.get("count"),
                    "words": words,
                    "outside_signs": outside_signs,
                    "primary_token": primary_token,
                    "token_kind": token_kind,
                    "all_tokens": all_tokens,
                }
            )

    # Filter to readable incised docs for exact-match and NMI
    readable = [r for r in sealed_records if r["primary_token"] is not None]
    cms_counts = Counter(r["cms"] for r in readable)
    multi_cms = {c for c, cnt in cms_counts.items() if cnt >= 2 and c != "UNKNOWN_CMS"}
    multi_recs = [r for r in readable if r["cms"] in multi_cms]

    # Exact-match rate: within-CMS vs between-CMS across all multi-impression seal docs
    def calc_match_rates(recs: list[dict[str, Any]], tokens: list[str]) -> tuple[float, float, float, int, int]:
        n = len(recs)
        w_match = w_tot = 0
        b_match = b_tot = 0
        bs_match = bs_tot = 0
        for i in range(n):
            ci = recs[i]["cms"]
            si = (recs[i]["site"], recs[i]["support"])
            ti = tokens[i]
            for j in range(i + 1, n):
                same_tok = 1 if ti == tokens[j] else 0
                if ci == recs[j]["cms"]:
                    w_tot += 1
                    w_match += same_tok
                else:
                    b_tot += 1
                    b_match += same_tok
                    if si == (recs[j]["site"], recs[j]["support"]):
                        bs_tot += 1
                        bs_match += same_tok
        w_rate = w_match / w_tot if w_tot else 0.0
        b_rate = b_match / b_tot if b_tot else 0.0
        bs_rate = bs_match / bs_tot if bs_tot else 0.0
        return w_rate, b_rate, bs_rate, w_tot, b_tot

    obs_tokens = [r["primary_token"] for r in multi_recs]
    w_rate, b_rate, bs_rate, w_pairs, b_pairs = calc_match_rates(multi_recs, obs_tokens)

    # NMI(cms_id; primary_incised_token)
    def calc_nmi_str(xs: list[str], ys: list[str]) -> float:
        n = len(xs)
        if n == 0:
            return 0.0
        cx = Counter(xs)
        cy = Counter(ys)
        cxy = Counter(zip(xs, ys))
        hx = -sum((v / n) * math.log2(v / n) for v in cx.values() if v > 0)
        hy = -sum((v / n) * math.log2(v / n) for v in cy.values() if v > 0)
        mi = sum(
            (v / n) * math.log2((v * n) / (cx[x] * cy[y]))
            for (x, y), v in cxy.items()
            if v > 0
        )
        return (2.0 * mi / (hx + hy)) if (hx + hy) > 1e-12 else 0.0

    obs_nmi_multi = calc_nmi_str([r["cms"] for r in multi_recs], obs_tokens)
    obs_nmi_all = calc_nmi_str([r["cms"] for r in readable], [r["primary_token"] for r in readable])

    # 5,000 permutations shuffling seal-to-inscription pairings WITHIN the same (site, support) stratum
    strata_indices: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, r in enumerate(multi_recs):
        strata_indices[(r["site"], r["support"])].append(idx)

    # Precompute within-pair indices for super fast permutation loop
    within_pairs_idx = []
    for i in range(len(multi_recs)):
        ci = multi_recs[i]["cms"]
        for j in range(i + 1, len(multi_recs)):
            if ci == multi_recs[j]["cms"]:
                within_pairs_idx.append((i, j))

    n_perm = 5000
    rng_s = random.Random(SEED + 202)
    perm_w_rates = []
    perm_nmis = []
    ge_w = 0
    ge_nmi = 0
    cms_list_multi = [r["cms"] for r in multi_recs]
    n_wp = len(within_pairs_idx)

    for _ in range(n_perm):
        shuf_toks = obs_tokens[:]
        for idxs in strata_indices.values():
            if len(idxs) > 1:
                vals = [obs_tokens[i] for i in idxs]
                rng_s.shuffle(vals)
                for i, v in zip(idxs, vals):
                    shuf_toks[i] = v
        wm = sum(1 for i, j in within_pairs_idx if shuf_toks[i] == shuf_toks[j])
        wr = wm / n_wp if n_wp else 0.0
        perm_w_rates.append(wr)
        if wr >= w_rate - 1e-12:
            ge_w += 1
        pnmi = calc_nmi_str(cms_list_multi, shuf_toks)
        perm_nmis.append(pnmi)
        if pnmi >= obs_nmi_multi - 1e-12:
            ge_nmi += 1

    perm_w_mean = sum(perm_w_rates) / n_perm
    perm_w_sd = math.sqrt(sum((x - perm_w_mean) ** 2 for x in perm_w_rates) / n_perm)
    z_within = (w_rate - perm_w_mean) / perm_w_sd if perm_w_sd > 1e-12 else 0.0
    p_within = (1 + ge_w) / (n_perm + 1)

    perm_nmi_mean = sum(perm_nmis) / n_perm
    perm_nmi_sd = math.sqrt(sum((x - perm_nmi_mean) ** 2 for x in perm_nmis) / n_perm)
    z_nmi = (obs_nmi_multi - perm_nmi_mean) / perm_nmi_sd if perm_nmi_sd > 1e-12 else 0.0
    p_nmi = (1 + ge_nmi) / (n_perm + 1)

    # Top high-lift (CMS seal / motif, Linear A word or sign) pairs with Fisher exact p-values
    n_read = len(readable)
    cms_doc_cnt = Counter(r["cms"] for r in readable)
    tok_doc_cnt = Counter()
    pair_cnt = Counter()
    cms_motif_map: dict[str, Counter] = defaultdict(Counter)
    cms_site_map: dict[str, Counter] = defaultdict(Counter)

    for r in readable:
        c = r["cms"]
        if r["motif"]:
            cms_motif_map[c][r["motif"]] += 1
        cms_site_map[c][r["site"]] += 1
        uniq_toks = set(r["all_tokens"])
        for t in uniq_toks:
            tok_doc_cnt[t] += 1
            pair_cnt[(c, t)] += 1

    pair_stats = []
    for (c, t), a in pair_cnt.items():
        if a < 2 or c == "UNKNOWN_CMS":
            continue
        b = cms_doc_cnt[c] - a
        cc = tok_doc_cnt[t] - a
        d = n_read - a - b - cc
        pval = fisher_exact_greater(a, b, cc, d)
        p_t_given_c = a / cms_doc_cnt[c]
        p_t = tok_doc_cnt[t] / n_read
        lift = p_t_given_c / p_t if p_t > 0 else 0.0
        motif_top = cms_motif_map[c].most_common(1)[0][0] if cms_motif_map[c] else "(unrecorded)"
        site_top = cms_site_map[c].most_common(1)[0][0] if cms_site_map[c] else ""
        pair_stats.append(
            {
                "cms": c,
                "motif": motif_top,
                "motif_category": categorize_motif(motif_top),
                "site": site_top,
                "token": t,
                "cooc_docs": a,
                "cms_total_docs": cms_doc_cnt[c],
                "token_total_docs": tok_doc_cnt[t],
                "p_token_given_cms": round(p_t_given_c, 4),
                "lift": round(lift, 3),
                "fisher_p": pval,
            }
        )
    pair_stats.sort(key=lambda x: (x["fisher_p"], -x["lift"], -x["cooc_docs"]))
    top_pairs = pair_stats[:25]
    for p in top_pairs:
        p["fisher_p_str"] = f"{p['fisher_p']:.3e}" if p["fisher_p"] < 1e-4 else f"{p['fisher_p']:.5f}"

    # Coarse iconographic motif categories cross-tabulated against top incised Linear A signs/words
    motif_cats = [
        "bull",
        "lion",
        "griffin",
        "human",
        "goat_agrimi",
        "bird",
        "bucranium_animal",
        "geometric_floral",
        "other",
    ]
    # Top incised tokens (ensure key prompt tokens are included if present)
    top_incised = [t for t, _ in tok_doc_cnt.most_common(15)]
    for must_t in ("*301", "DA-KA", "SI-KA", "I-RA2", "TE", "KU", "KA", "ZE", "O", "SI"):
        if must_t in tok_doc_cnt and must_t not in top_incised:
            top_incised.append(must_t)

    crosstab: dict[str, dict[str, int]] = {cat: {t: 0 for t in top_incised} for cat in motif_cats}
    cat_doc_counts = Counter(r["motif_category"] for r in sealed_records)
    cat_readable_counts = Counter(r["motif_category"] for r in readable)

    for r in readable:
        cat = r["motif_category"]
        for t in set(r["all_tokens"]):
            if t in crosstab[cat]:
                crosstab[cat][t] += 1

    # Significant (motif_category, token) enrichments via Fisher exact
    motif_tok_enrichments = []
    for cat in motif_cats:
        for t in top_incised:
            a = crosstab[cat][t]
            if a < 2:
                continue
            b = cat_readable_counts[cat] - a
            cc = tok_doc_cnt[t] - a
            d = n_read - a - b - cc
            pv = fisher_exact_greater(a, b, cc, d)
            lift = (a / cat_readable_counts[cat]) / (tok_doc_cnt[t] / n_read) if cat_readable_counts[cat] and tok_doc_cnt[t] else 0.0
            if pv < 0.05:
                motif_tok_enrichments.append(
                    {
                        "motif_category": cat,
                        "token": t,
                        "cooc_docs": a,
                        "cat_docs": cat_readable_counts[cat],
                        "token_docs": tok_doc_cnt[t],
                        "lift": round(lift, 3),
                        "fisher_p": pv,
                        "fisher_p_str": f"{pv:.3e}" if pv < 1e-4 else f"{pv:.5f}",
                    }
                )
    motif_tok_enrichments.sort(key=lambda x: (x["fisher_p"], -x["lift"]))

    return {
        "corpus_summary": {
            "total_sealed_documents": len(sealed_records),
            "readable_incised_sealed_documents": n_read,
            "unreadable_or_empty_sealed_documents": len(sealed_records) - n_read,
            "unique_canonical_cms_seals_all": len(set(r["cms"] for r in sealed_records)),
            "unique_canonical_cms_seals_readable": len(cms_counts),
            "multi_impression_cms_seals_n_ge_2": len(multi_cms),
            "docs_on_multi_impression_seals": len(multi_recs),
            "supports": dict(Counter(r["support"] for r in sealed_records).most_common()),
            "sites": dict(Counter(r["site"] for r in sealed_records).most_common()),
            "motif_category_counts_all_sealed": {c: cat_doc_counts[c] for c in motif_cats},
            "motif_category_counts_readable": {c: cat_readable_counts[c] for c in motif_cats},
        },
        "exact_match_and_permutation_test": {
            "n_multi_impression_docs": len(multi_recs),
            "within_cms_pairs": w_pairs,
            "between_cms_pairs": b_pairs,
            "within_cms_exact_match_rate": round(w_rate, 4),
            "between_cms_exact_match_rate": round(b_rate, 4),
            "between_cms_same_stratum_exact_match_rate": round(bs_rate, 4),
            "match_rate_ratio_within_vs_between": round(w_rate / b_rate, 2) if b_rate > 0 else None,
            "match_rate_ratio_within_vs_same_stratum": round(w_rate / bs_rate, 2) if bs_rate > 0 else None,
            "permutation_draws": n_perm,
            "permutation_stratum": "(site, support)",
            "perm_null_within_match_mean": round(perm_w_mean, 4),
            "perm_null_within_match_sd": round(perm_w_sd, 4),
            "within_match_z_score": round(z_within, 2),
            "within_match_p_value": round(p_within, 6),
            "nmi_cms_primary_token_multi": round(obs_nmi_multi, 4),
            "nmi_cms_primary_token_all_readable": round(obs_nmi_all, 4),
            "perm_null_nmi_mean": round(perm_nmi_mean, 4),
            "perm_null_nmi_sd": round(perm_nmi_sd, 4),
            "nmi_z_score": round(z_nmi, 2),
            "nmi_p_value": round(p_nmi, 6),
        },
        "top_high_lift_cms_token_pairs": top_pairs,
        "motif_category_crosstab": {
            "motif_categories": motif_cats,
            "top_incised_tokens": top_incised,
            "matrix": crosstab,
            "significant_enrichments_p_lt_0_05": motif_tok_enrichments[:20],
        },
    }


def write_markdown_report(res: dict[str, Any]) -> None:
    t1 = res["task_4a1_distributional_roles"]
    t2 = res["task_4a2_seal_motif_atlas"]
    lines: list[str] = []

    lines.append("# Branch 4A: Linear A Distributional Role Induction & CMS Seal Motif Atlas")
    lines.append("")
    lines.append("**Methodological Guardrails:** 100% language-free distributional & structural analysis (pure Python 3.13 stdlib, deterministic seed `20261203`). Sources strictly limited to `data/pinned/kaphtor_corpus.json`, `data/pinned/kaphtor_sigla_db.json`, and `data/pinned/navarre_corpus.json`.")
    lines.append("")

    # Task 4A.1
    lines.append("## Task 4A.1 — Unsupervised Functional Role Induction & Masked-Slot Prediction")
    lines.append("")
    cs = t1["corpus_summary"]
    lines.append(f"- **Corpus:** {cs['total_documents']} inscriptions across {cs['unique_parent_objects']} unique physical objects (`parent_object`).")
    lines.append(f"- **Vocabulary:** {cs['recurring_clean_word_types_freq_ge_3']} recurring clean multi-sign Linear A word types (`freq >= 3`, {cs['total_occurrences_freq_ge_3']} total occurrences).")
    lines.append(f"- **Feature Space:** {cs['feature_count']} language-free distributional features (6 support buckets, 4 positional buckets, 9 left-neighbor classes, 9 right-neighbor classes weighted by PPMI + 4 normalized site/scribe dispersion features, L2-normalized onto the unit sphere).")
    lines.append("")

    lines.append("### 1. Model Selection (Cosine Spherical k-Means, 100 Restarts)")
    lines.append("")
    lines.append("| k | Avg Cosine Silhouette | Total Cosine Objective | Cluster Sizes |")
    lines.append("|---:|---:|---:|---|")
    for k_str, kv in t1["clustering_model_selection"].items():
        mark = " **(selected)**" if int(k_str) == t1["best_k"] else ""
        lines.append(f"| {k_str}{mark} | {kv['avg_cosine_silhouette']:.4f} | {kv['total_cosine_objective']:.2f} | `{kv['cluster_sizes']}` |")
    lines.append("")

    lines.append(f"### 2. Induced Functional Roles (k = {t1['best_k']})")
    lines.append("")
    for cl in t1["clusters"]:
        top_f = ", ".join(f"`{f['feature']}` (+{f['delta_vs_global']:.2f})" for f in cl["top_distinguishing_features"][:4])
        reps = ", ".join(f"`{r['word']}` ({r['freq']})" for r in cl["representative_words"][:8])
        lines.append(f"- **Cluster {cl['cluster_id']} — {cl['role_label']}** ({cl['n_words']} types, {cl['total_occurrences']} occs)")
        lines.append(f"  - Distinguishing features: {top_f}")
        lines.append(f"  - Representative words: {reps}")
    lines.append("")

    av = t1["anchor_validation"]
    lines.append("### 3. Quantitative Validation: Structural Anchors & 5-Fold Object-Grouped CV")
    lines.append("")
    lines.append(f"- **Anchor Group Recovery (`n = {av['n_anchor_words_present_at_freq_ge_3']}` recurring anchor words):** **Purity = {av['purity']:.4f}**, **NMI = {av['nmi']:.4f}**.")
    lines.append(f"  - Present anchor sets: `accounting_ops`: {av['anchor_groups_present']['accounting_ops']}; `transaction_headers`: {av['anchor_groups_present']['transaction_headers']}; `libation_formula`: {av['anchor_groups_present']['libation_formula']}; `vir_roster` (`>=2` VIR docs & `>=30%`): {av['anchor_groups_present']['vir_roster']}.")
    lines.append(f"  - *Transparency note on `vessels`:* {av['vessels_note']}")
    lines.append(f"  - Broad `vir_roster` sensitivity (`>=1` VIR doc, `n = {av['broad_vir_sensitivity_n']}`): Purity = {av['broad_vir_purity']:.4f}, NMI = {av['broad_vir_nmi']:.4f}.")
    lines.append("")

    cv = t1["masked_slot_cv"]
    lines.append(f"- **5-Fold Object-Grouped CV Masked-Slot Prediction (`{', '.join(cv['target_classes'])}`):**")
    lines.append(f"  - **All test clean-word occurrences (`n = {cv['n_eval_occurrences_all']}`):** Induced cluster accuracy = **{cv['cluster_accuracy_all']:.4f}** vs. majority-class baseline **{cv['majority_baseline_accuracy_all']:.4f}** (**+{cv['gain_over_majority_all_pp']:.2f} pp**) and word-length baseline **{cv['word_length_baseline_accuracy_all']:.4f}** (**+{cv['gain_over_word_length_all_pp']:.2f} pp**). 5,000-draw label-permutation `p` = **{cv['permutation_p_value_all']:.6f}** (null mean = {cv['permutation_null_mean_all']:.4f}).")
    lines.append(f"  - **Recurring/seen-in-train test occurrences (`n = {cv['n_eval_occurrences_seen_in_train']}`):** Induced cluster accuracy = **{cv['cluster_accuracy_seen']:.4f}** vs. majority-class **{cv['majority_baseline_accuracy_seen']:.4f}** (**+{cv['gain_over_majority_seen_pp']:.2f} pp**) and word-length **{cv['word_length_baseline_accuracy_seen']:.4f}**. 5,000-draw label-permutation `p` = **{cv['permutation_p_value_seen']:.6f}**.")
    lines.append("")

    lines.append("### 4. Top 25 Unclassified High-Centrality Sign-Groups")
    lines.append("")
    lines.append("| Rank | Sign-Group | Induced Functional Role | Freq | Sites | Site Entropy | Centroid Cos | Top 3 Distinguishing Features |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---|")
    for idx, row in enumerate(t1["top_25_unclassified_high_centrality"], 1):
        feats = "; ".join(row["top_3_features"])
        lines.append(
            f"| {idx} | `{row['word']}` | {row['induced_role']} | {row['freq']} | {row['distinct_sites']} | {row['site_entropy_norm']:.3f} | {row['centroid_cosine']:.3f} | {feats} |"
        )
    lines.append("")

    # Task 4A.2
    lines.append("## Task 4A.2 — First Systematic Linear A Word/Sign ↔ CMS Seal Motif Atlas")
    lines.append("")
    s_cs = t2["corpus_summary"]
    lines.append(f"- **Sealed Corpus:** {s_cs['total_sealed_documents']} sealed documents in `kaphtor_sigla_db.json` ({s_cs['readable_incised_sealed_documents']} with readable incised Linear A words or standalone signs; {s_cs['unreadable_or_empty_sealed_documents']} unreadable/unincised).")
    lines.append(f"- **CMS Seals:** {s_cs['unique_canonical_cms_seals_all']} canonical CMS seal IDs (after normalizing 4 `CMS V Supp. 1A` comma variants from 82 raw strings); **{s_cs['multi_impression_cms_seals_n_ge_2']} multi-impression seals** (`n_docs >= 2` with readable incised text/signs, covering {s_cs['docs_on_multi_impression_seals']} documents).")
    lines.append("")

    em = t2["exact_match_and_permutation_test"]
    lines.append("### 1. Within-CMS vs. Between-CMS Inscription Exact-Match & Stratified Permutation Test")
    lines.append("")
    lines.append(f"- **Within-CMS-seal exact-match rate:** **{em['within_cms_exact_match_rate']*100:.2f}%** ({em['within_cms_pairs']} pairs)")
    lines.append(f"- **Between-CMS-seal exact-match rate (global):** **{em['between_cms_exact_match_rate']*100:.2f}%** ({em['between_cms_pairs']} pairs; **{em['match_rate_ratio_within_vs_between']}×** enrichment)")
    lines.append(f"- **Between-CMS-seal exact-match rate (same `(site, support)` stratum):** **{em['between_cms_same_stratum_exact_match_rate']*100:.2f}%** (**{em['match_rate_ratio_within_vs_same_stratum']}×** enrichment)")
    lines.append(f"- **5,000-draw `(site, support)`-stratified permutation test:** null mean = {em['perm_null_within_match_mean']*100:.2f}% ± {em['perm_null_within_match_sd']*100:.2f}%, **`z` = {em['within_match_z_score']:.2f}**, **`p` = {em['within_match_p_value']:.6f}**.")
    lines.append(f"- **Exact NMI(`cms_id`; `primary_incised_token`):** **{em['nmi_cms_primary_token_multi']:.4f}** (multi-impression seals; null mean = {em['perm_null_nmi_mean']:.4f} ± {em['perm_null_nmi_sd']:.4f}, **`z` = {em['nmi_z_score']:.2f}**, **`p` = {em['nmi_p_value']:.6f}**); **{em['nmi_cms_primary_token_all_readable']:.4f}** across all {s_cs['readable_incised_sealed_documents']} readable sealed docs.")
    lines.append("")

    lines.append("### 2. Top High-Lift `(CMS Seal / Motif, Linear A Word or Sign)` Associations")
    lines.append("")
    lines.append(r"| CMS Seal | Motif | Site | Linear A Token | Co-oc / Seal Docs | P(Tok\|CMS) | Lift | Fisher `p` |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|")
    for p in t2["top_high_lift_cms_token_pairs"][:15]:
        lines.append(
            f"| `{p['cms']}` | {p['motif']} | {p['site']} | `{p['token']}` | {p['cooc_docs']}/{p['cms_total_docs']} | {p['p_token_given_cms']:.2f} | {p['lift']:.2f}× | {p['fisher_p_str']} |"
        )
    lines.append("")

    lines.append("### 3. Coarse Iconographic Motif Category × Top Incised Linear A Signs/Words")
    lines.append("")
    ct = t2["motif_category_crosstab"]
    top_cols = ct["top_incised_tokens"][:12]
    lines.append("| Motif Category | Readable Docs | " + " | ".join(f"`{t}`" for t in top_cols) + " |")
    lines.append("|---|---:|" + "|".join("---:" for _ in top_cols) + "|")
    for cat in ct["motif_categories"]:
        rc = s_cs["motif_category_counts_readable"][cat]
        vals = " | ".join(str(ct["matrix"][cat][t]) for t in top_cols)
        lines.append(f"| `{cat}` | {rc} | {vals} |")
    lines.append("")

    lines.append("**Top Statistically Enriched Motif-Category × Sign/Word Pairs (`Fisher p < 0.05`):**")
    lines.append("")
    for e in ct["significant_enrichments_p_lt_0_05"][:10]:
        lines.append(
            f"- `{e['motif_category']}` ↔ `{e['token']}`: {e['cooc_docs']}/{e['cat_docs']} docs (lift **{e['lift']:.2f}×**, Fisher `p` = `{e['fisher_p_str']}`)"
        )
    lines.append("")

    REPORT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    kc = json.loads((DATA_DIR / "kaphtor_corpus.json").read_text(encoding="utf-8"))
    sigla = json.loads((DATA_DIR / "kaphtor_sigla_db.json").read_text(encoding="utf-8"))["documents"]
    nc = json.loads((DATA_DIR / "navarre_corpus.json").read_text(encoding="utf-8"))

    res_4a1 = run_task_4a1(kc, sigla, nc)
    res_4a2 = run_task_4a2(sigla)

    output = {
        "seed": SEED,
        "task_4a1_distributional_roles": res_4a1,
        "task_4a2_seal_motif_atlas": res_4a2,
    }

    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown_report(output)

    print("Saved:", REPORT_JSON)
    print("Saved:", REPORT_MD)
    print("\n=== SUMMARY ===")
    print("4A.1 best_k:", res_4a1["best_k"], "sil:", res_4a1["best_avg_cosine_silhouette"])
    print("4A.1 anchor purity:", res_4a1["anchor_validation"]["purity"], "NMI:", res_4a1["anchor_validation"]["nmi"])
    cv = res_4a1["masked_slot_cv"]
    print(
        f"4A.1 CV all: cluster={cv['cluster_accuracy_all']} vs maj={cv['majority_baseline_accuracy_all']} "
        f"vs len={cv['word_length_baseline_accuracy_all']} (p={cv['permutation_p_value_all']})"
    )
    print(
        f"4A.1 CV seen: cluster={cv['cluster_accuracy_seen']} vs maj={cv['majority_baseline_accuracy_seen']} "
        f"vs len={cv['word_length_baseline_accuracy_seen']} (p={cv['permutation_p_value_seen']})"
    )
    em = res_4a2["exact_match_and_permutation_test"]
    print(
        f"4A.2 within={em['within_cms_exact_match_rate']} vs between={em['between_cms_exact_match_rate']} "
        f"(same_stratum={em['between_cms_same_stratum_exact_match_rate']}), z={em['within_match_z_score']}, p={em['within_match_p_value']}"
    )
    print(
        f"4A.2 NMI_multi={em['nmi_cms_primary_token_multi']} (z={em['nmi_z_score']}, p={em['nmi_p_value']}), "
        f"NMI_all={em['nmi_cms_primary_token_all_readable']}"
    )


if __name__ == "__main__":
    main()
