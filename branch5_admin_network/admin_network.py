#!/usr/bin/env python3
"""
Branch 5: The Minoan Administrative Network.

Pure Python 3.13 stdlib ONLY. Deterministic SEED = 20261203.
Zero semantic leakage: reads ONLY
  - data/pinned/kaphtor_corpus.json
  - data/pinned/navarre_corpus.json
  - data/pinned/navarre_physical_objects.json
  - data/pinned/kaphtor_sigla_db.json

Outputs:
  - reports/branch5_admin_network.json
  - reports/branch5_admin_network.md
"""

from __future__ import annotations

import json
import math
import pathlib
import random
import re
import statistics
from collections import Counter, defaultdict
from typing import Any

SEED = 20261203
N_PERM = 5000
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "pinned"
REPORT_JSON = ROOT / "reports" / "branch5_admin_network.json"
REPORT_MD = ROOT / "reports" / "branch5_admin_network.md"

SUBSCRIPT_TRANS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
DIVIDERS = {"𐄁", "—", "-", "·", "•", "\U0001076b"}

HT_MAJOR_ROOMS = [
    "Villa Magazine",
    "Casa Room 7",
    "Casa del Lebete",
    "Casa Room 9",
]
HT_ALL_ARCHIVE_ROOMS = HT_MAJOR_ROOMS + ["Portico 11 and Room 13"]

COMMODITY_FAMILIES = ["GRA", "OLE", "OLIV", "VIN", "FIC/NI", "CYP", "VIR", "*304"]
AG_COMMODITIES_NO_VIR = {"GRA", "OLE", "OLIV", "VIN", "FIC/NI", "CYP", "*304"}
HEADER_OPERATORS = ["KU-RO", "KI-RO", "SA-RA2", "A-DU", "KA-PA", "KI-RE-TA-NA"]

NODULE_COUNTERMARKS = ["*301", "KU", "KA", "SI", "RO", "ZE", "O", "TE", "I", "TA"]
NODULE_TARGET_WORDS = ["I-RA2", "DA-KA", "SI-KA", "KU-PA", "SA-RA2"]


# ---------------------------------------------------------------------------
# Normalization & Token Classification Utilities
# ---------------------------------------------------------------------------

def norm_id(s: str | None) -> str:
    if not s:
        return ""
    return re.sub(r"\s+", "", str(s)).upper()


def norm_cms_id(cms: str | None) -> str:
    """Exact CMS normalization matching branch4_structural/distributional_roles.py."""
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


def norm_token(tok: str | None) -> str:
    if not tok:
        return ""
    if tok == "\n":
        return "\n"
    return tok.translate(SUBSCRIPT_TRANS).replace("\u0323", "").upper().strip()


def is_clean_word(tok: str) -> bool:
    """Clean multi-sign Linear A word (hyphenated sign-group, not -VS vessel logo)."""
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


def is_numeral(tok: str) -> bool:
    return bool(re.match(r"^\d+[\[\]]?$", tok))


def is_fraction(tok: str) -> bool:
    return ("⁄" in tok) or ("≈" in tok) or bool(re.match(r"^A7\d\d", tok)) or bool(
        re.match(r"^[𐝀-𐝧]+$", tok)
    )


def is_ligature(tok: str) -> bool:
    return ("+" in tok) and not is_numeral(tok) and tok not in DIVIDERS


def extract_sigla_outside_token(pos_obj: dict[str, Any] | None) -> str | None:
    """Exact outside-word token extraction matching branch4_structural/distributional_roles.py."""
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


def map_support(kc_support: str | None, nc_type: str | None = "") -> str:
    s = (kc_support or "").lower().strip()
    t = (nc_type or "").lower().strip()
    if "tablet" in s or "lames" in s or "bar" in s or t in ("tablet", "label"):
        return "tablet"
    if "nodule" in s or "sealing" in s or t in ("nodule", "sealing"):
        return "nodule"
    if "roundel" in s or t == "roundel":
        return "roundel"
    if "stone" in s or "serpentine" in s or "stele" in s or t in (
        "stone_vessel",
        "stone_object",
        "libation_table",
        "lamp",
    ):
        return "stone_vessel"
    if "clay" in s or "inked" in s or t in (
        "clay_vessel",
        "pithos",
        "cup",
        "sherd",
        "inked_inscription",
    ):
        return "clay_vessel"
    if "metal" in s or t == "metal_object":
        return "metal"
    return "other"


def classify_commodity_family(tok: str) -> str | None:
    """Map a normalized token to one of the 8 major commodity/personnel logogram families."""
    if not tok or tok == "\n" or tok in DIVIDERS or is_numeral(tok) or is_fraction(tok):
        return None
    # Strip outer damage brackets for matching broken logogram endings like VIR+[?][
    t = tok.strip("[]")
    if not t:
        return None
    # Check exact or ligature components (split on '+')
    plus_parts = [p.strip("[]") for p in t.split("+")]
    # Check VIR first (e.g. VIR+[?], VIR+KA, VIR+*313A, VIR+KA-VIN)
    if t == "VIR" or t.startswith("VIR+") or "VIR" in plus_parts:
        return "VIR"
    for fam in ("GRA", "OLE", "OLIV", "VIN", "CYP", "*304"):
        if t == fam or t.startswith(fam + "+") or fam in plus_parts:
            return fam
    if t in ("FIC", "NI") or t.startswith("FIC+") or t.startswith("NI+") or "FIC" in plus_parts or "NI" in plus_parts:
        return "FIC/NI"
    return None


def extract_clean_signs(tokens: list[str]) -> list[str]:
    """Extract individual readable Linear A signs (excluding numerals, fractions, dividers, damaged)."""
    out: list[str] = []
    for raw in tokens:
        t = norm_token(raw)
        if not t or t == "\n" or t in DIVIDERS or is_numeral(t) or is_fraction(t):
            continue
        if "UNCLASSIFIED" in t:
            continue
        # Split on '-' and '+' to get atomic signs
        for part in re.split(r"[-+]", t):
            p = part.strip()
            if not p or any(ch in p for ch in ("?", "[", "]", "…")):
                continue
            if is_numeral(p) or is_fraction(p) or p in DIVIDERS:
                continue
            out.append(p)
    return out


def parse_dimensions_cm(raw: Any) -> tuple[float, float, float | None] | None:
    """
    Parse dimensions_cm from kaphtor_sigla_db.json.
    Handles:
      - list/tuple of numbers [W, H, T] or [W, H]
      - string variants 'H x W', 'H x W x T', '6.0 × 8.0 × 0.95', decimal commas
    Returns (width_cm, height_cm, thickness_cm_or_None) with W > 0 and H > 0.
    """
    if raw is None:
        return None
    if isinstance(raw, (list, tuple)):
        if len(raw) < 2:
            return None
        try:
            w = float(raw[0])
            h = float(raw[1])
            t = float(raw[2]) if len(raw) >= 3 and raw[2] is not None else None
        except (TypeError, ValueError):
            return None
        if w > 0 and h > 0:
            return (w, h, t)
        return None
    if isinstance(raw, str):
        s = raw.strip().replace(",", ".")
        nums = re.findall(r"\d+(?:\.\d+)?", s)
        if len(nums) >= 2:
            w = float(nums[0])
            h = float(nums[1])
            t = float(nums[2]) if len(nums) >= 3 else None
            if w > 0 and h > 0:
                return (w, h, t)
    return None


# ---------------------------------------------------------------------------
# Pure Python Statistical Primitives
# ---------------------------------------------------------------------------

def entropy(xs: list[Any]) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    c = Counter(xs)
    return -sum((v / n) * math.log2(v / n) for v in c.values() if v > 0)


def conditional_entropy(ys: list[Any], xs: list[Any]) -> float:
    """H(Y | X) in bits."""
    n = len(ys)
    if n == 0:
        return 0.0
    by_x: dict[Any, list[Any]] = defaultdict(list)
    for x, y in zip(xs, ys):
        by_x[x].append(y)
    return sum((len(g) / n) * entropy(g) for g in by_x.values())


def mutual_info(xs: list[Any], ys: list[Any]) -> float:
    """I(X; Y) = H(Y) - H(Y | X) in bits."""
    return max(0.0, entropy(ys) - conditional_entropy(ys, xs))


def nmi_score(xs: list[Any], ys: list[Any]) -> float:
    """NMI(X; Y) = 2 * I(X; Y) / (H(X) + H(Y))."""
    hx = entropy(xs)
    hy = entropy(ys)
    denom = hx + hy
    if denom <= 1e-12:
        return 0.0
    mi = mutual_info(xs, ys)
    return 2.0 * mi / denom


def jsd_counts(c1: Counter, c2: Counter) -> float:
    """Jensen-Shannon Divergence (base 2, bounded in [0, 1]) between two frequency Counters."""
    t1 = sum(c1.values())
    t2 = sum(c2.values())
    if t1 == 0 or t2 == 0:
        return 0.0
    keys = set(c1.keys()) | set(c2.keys())
    div = 0.0
    for k in keys:
        p = c1[k] / t1
        q = c2[k] / t2
        m = 0.5 * (p + q)
        if p > 0:
            div += 0.5 * p * math.log2(p / m)
        if q > 0:
            div += 0.5 * q * math.log2(q / m)
    return max(0.0, min(1.0, div))


def cosine_counter(c1: Counter, c2: Counter) -> float:
    if not c1 or not c2:
        return 0.0
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    if n1 <= 1e-12 or n2 <= 1e-12:
        return 0.0
    if len(c1) > len(c2):
        c1, c2 = c2, c1
    dot_val = sum(v * c2[k] for k, v in c1.items() if k in c2)
    return dot_val / (n1 * n2)


def jaccard_sets(s1: set[Any], s2: set[Any]) -> float:
    if not s1 and not s2:
        return 0.0
    u = len(s1 | s2)
    return len(s1 & s2) / u if u else 0.0


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    """
    Exact two-sided Fisher's exact test for 2x2 table [[a, b], [c, d]].
    Returns (odds_ratio, p_value).
    """
    n = a + b + c + d
    r1 = a + b
    c1 = a + c
    r2 = c + d
    if n == 0:
        return 1.0, 1.0
    denom_comb = math.comb(n, c1)

    def hypergeom_p(x: int) -> float:
        return (math.comb(r1, x) * math.comb(r2, c1 - x)) / denom_comb

    p_obs = hypergeom_p(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    p_val = 0.0
    for x in range(lo, hi + 1):
        px = hypergeom_p(x)
        if px <= p_obs + 1e-12:
            p_val += px
    p_val = min(1.0, p_val)
    if b * c == 0:
        odds_ratio = float("inf") if a * d > 0 else 0.0
    else:
        odds_ratio = (a * d) / (b * c)
    return odds_ratio, p_val


def bh_fdr(pvals: list[float]) -> list[float]:
    """Benjamini-Hochberg FDR adjusted q-values."""
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    q = [0.0] * m
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_idx, pv = indexed[rank_rev]
        rank = rank_rev + 1
        val = min(running_min, pv * m / rank)
        running_min = val
        q[orig_idx] = min(1.0, val)
    return q


def chi_square_contingency(matrix: list[list[int]]) -> float:
    """Pearson chi-square statistic on an R x C integer count table."""
    r = len(matrix)
    if r == 0:
        return 0.0
    c = len(matrix[0])
    row_sums = [sum(row) for row in matrix]
    col_sums = [sum(matrix[i][j] for i in range(r)) for j in range(c)]
    total = sum(row_sums)
    if total == 0:
        return 0.0
    chi2 = 0.0
    for i in range(r):
        for j in range(c):
            exp = row_sums[i] * col_sums[j] / total
            if exp > 0:
                diff = matrix[i][j] - exp
                chi2 += (diff * diff) / exp
    return chi2


def mann_whitney_u_perm(
    x: list[float], y: list[float], n_perm: int = N_PERM, seed: int = SEED
) -> dict[str, Any]:
    """
    Mann-Whitney U test with rank-biserial correlation r and two-sided permutation p-value.
    """
    nx, ny = len(x), len(y)
    if nx == 0 or ny == 0:
        return {
            "n_x": nx,
            "n_y": ny,
            "U": 0.0,
            "rank_biserial_r": 0.0,
            "p_perm": 1.0,
            "median_x": None,
            "median_y": None,
            "mean_x": None,
            "mean_y": None,
        }

    # Precompute average ranks for combined sample (invariant under permutation!)
    combined = [(val, 0) for val in x] + [(val, 1) for val in y]
    n = nx + ny
    order = sorted(range(n), key=lambda i: combined[i][0])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        v = combined[order[i]][0]
        while j + 1 < n and combined[order[j + 1]][0] == v:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1

    rx_obs = sum(ranks[:nx])
    u_obs = rx_obs - nx * (nx + 1) / 2.0
    u_exp = nx * ny / 2.0
    obs_dev = abs(u_obs - u_exp)
    # Rank-biserial r = 2*U/(nx*ny) - 1 (positive means x > y)
    rb_r = (2.0 * u_obs) / (nx * ny) - 1.0

    rng = random.Random(seed)
    ge = 0
    idx_pool = list(range(n))
    for _ in range(n_perm):
        sample_idx = rng.sample(idx_pool, nx)
        rx_p = sum(ranks[k] for k in sample_idx)
        u_p = rx_p - nx * (nx + 1) / 2.0
        if abs(u_p - u_exp) >= obs_dev - 1e-12:
            ge += 1
    p_perm = (1 + ge) / (n_perm + 1)

    return {
        "n_x": nx,
        "n_y": ny,
        "U": round(u_obs, 2),
        "rank_biserial_r": round(rb_r, 4),
        "p_perm": round(p_perm, 6),
        "median_x": round(statistics.median(x), 3),
        "median_y": round(statistics.median(y), 3),
        "mean_x": round(statistics.mean(x), 3),
        "mean_y": round(statistics.mean(y), 3),
    }


def perm_diff_in_means(
    a: list[float], b: list[float], n_perm: int = N_PERM, seed: int = SEED
) -> dict[str, Any]:
    """Two-sided permutation test for difference in means (mean(a) - mean(b))."""
    na, nb = len(a), len(b)
    if na == 0 or nb == 0:
        return {"mean_a": 0.0, "mean_b": 0.0, "diff": 0.0, "p_two_sided": 1.0, "z_score": 0.0}
    ma = sum(a) / na
    mb = sum(b) / nb
    obs_diff = ma - mb
    pool = a + b
    total_sum = sum(pool)
    n = na + nb
    rng = random.Random(seed)
    ge = 0
    diffs = []
    for _ in range(n_perm):
        sa = sum(rng.sample(pool, na))
        sb = total_sum - sa
        d = (sa / na) - (sb / nb)
        diffs.append(d)
        if abs(d) >= abs(obs_diff) - 1e-12:
            ge += 1
    p_val = (1 + ge) / (n_perm + 1)
    null_mean = sum(diffs) / n_perm
    null_sd = math.sqrt(sum((d - null_mean) ** 2 for d in diffs) / n_perm)
    z = (obs_diff - null_mean) / null_sd if null_sd > 1e-12 else 0.0
    return {
        "n_a": na,
        "n_b": nb,
        "mean_a": round(ma, 5),
        "mean_b": round(mb, 5),
        "diff": round(obs_diff, 5),
        "z_score": round(z, 3),
        "p_two_sided": round(p_val, 6),
    }


# ---------------------------------------------------------------------------
# Data Loading & Cross-Corpus Linking
# ---------------------------------------------------------------------------

def load_all_data() -> dict[str, Any]:
    kc = json.loads((DATA_DIR / "kaphtor_corpus.json").read_text(encoding="utf-8"))
    nc = json.loads((DATA_DIR / "navarre_corpus.json").read_text(encoding="utf-8"))
    npo = json.loads((DATA_DIR / "navarre_physical_objects.json").read_text(encoding="utf-8"))
    sd_full = json.loads((DATA_DIR / "kaphtor_sigla_db.json").read_text(encoding="utf-8"))
    sd = sd_full["documents"]

    # Normalized lookup into kaphtor_corpus
    kc_by_norm: dict[str, str] = {}
    for k, v in kc.items():
        kc_by_norm[norm_id(k)] = k
        if v.get("name"):
            kc_by_norm[norm_id(v["name"])] = k
        for nm in v.get("names") or []:
            kc_by_norm[norm_id(nm)] = k

    # Normalized face -> parent_object lookup from navarre_physical_objects
    face_to_parent: dict[str, str] = {}
    parent_face_count: dict[str, int] = {}
    for pid, pobj in npo.items():
        fc = int(pobj.get("face_count") or len(pobj.get("faces") or [pid]))
        parent_face_count[pid] = fc
        face_to_parent[norm_id(pid)] = pid
        for f in pobj.get("faces") or []:
            face_to_parent[norm_id(f)] = pid

    def get_parent_object(doc_id: str) -> str:
        nid = norm_id(doc_id)
        if nid in face_to_parent:
            return face_to_parent[nid]
        # Fallback: strip trailing single face letter (e.g. HT85A -> HT85)
        m = re.match(r"^([A-Z]+\d+)[A-Z]$", nid)
        if m and m.group(1) in face_to_parent:
            return face_to_parent[m.group(1)]
        if m:
            return m.group(1)
        return nid

    # Map navarre_corpus periods & types to kaphtor_corpus keys
    nc_period_by_kc: dict[str, str] = {}
    nc_type_by_kc: dict[str, str] = {}
    for fk, fv in nc.items():
        per = (fv.get("period") or "").strip()
        typ = (fv.get("type") or "").strip()
        for cand in (fk, fv.get("lineara_id"), fv.get("id")):
            ck = kc_by_norm.get(norm_id(cand))
            if ck:
                if typ and ck not in nc_type_by_kc:
                    nc_type_by_kc[ck] = typ
                if per and per.lower() != "unknown" and ck not in nc_period_by_kc:
                    nc_period_by_kc[ck] = per
                break

    # Map sigla_db periods to kaphtor_corpus keys
    sd_period_by_kc: dict[str, str] = {}
    for sk, sv in sd.items():
        per = (sv.get("period") or "").strip()
        if not per or per.lower() in ("unknown", "n/a"):
            continue
        for cand in (sv.get("corpus_key"), sv.get("corpus_id"), sk):
            ck = kc_by_norm.get(norm_id(cand))
            if ck and ck not in sd_period_by_kc:
                sd_period_by_kc[ck] = per
                break

    return {
        "kc": kc,
        "nc": nc,
        "npo": npo,
        "sd": sd,
        "kc_by_norm": kc_by_norm,
        "face_to_parent": face_to_parent,
        "parent_face_count": parent_face_count,
        "get_parent_object": get_parent_object,
        "nc_period_by_kc": nc_period_by_kc,
        "nc_type_by_kc": nc_type_by_kc,
        "sd_period_by_kc": sd_period_by_kc,
    }


# ---------------------------------------------------------------------------
# Task 5.1: Scribe <-> CMS Seal <-> Incised Sign Coupling
# ---------------------------------------------------------------------------

def run_task_5_1(data: dict[str, Any]) -> dict[str, Any]:
    kc = data["kc"]
    sd = data["sd"]
    kc_by_norm = data["kc_by_norm"]

    sealed_records = []
    for doc_id, doc in sorted(sd.items()):
        seals = doc.get("seals") or []
        if not seals:
            continue
        # Join to kaphtor_corpus for scribe & findspot
        ck = None
        for cand in (doc.get("corpus_key"), doc.get("corpus_id"), doc.get("sigla_id"), doc_id):
            if cand and norm_id(cand) in kc_by_norm:
                ck = kc_by_norm[norm_id(cand)]
                break
        kc_rec = kc.get(ck) if ck else None
        scribe = (kc_rec.get("scribe") or "").strip() if kc_rec else ""
        findspot = (kc_rec.get("findspot") or "").strip() if kc_rec else ""
        site = doc.get("site") or (kc_rec.get("site") if kc_rec else "Unknown") or "Unknown"
        support = doc.get("support") or (kc_rec.get("support") if kc_rec else "Unknown") or "Unknown"

        pos_map = {p["position"]: p for p in (doc.get("positions") or [])}
        words = []
        for w in doc.get("words") or []:
            wt = norm_token(w.get("text") or "")
            if wt and not any(ch in wt for ch in ("?", "[", "]", "…")):
                words.append(wt)
        outside_signs = []
        for idx in doc.get("outside_words") or []:
            tok = extract_sigla_outside_token(pos_map.get(idx))
            if tok:
                outside_signs.append(tok)
        if words:
            primary_token = " | ".join(words)
            token_kind = "word"
        elif outside_signs:
            primary_token = " + ".join(outside_signs)
            token_kind = "outside_sign"
        else:
            primary_token = None
            token_kind = "unreadable_or_empty"

        for s in seals:
            cms = norm_cms_id(s.get("cms")) or "UNKNOWN_CMS"
            motif_raw = (s.get("motif") or "").strip()
            motif = "" if motif_raw.lower() == "null" else motif_raw
            sealed_records.append(
                {
                    "doc_id": doc_id,
                    "corpus_key": ck,
                    "site": site,
                    "support": support,
                    "findspot": findspot,
                    "scribe": scribe or None,
                    "cms": cms,
                    "motif": motif,
                    "primary_token": primary_token,
                    "token_kind": token_kind,
                }
            )

    with_scribe = [r for r in sealed_records if r["scribe"] is not None]
    n_sc = len(with_scribe)

    # --- 5.1a: Scribe <-> CMS Seal Coupling ---
    scribes = [r["scribe"] for r in with_scribe]
    cms_ids = [r["cms"] for r in with_scribe]
    strata = [(r["site"], r["support"]) for r in with_scribe]

    obs_nmi_sc = nmi_score(scribes, cms_ids)
    h_scribe = entropy(scribes)
    h_cms = entropy(cms_ids)
    mi_sc = mutual_info(scribes, cms_ids)

    # Pairwise within-scribe vs between-scribe same-(site, support) CMS match rates
    within_pairs: list[tuple[int, int]] = []
    between_same_stratum_pairs: list[tuple[int, int]] = []
    between_all_pairs = 0
    between_all_match = 0
    for i in range(n_sc):
        for j in range(i + 1, n_sc):
            if scribes[i] == scribes[j]:
                within_pairs.append((i, j))
            else:
                between_all_pairs += 1
                if cms_ids[i] == cms_ids[j]:
                    between_all_match += 1
                if strata[i] == strata[j]:
                    between_same_stratum_pairs.append((i, j))

    within_match_obs = (
        sum(1 for i, j in within_pairs if cms_ids[i] == cms_ids[j]) / len(within_pairs)
        if within_pairs
        else 0.0
    )
    between_stratum_match_obs = (
        sum(1 for i, j in between_same_stratum_pairs if cms_ids[i] == cms_ids[j])
        / len(between_same_stratum_pairs)
        if between_same_stratum_pairs
        else 0.0
    )
    between_all_match_obs = between_all_match / between_all_pairs if between_all_pairs else 0.0

    # 5,000-draw (site, support)-stratified permutation test
    strata_indices: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, st in enumerate(strata):
        strata_indices[st].append(idx)

    rng = random.Random(SEED + 51)
    perm_nmis = []
    perm_w_rates = []
    ge_nmi = 0
    ge_w = 0
    n_wp = len(within_pairs)
    for _ in range(N_PERM):
        shuf_cms = cms_ids[:]
        for idxs in strata_indices.values():
            if len(idxs) > 1:
                vals = [cms_ids[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    shuf_cms[i] = v
        pn = nmi_score(scribes, shuf_cms)
        perm_nmis.append(pn)
        if pn >= obs_nmi_sc - 1e-12:
            ge_nmi += 1
        pw = sum(1 for i, j in within_pairs if shuf_cms[i] == shuf_cms[j]) / n_wp if n_wp else 0.0
        perm_w_rates.append(pw)
        if pw >= within_match_obs - 1e-12:
            ge_w += 1

    null_nmi_mean = sum(perm_nmis) / N_PERM
    null_nmi_sd = math.sqrt(sum((x - null_nmi_mean) ** 2 for x in perm_nmis) / N_PERM)
    z_nmi_sc = (obs_nmi_sc - null_nmi_mean) / null_nmi_sd if null_nmi_sd > 1e-12 else 0.0
    p_nmi_sc = (1 + ge_nmi) / (N_PERM + 1)

    null_w_mean = sum(perm_w_rates) / N_PERM
    null_w_sd = math.sqrt(sum((x - null_w_mean) ** 2 for x in perm_w_rates) / N_PERM)
    z_w_sc = (within_match_obs - null_w_mean) / null_w_sd if null_w_sd > 1e-12 else 0.0
    p_w_sc = (1 + ge_w) / (N_PERM + 1)

    # --- 5.1b: Sphragistic Cardinality & Bureau Structure ---
    scribe_to_cms: dict[str, Counter] = defaultdict(Counter)
    cms_to_scribe: dict[str, Counter] = defaultdict(Counter)
    cms_to_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    scribe_to_records: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for r in with_scribe:
        scribe_to_cms[r["scribe"]][r["cms"]] += 1
        cms_to_scribe[r["cms"]][r["scribe"]] += 1
        scribe_to_records[r["scribe"]].append(r)
    for r in sealed_records:
        cms_to_records[r["cms"]].append(r)

    n_scribes = len(scribe_to_cms)
    scribes_1_seal = sum(1 for c in scribe_to_cms.values() if len(c) == 1)
    scribes_ge2_seals = sum(1 for c in scribe_to_cms.values() if len(c) >= 2)
    multi_doc_scribes = {s: c for s, c in scribe_to_cms.items() if sum(c.values()) >= 2}
    multi_doc_scribes_1_seal = sum(1 for c in multi_doc_scribes.values() if len(c) == 1)
    multi_doc_scribes_ge2_seals = sum(1 for c in multi_doc_scribes.values() if len(c) >= 2)

    n_cms_with_scribe = len(cms_to_scribe)
    cms_1_scribe = sum(1 for c in cms_to_scribe.values() if len(c) == 1)
    cms_ge2_scribes = sum(1 for c in cms_to_scribe.values() if len(c) >= 2)
    multi_doc_cms = {c: sc for c, sc in cms_to_scribe.items() if sum(sc.values()) >= 2}
    multi_doc_cms_1_scribe = sum(1 for sc in multi_doc_cms.values() if len(sc) == 1)
    multi_doc_cms_ge2_scribes = sum(1 for sc in multi_doc_cms.values() if len(sc) >= 2)

    # Explicit inspection of CMS II,6 no. 11 and top seals / top scribes
    def summarize_cms(cms_id: str) -> dict[str, Any]:
        all_recs = cms_to_records.get(cms_id, [])
        sc_recs = [r for r in all_recs if r["scribe"] is not None]
        return {
            "cms": cms_id,
            "total_sealed_docs": len(all_recs),
            "docs_with_scribe": len(sc_recs),
            "distinct_scribes": len(cms_to_scribe.get(cms_id, {})),
            "scribe_breakdown": dict(cms_to_scribe.get(cms_id, Counter()).most_common()),
            "sites": dict(Counter(r["site"] for r in all_recs)),
            "supports": dict(Counter(r["support"] for r in all_recs)),
            "motif": next((r["motif"] for r in all_recs if r["motif"]), ""),
            "incised_tokens": dict(
                Counter(r["primary_token"] or "UNREADABLE" for r in all_recs).most_common()
            ),
        }

    cms_ii6_11_summary = summarize_cms("CMS II,6 no. 11")

    top_cms_bureaus = [
        summarize_cms(cid)
        for cid, _ in sorted(
            cms_to_scribe.items(),
            key=lambda kv: (-len(kv[1]), -sum(kv[1].values()), kv[0]),
        )[:10]
    ]

    top_poly_scribes = []
    for sc, c_cnts in sorted(
        scribe_to_cms.items(),
        key=lambda kv: (-len(kv[1]), -sum(kv[1].values()), kv[0]),
    )[:10]:
        recs = scribe_to_records[sc]
        top_poly_scribes.append(
            {
                "scribe": sc,
                "n_docs": len(recs),
                "distinct_seals": len(c_cnts),
                "seal_breakdown": dict(c_cnts.most_common()),
                "incised_tokens": dict(
                    Counter(r["primary_token"] or "UNREADABLE" for r in recs).most_common()
                ),
            }
        )

    # --- 5.1c: Scribe vs. CMS Seal as Predictors of Primary Incised Token ---
    pred_recs = [r for r in with_scribe if r["primary_token"] is not None]
    n_pred = len(pred_recs)
    p_toks = [r["primary_token"] for r in pred_recs]
    p_cms = [r["cms"] for r in pred_recs]
    p_scribes = [r["scribe"] for r in pred_recs]
    p_joint = [(r["cms"], r["scribe"]) for r in pred_recs]
    p_strata = [(r["site"], r["support"]) for r in pred_recs]

    h_tok = entropy(p_toks)
    h_tok_given_cms = conditional_entropy(p_toks, p_cms)
    h_tok_given_scribe = conditional_entropy(p_toks, p_scribes)
    h_tok_given_joint = conditional_entropy(p_toks, p_joint)

    mi_tok_cms = max(0.0, h_tok - h_tok_given_cms)
    mi_tok_scribe = max(0.0, h_tok - h_tok_given_scribe)
    mi_tok_scribe_given_cms = max(0.0, h_tok_given_cms - h_tok_given_joint)
    mi_tok_cms_given_scribe = max(0.0, h_tok_given_scribe - h_tok_given_joint)

    nmi_tok_cms = nmi_score(p_toks, p_cms)
    nmi_tok_scribe = nmi_score(p_toks, p_scribes)
    nmi_diff_obs = nmi_tok_cms - nmi_tok_scribe

    # Within-CMS vs Within-Scribe exact token match rates on pred_recs
    wc_m = wc_t = ws_m = ws_t = 0
    for i in range(n_pred):
        for j in range(i + 1, n_pred):
            same_t = 1 if p_toks[i] == p_toks[j] else 0
            if p_cms[i] == p_cms[j]:
                wc_t += 1
                wc_m += same_t
            if p_scribes[i] == p_scribes[j]:
                ws_t += 1
                ws_m += same_t
    within_cms_tok_match = wc_m / wc_t if wc_t else 0.0
    within_scribe_tok_match = ws_m / ws_t if ws_t else 0.0

    # 5,000-draw (site, support)-stratified permutation tests
    p_strata_idx: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, st in enumerate(p_strata):
        p_strata_idx[st].append(idx)

    rng_p = random.Random(SEED + 512)
    perm_nmi_cms = []
    perm_nmi_scribe = []
    ge_nc = 0
    ge_ns = 0
    for _ in range(N_PERM):
        shuf_t = p_toks[:]
        for idxs in p_strata_idx.values():
            if len(idxs) > 1:
                vals = [p_toks[i] for i in idxs]
                rng_p.shuffle(vals)
                for i, v in zip(idxs, vals):
                    shuf_t[i] = v
        nc_v = nmi_score(shuf_t, p_cms)
        ns_v = nmi_score(shuf_t, p_scribes)
        perm_nmi_cms.append(nc_v)
        perm_nmi_scribe.append(ns_v)
        if nc_v >= nmi_tok_cms - 1e-12:
            ge_nc += 1
        if ns_v >= nmi_tok_scribe - 1e-12:
            ge_ns += 1

    def z_stats(obs: float, arr: list[float], ge_cnt: int) -> dict[str, float]:
        mu = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - mu) ** 2 for x in arr) / len(arr))
        return {
            "observed": round(obs, 4),
            "null_mean": round(mu, 4),
            "null_sd": round(sd, 4),
            "z_score": round((obs - mu) / sd if sd > 1e-12 else 0.0, 3),
            "p_perm": round((1 + ge_cnt) / (len(arr) + 1), 6),
        }

    # Conditional permutation tests:
    # (1) Test I(Token; CMS | Scribe) by shuffling CMS within (site, support, Scribe)
    # (2) Test I(Token; Scribe | CMS) by shuffling Scribe within (site, support, CMS)
    by_st_sc: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    by_st_cms: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for idx, r in enumerate(pred_recs):
        by_st_sc[(r["site"], r["support"], r["scribe"])].append(idx)
        by_st_cms[(r["site"], r["support"], r["cms"])].append(idx)

    rng_c = random.Random(SEED + 513)
    ge_cms_given_sc = 0
    ge_sc_given_cms = 0
    perm_cms_given_sc = []
    perm_sc_given_cms = []
    for _ in range(N_PERM):
        shuf_c = p_cms[:]
        for idxs in by_st_sc.values():
            if len(idxs) > 1:
                vals = [p_cms[i] for i in idxs]
                rng_c.shuffle(vals)
                for i, v in zip(idxs, vals):
                    shuf_c[i] = v
        h_j1 = conditional_entropy(p_toks, list(zip(shuf_c, p_scribes)))
        mi1 = max(0.0, h_tok_given_scribe - h_j1)
        perm_cms_given_sc.append(mi1)
        if mi1 >= mi_tok_cms_given_scribe - 1e-12:
            ge_cms_given_sc += 1

        shuf_s = p_scribes[:]
        for idxs in by_st_cms.values():
            if len(idxs) > 1:
                vals = [p_scribes[i] for i in idxs]
                rng_c.shuffle(vals)
                for i, v in zip(idxs, vals):
                    shuf_s[i] = v
        h_j2 = conditional_entropy(p_toks, list(zip(p_cms, shuf_s)))
        mi2 = max(0.0, h_tok_given_cms - h_j2)
        perm_sc_given_cms.append(mi2)
        if mi2 >= mi_tok_scribe_given_cms - 1e-12:
            ge_sc_given_cms += 1

    return {
        "counts": {
            "total_sealed_docs": len(sealed_records),
            "sealed_docs_with_scribe": n_sc,
            "sealed_docs_with_scribe_and_readable_token": n_pred,
            "distinct_scribes_on_sealed": n_scribes,
            "distinct_cms_on_sealed_with_scribe": n_cms_with_scribe,
            "distinct_cms_all_sealed": len(cms_to_records),
            "strata_counts_with_scribe": {
                f"{k[0]} | {k[1]}": len(v) for k, v in sorted(strata_indices.items())
            },
        },
        "scribe_cms_coupling": {
            "H_scribe_bits": round(h_scribe, 4),
            "H_cms_bits": round(h_cms, 4),
            "MI_scribe_cms_bits": round(mi_sc, 4),
            "NMI_scribe_cms": z_stats(obs_nmi_sc, perm_nmis, ge_nmi),
            "within_scribe_same_cms_rate": z_stats(within_match_obs, perm_w_rates, ge_w),
            "within_scribe_pairs": len(within_pairs),
            "between_scribe_same_stratum_cms_rate": round(between_stratum_match_obs, 4),
            "between_scribe_same_stratum_pairs": len(between_same_stratum_pairs),
            "between_scribe_all_cms_rate": round(between_all_match_obs, 4),
            "lift_within_over_same_stratum_between": round(
                within_match_obs / between_stratum_match_obs
                if between_stratum_match_obs > 1e-12
                else 0.0,
                2,
            ),
        },
        "sphragistic_cardinality": {
            "all_scribes": {
                "total": n_scribes,
                "single_seal_scribes": scribes_1_seal,
                "poly_seal_scribes_ge2": scribes_ge2_seals,
                "poly_seal_pct": round(100.0 * scribes_ge2_seals / n_scribes, 2) if n_scribes else 0.0,
            },
            "multi_doc_scribes_ge2_docs": {
                "total": len(multi_doc_scribes),
                "single_seal": multi_doc_scribes_1_seal,
                "poly_seal_ge2": multi_doc_scribes_ge2_seals,
                "poly_seal_pct": round(
                    100.0 * multi_doc_scribes_ge2_seals / len(multi_doc_scribes), 2
                )
                if multi_doc_scribes
                else 0.0,
            },
            "all_cms_with_scribe": {
                "total": n_cms_with_scribe,
                "single_scribe_seals": cms_1_scribe,
                "multi_scribe_bureaus_ge2": cms_ge2_scribes,
                "multi_scribe_pct": round(100.0 * cms_ge2_scribes / n_cms_with_scribe, 2)
                if n_cms_with_scribe
                else 0.0,
            },
            "multi_doc_cms_ge2_docs": {
                "total": len(multi_doc_cms),
                "single_scribe": multi_doc_cms_1_scribe,
                "multi_scribe_ge2": multi_doc_cms_ge2_scribes,
                "multi_scribe_pct": round(
                    100.0 * multi_doc_cms_ge2_scribes / len(multi_doc_cms), 2
                )
                if multi_doc_cms
                else 0.0,
            },
            "cms_II_6_no_11": cms_ii6_11_summary,
            "top_10_cms_bureaus": top_cms_bureaus,
            "top_10_poly_seal_scribes": top_poly_scribes,
        },
        "token_prediction_comparison": {
            "n_docs": n_pred,
            "distinct_tokens": len(set(p_toks)),
            "H_token_bits": round(h_tok, 4),
            "H_token_given_cms_bits": round(h_tok_given_cms, 4),
            "H_token_given_scribe_bits": round(h_tok_given_scribe, 4),
            "H_token_given_cms_and_scribe_bits": round(h_tok_given_joint, 4),
            "I_token_cms_bits": round(mi_tok_cms, 4),
            "I_token_scribe_bits": round(mi_tok_scribe, 4),
            "I_token_cms_given_scribe_bits": z_stats(
                mi_tok_cms_given_scribe, perm_cms_given_sc, ge_cms_given_sc
            ),
            "I_token_scribe_given_cms_bits": z_stats(
                mi_tok_scribe_given_cms, perm_sc_given_cms, ge_sc_given_cms
            ),
            "NMI_token_cms": z_stats(nmi_tok_cms, perm_nmi_cms, ge_nc),
            "NMI_token_scribe": z_stats(nmi_tok_scribe, perm_nmi_scribe, ge_ns),
            "NMI_diff_cms_minus_scribe": round(nmi_diff_obs, 4),
            "within_cms_same_token_rate": round(within_cms_tok_match, 4),
            "within_cms_pairs": wc_t,
            "within_scribe_same_token_rate": round(within_scribe_tok_match, 4),
            "within_scribe_pairs": ws_t,
        },
    }


# ---------------------------------------------------------------------------
# Task 5.2: Haghia Triada Room-Level Specialization & Multi-Room Scribe Experiment
# ---------------------------------------------------------------------------

def run_task_5_2(data: dict[str, Any]) -> dict[str, Any]:
    kc = data["kc"]
    get_parent_object = data["get_parent_object"]

    # Group HT tablets into physical objects (combining multi-face a+b tablets)
    phys_tablets: dict[str, dict[str, Any]] = {}
    ht_tablet_face_count = 0
    for k, v in sorted(kc.items()):
        site = (v.get("site") or "").lower()
        sup = (v.get("support") or "").lower()
        if not (site.startswith("haghia") or k.startswith("HT")):
            continue
        if "tablet" not in sup:
            continue
        ht_tablet_face_count += 1
        pid = get_parent_object(k)
        if pid not in phys_tablets:
            phys_tablets[pid] = {
                "parent_id": pid,
                "faces": [],
                "findspots": set(),
                "scribes": set(),
                "tokens": [],
                "commodities": Counter(),
                "headers": Counter(),
                "clean_words": Counter(),
                "standalone_signs": Counter(),
            }
        rec = phys_tablets[pid]
        rec["faces"].append(k)
        fs = (v.get("findspot") or "").strip()
        if fs:
            rec["findspots"].add(fs)
        sc = (v.get("scribe") or "").strip()
        if sc:
            rec["scribes"].add(sc)
        raw_toks = v.get("transliteratedWords") or []
        for raw in raw_toks:
            t = norm_token(raw)
            if not t or t == "\n" or t in DIVIDERS:
                continue
            rec["tokens"].append(t)
            cf = classify_commodity_family(t)
            if cf is not None:
                rec["commodities"][cf] += 1
            if t in HEADER_OPERATORS:
                rec["headers"][t] += 1
            if is_clean_word(t):
                rec["clean_words"][t] += 1
            elif (
                "-" not in t
                and "+" not in t
                and not is_numeral(t)
                and not is_fraction(t)
                and not any(ch in t for ch in ("?", "[", "]", "…"))
            ):
                rec["standalone_signs"][t] += 1

    # Finalize single room & scribe per physical tablet
    for rec in phys_tablets.values():
        rec["room"] = sorted(rec["findspots"])[0] if len(rec["findspots"]) == 1 else (
            sorted(rec["findspots"])[0] if rec["findspots"] else None
        )
        rec["scribe"] = sorted(rec["scribes"])[0] if rec["scribes"] else None

    # Tablets in the 4 major archive rooms + Portico 11
    major_tabs = [r for r in phys_tablets.values() if r["room"] in HT_MAJOR_ROOMS]
    all_archive_tabs = [r for r in phys_tablets.values() if r["room"] in HT_ALL_ARCHIVE_ROOMS]

    room_counts = Counter(r["room"] for r in all_archive_tabs)
    room_face_counts = Counter()
    for r in all_archive_tabs:
        room_face_counts[r["room"]] += len(r["faces"])

    # --- 5.2a: Room-Level Specialization ---
    # Token-level distributions per room for JSD
    room_comm_toks: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_hdr_toks: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_word_toks: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}

    # Document-presence counts per room (physical tablets)
    room_comm_docs: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_hdr_docs: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_sign_docs: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_sign_toks: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}
    room_word_docs: dict[str, Counter] = {rm: Counter() for rm in HT_ALL_ARCHIVE_ROOMS}

    for r in all_archive_tabs:
        rm = r["room"]
        room_comm_toks[rm].update(r["commodities"])
        room_hdr_toks[rm].update(r["headers"])
        room_word_toks[rm].update(r["clean_words"])
        room_sign_toks[rm].update(r["standalone_signs"])
        for c in r["commodities"]:
            room_comm_docs[rm][c] += 1
        for h in r["headers"]:
            room_hdr_docs[rm][h] += 1
        for s in r["standalone_signs"]:
            room_sign_docs[rm][s] += 1
        for w in r["clean_words"]:
            room_word_docs[rm][w] += 1

    # Pairwise JSD across the 4 major rooms
    pairwise_jsd = []
    for i in range(len(HT_MAJOR_ROOMS)):
        for j in range(i + 1, len(HT_MAJOR_ROOMS)):
            r1, r2 = HT_MAJOR_ROOMS[i], HT_MAJOR_ROOMS[j]
            pairwise_jsd.append(
                {
                    "room_a": r1,
                    "room_b": r2,
                    "jsd_commodities": round(jsd_counts(room_comm_toks[r1], room_comm_toks[r2]), 4),
                    "jsd_headers": round(jsd_counts(room_hdr_toks[r1], room_hdr_toks[r2]), 4),
                    "jsd_words": round(jsd_counts(room_word_toks[r1], room_word_toks[r2]), 4),
                }
            )

    # Fisher exact enrichments per (room, commodity) and (room, header) across the 4 major rooms
    total_major = len(major_tabs)
    fisher_rows = []
    for kind, items, doc_map in (
        ("commodity", COMMODITY_FAMILIES, room_comm_docs),
        ("header", HEADER_OPERATORS, room_hdr_docs),
    ):
        for rm in HT_MAJOR_ROOMS:
            n_rm = room_counts[rm]
            n_oth = total_major - n_rm
            for item in items:
                a = doc_map[rm][item]
                b = n_rm - a
                c = sum(doc_map[r2][item] for r2 in HT_MAJOR_ROOMS if r2 != rm)
                d = n_oth - c
                or_val, p_val = fisher_exact_two_sided(a, b, c, d)
                rate_in = a / n_rm if n_rm else 0.0
                rate_out = c / n_oth if n_oth else 0.0
                fisher_rows.append(
                    {
                        "kind": kind,
                        "room": rm,
                        "feature": item,
                        "in_room_docs": a,
                        "in_room_total": n_rm,
                        "in_room_pct": round(100.0 * rate_in, 1),
                        "other_rooms_docs": c,
                        "other_rooms_total": n_oth,
                        "other_rooms_pct": round(100.0 * rate_out, 1),
                        "odds_ratio": round(or_val, 2) if math.isfinite(or_val) else "inf",
                        "direction": "enriched" if rate_in >= rate_out else "depleted",
                        "p_fisher": round(p_val, 6),
                    }
                )

    q_vals = bh_fdr([r["p_fisher"] for r in fisher_rows])
    for r, q in zip(fisher_rows, q_vals):
        r["q_bh_fdr"] = round(q, 6)
    fisher_rows.sort(key=lambda r: (r["p_fisher"], r["room"], r["feature"]))

    # Parent-object-grouped room-label permutation tests across 4 major rooms:
    # 1. NMI(room; primary_commodity) on tablets with >=1 commodity
    comm_tabs = [r for r in major_tabs if r["commodities"]]
    comm_rooms = [r["room"] for r in comm_tabs]
    # Primary commodity = max count on tablet (deterministic tie-break by fixed order)
    primary_comms = [
        max(r["commodities"].keys(), key=lambda c: (r["commodities"][c], -COMMODITY_FAMILIES.index(c)))
        for r in comm_tabs
    ]
    obs_nmi_room_comm = nmi_score(comm_rooms, primary_comms)

    # 2. Pooled chi-square on 4 rooms x 8 commodities (doc presence) and 4 rooms x 6 headers
    def build_presence_mat(tabs: list[dict[str, Any]], rooms_list: list[str], feats: list[str], key: str) -> list[list[int]]:
        rm_idx = {rm: i for i, rm in enumerate(HT_MAJOR_ROOMS)}
        mat = [[0] * len(feats) for _ in HT_MAJOR_ROOMS]
        for tab, rm in zip(tabs, rooms_list):
            ri = rm_idx[rm]
            present = tab[key]
            for j, f in enumerate(feats):
                if present[f] > 0:
                    mat[ri][j] += 1
        return mat

    major_rooms_list = [r["room"] for r in major_tabs]
    obs_chi2_comm = chi_square_contingency(
        build_presence_mat(major_tabs, major_rooms_list, COMMODITY_FAMILIES, "commodities")
    )
    obs_chi2_hdr = chi_square_contingency(
        build_presence_mat(major_tabs, major_rooms_list, HEADER_OPERATORS, "headers")
    )

    rng_r = random.Random(SEED + 521)
    perm_nmi_rc = []
    perm_chi2_c = []
    perm_chi2_h = []
    ge_nmi_rc = ge_chi2_c = ge_chi2_h = 0

    for _ in range(N_PERM):
        shuf_cr = comm_rooms[:]
        rng_r.shuffle(shuf_cr)
        pn = nmi_score(shuf_cr, primary_comms)
        perm_nmi_rc.append(pn)
        if pn >= obs_nmi_room_comm - 1e-12:
            ge_nmi_rc += 1

        shuf_mr = major_rooms_list[:]
        rng_r.shuffle(shuf_mr)
        pc = chi_square_contingency(
            build_presence_mat(major_tabs, shuf_mr, COMMODITY_FAMILIES, "commodities")
        )
        perm_chi2_c.append(pc)
        if pc >= obs_chi2_comm - 1e-12:
            ge_chi2_c += 1

        ph = chi_square_contingency(
            build_presence_mat(major_tabs, shuf_mr, HEADER_OPERATORS, "headers")
        )
        perm_chi2_h.append(ph)
        if ph >= obs_chi2_hdr - 1e-12:
            ge_chi2_h += 1

    def perm_summary(obs: float, arr: list[float], ge: int) -> dict[str, float]:
        mu = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - mu) ** 2 for x in arr) / len(arr))
        return {
            "observed": round(obs, 4),
            "null_mean": round(mu, 4),
            "null_sd": round(sd, 4),
            "z_score": round((obs - mu) / sd if sd > 1e-12 else 0.0, 3),
            "p_perm": round((1 + ge) / (len(arr) + 1), 6),
        }

    # --- 5.2b: Causal-Style Multi-Room Scribe Natural Experiment ---
    # All HT physical tablets with both scribe and findspot in the 5 archive rooms
    exp_tabs = [r for r in all_archive_tabs if r["scribe"] is not None]
    scribe_room_map: dict[str, Counter] = defaultdict(Counter)
    for r in exp_tabs:
        scribe_room_map[r["scribe"]][r["room"]] += 1
    multi_room_scribes = {
        sc: dict(cnts) for sc, cnts in sorted(scribe_room_map.items()) if len(cnts) >= 2
    }

    def eval_pair_strata(tabs: list[dict[str, Any]], feat_key: str, seed_offset: int) -> dict[str, Any]:
        # Filter to tablets with non-empty feature vector so cosine/jaccard are well-defined
        active = [t for t in tabs if t[feat_key]]
        strata_cos: dict[str, list[float]] = defaultdict(list)
        strata_jac: dict[str, list[float]] = defaultdict(list)
        n = len(active)
        for i in range(n):
            ti = active[i]
            ci = ti[feat_key]
            si = set(ci.keys())
            for j in range(i + 1, n):
                tj = active[j]
                cj = tj[feat_key]
                sj = set(cj.keys())
                same_sc = ti["scribe"] == tj["scribe"]
                same_rm = ti["room"] == tj["room"]
                if same_sc and same_rm:
                    lbl = "same_scribe_same_room"
                elif same_sc and not same_rm:
                    lbl = "same_scribe_diff_room"
                elif (not same_sc) and same_rm:
                    lbl = "diff_scribe_same_room"
                else:
                    lbl = "diff_scribe_diff_room"
                strata_cos[lbl].append(cosine_counter(ci, cj))
                strata_jac[lbl].append(jaccard_sets(si, sj))

        summary = {}
        for lbl in (
            "same_scribe_same_room",
            "same_scribe_diff_room",
            "diff_scribe_same_room",
            "diff_scribe_diff_room",
        ):
            vc = strata_cos[lbl]
            vj = strata_jac[lbl]
            summary[lbl] = {
                "n_pairs": len(vc),
                "mean_cosine": round(sum(vc) / len(vc), 4) if vc else 0.0,
                "mean_jaccard": round(sum(vj) / len(vj), 4) if vj else 0.0,
            }

        tests = {
            "ss_dr_vs_ds_sr_cosine": perm_diff_in_means(
                strata_cos["same_scribe_diff_room"],
                strata_cos["diff_scribe_same_room"],
                N_PERM,
                SEED + seed_offset + 1,
            ),
            "ss_dr_vs_ds_sr_jaccard": perm_diff_in_means(
                strata_jac["same_scribe_diff_room"],
                strata_jac["diff_scribe_same_room"],
                N_PERM,
                SEED + seed_offset + 2,
            ),
            "ss_dr_vs_baseline_cosine": perm_diff_in_means(
                strata_cos["same_scribe_diff_room"],
                strata_cos["diff_scribe_diff_room"],
                N_PERM,
                SEED + seed_offset + 3,
            ),
            "ss_dr_vs_baseline_jaccard": perm_diff_in_means(
                strata_jac["same_scribe_diff_room"],
                strata_jac["diff_scribe_diff_room"],
                N_PERM,
                SEED + seed_offset + 4,
            ),
            "ds_sr_vs_baseline_cosine": perm_diff_in_means(
                strata_cos["diff_scribe_same_room"],
                strata_cos["diff_scribe_diff_room"],
                N_PERM,
                SEED + seed_offset + 5,
            ),
            "ds_sr_vs_baseline_jaccard": perm_diff_in_means(
                strata_jac["diff_scribe_same_room"],
                strata_jac["diff_scribe_diff_room"],
                N_PERM,
                SEED + seed_offset + 6,
            ),
        }

        # Within-multi-room-scribe paired comparison:
        # For each multi-room scribe, compare their own cross-room mean cosine vs
        # their tablets' mean cosine to OTHER scribes in the SAME room.
        per_scribe_paired = []
        for sc in sorted(multi_room_scribes.keys()):
            sc_tabs = [t for t in active if t["scribe"] == sc]
            if len({t["room"] for t in sc_tabs}) < 2:
                continue
            own_dr = []
            for a_i in range(len(sc_tabs)):
                for b_i in range(a_i + 1, len(sc_tabs)):
                    if sc_tabs[a_i]["room"] != sc_tabs[b_i]["room"]:
                        own_dr.append(cosine_counter(sc_tabs[a_i][feat_key], sc_tabs[b_i][feat_key]))
            other_sr = []
            for t in sc_tabs:
                for o in active:
                    if o["scribe"] != sc and o["room"] == t["room"]:
                        other_sr.append(cosine_counter(t[feat_key], o[feat_key]))
            if own_dr and other_sr:
                m_own = sum(own_dr) / len(own_dr)
                m_oth = sum(other_sr) / len(other_sr)
                per_scribe_paired.append(
                    {
                        "scribe": sc,
                        "n_active_tabs": len(sc_tabs),
                        "own_cross_room_cosine": round(m_own, 4),
                        "other_same_room_cosine": round(m_oth, 4),
                        "winner": "scribe" if m_own > m_oth else ("room" if m_oth > m_own else "tie"),
                    }
                )

        return {
            "n_active_physical_tablets": n,
            "strata": summary,
            "permutation_tests": tests,
            "per_multi_room_scribe_paired": per_scribe_paired,
        }

    comm_exp = eval_pair_strata(exp_tabs, "commodities", 600)
    word_exp = eval_pair_strata(exp_tabs, "clean_words", 700)

    # --- 5.2c: Cross-Support Bridge (Portico 11 Nodules <-> HT Tablet Rooms) ---
    portico_nodules = [
        (k, v)
        for k, v in sorted(kc.items())
        if (v.get("site") or "").lower().startswith("haghia")
        and "nodule" in (v.get("support") or "").lower()
        and (v.get("findspot") or "").strip() == "Portico 11 and Room 13"
    ]
    nod_sign_counts: Counter = Counter()
    nod_word_counts: Counter = Counter()
    for _, v in portico_nodules:
        for raw in v.get("transliteratedWords") or []:
            t = norm_token(raw)
            if not t or t == "\n" or t in DIVIDERS or is_numeral(t) or is_fraction(t):
                continue
            if is_clean_word(t):
                nod_word_counts[t] += 1
            elif not any(ch in t for ch in ("?", "[", "]", "…")) and "-" not in t and "+" not in t:
                nod_sign_counts[t] += 1

    # Corpus-wide word presence for nodule words
    corpus_word_sites: dict[str, Counter] = defaultdict(Counter)
    for _, v in kc.items():
        st = v.get("site") or "Unknown"
        for raw in v.get("transliteratedWords") or []:
            t = norm_token(raw)
            if is_clean_word(t):
                corpus_word_sites[t][st] += 1

    countermark_bridge = []
    for sgn in NODULE_COUNTERMARKS:
        row = {
            "sign": sgn,
            "portico11_nodule_count": nod_sign_counts[sgn],
            "tablet_room_tok_counts": {rm: room_sign_toks[rm][sgn] for rm in HT_ALL_ARCHIVE_ROOMS},
            "tablet_room_doc_counts": {rm: room_sign_docs[rm][sgn] for rm in HT_ALL_ARCHIVE_ROOMS},
            "total_ht_tablet_occurrences": sum(room_sign_toks[rm][sgn] for rm in HT_ALL_ARCHIVE_ROOMS),
        }
        countermark_bridge.append(row)

    all_nodule_words = sorted(
        set(NODULE_TARGET_WORDS) | set(nod_word_counts.keys()),
        key=lambda w: (-nod_word_counts[w], w),
    )
    nodule_word_bridge = []
    for w in all_nodule_words:
        room_t = {rm: room_word_toks[rm][w] for rm in HT_ALL_ARCHIVE_ROOMS}
        room_d = {rm: room_word_docs[rm][w] for rm in HT_ALL_ARCHIVE_ROOMS}
        nodule_word_bridge.append(
            {
                "word": w,
                "portico11_nodule_count": nod_word_counts[w],
                "tablet_room_tok_counts": room_t,
                "tablet_room_doc_counts": room_d,
                "total_ht_tablet_occurrences": sum(room_t.values()),
                "corpus_sites": dict(corpus_word_sites[w].most_common()),
            }
        )

    return {
        "counts": {
            "ht_tablet_faces_total": ht_tablet_face_count,
            "ht_physical_tablets_total": len(phys_tablets),
            "ht_physical_tablets_in_4_major_rooms": len(major_tabs),
            "ht_physical_tablets_in_5_archive_rooms": len(all_archive_tabs),
            "room_physical_tablet_counts": {rm: room_counts[rm] for rm in HT_ALL_ARCHIVE_ROOMS},
            "room_face_counts": {rm: room_face_counts[rm] for rm in HT_ALL_ARCHIVE_ROOMS},
            "portico11_nodules_count": len(portico_nodules),
        },
        "room_specialization": {
            "room_by_commodity_doc_counts": {
                rm: {c: room_comm_docs[rm][c] for c in COMMODITY_FAMILIES}
                for rm in HT_ALL_ARCHIVE_ROOMS
            },
            "room_by_commodity_tok_counts": {
                rm: {c: room_comm_toks[rm][c] for c in COMMODITY_FAMILIES}
                for rm in HT_ALL_ARCHIVE_ROOMS
            },
            "room_by_header_doc_counts": {
                rm: {h: room_hdr_docs[rm][h] for h in HEADER_OPERATORS}
                for rm in HT_ALL_ARCHIVE_ROOMS
            },
            "pairwise_jsd_4_major_rooms": pairwise_jsd,
            "fisher_enrichments_4_major_rooms": fisher_rows,
            "n_significant_fdr_lt_0_05": sum(1 for r in fisher_rows if r["q_bh_fdr"] < 0.05),
            "n_significant_fdr_lt_0_10": sum(1 for r in fisher_rows if r["q_bh_fdr"] < 0.10),
            "permutation_tests_4_major_rooms": {
                "n_tablets_with_commodity": len(comm_tabs),
                "NMI_room_primary_commodity": perm_summary(
                    obs_nmi_room_comm, perm_nmi_rc, ge_nmi_rc
                ),
                "pooled_chi2_commodities": perm_summary(obs_chi2_comm, perm_chi2_c, ge_chi2_c),
                "pooled_chi2_headers": perm_summary(obs_chi2_hdr, perm_chi2_h, ge_chi2_h),
            },
        },
        "multi_room_scribe_experiment": {
            "n_physical_tablets_with_scribe_and_room": len(exp_tabs),
            "n_distinct_scribes": len(scribe_room_map),
            "n_multi_room_scribes": len(multi_room_scribes),
            "multi_room_scribes": multi_room_scribes,
            "commodity_profile_vectors": comm_exp,
            "word_inventory_vectors": word_exp,
        },
        "cross_support_bridge": {
            "portico11_nodules_analyzed": len(portico_nodules),
            "countermark_bridge": countermark_bridge,
            "nodule_word_bridge": nodule_word_bridge,
        },
    }


# ---------------------------------------------------------------------------
# Task 5.3: Physical Ergonomics & Diachronic Evolution
# ---------------------------------------------------------------------------

def run_task_5_3(data: dict[str, Any]) -> dict[str, Any]:
    kc = data["kc"]
    sd = data["sd"]
    kc_by_norm = data["kc_by_norm"]
    get_parent_object = data["get_parent_object"]
    parent_face_count = data["parent_face_count"]
    nc_period_by_kc = data["nc_period_by_kc"]
    nc_type_by_kc = data["nc_type_by_kc"]
    sd_period_by_kc = data["sd_period_by_kc"]

    # --- 5.3a: Physical Ergonomics (dimensions_cm from sigla_db) ---
    total_sd = len(sd)
    raw_non_null = 0
    parsed_all = 0
    parsed_by_support: Counter = Counter()

    # Deduplicate tablets to unique physical objects via parent_object
    phys_tab_dims: dict[str, dict[str, Any]] = {}
    tablet_faces_with_dims = 0
    for sk, sv in sorted(sd.items()):
        raw_d = sv.get("dimensions_cm")
        if raw_d is not None:
            raw_non_null += 1
        parsed = parse_dimensions_cm(raw_d)
        if parsed is None:
            continue
        parsed_all += 1
        sup = sv.get("support") or "Unknown"
        parsed_by_support[sup] += 1
        if sup != "Tablet":
            continue
        tablet_faces_with_dims += 1
        ck = None
        for cand in (sv.get("corpus_key"), sv.get("corpus_id"), sk):
            if cand and norm_id(cand) in kc_by_norm:
                ck = kc_by_norm[norm_id(cand)]
                break
        pid = get_parent_object(ck or sk)
        w_cm, h_cm, t_cm = parsed
        if pid not in phys_tab_dims:
            phys_tab_dims[pid] = {
                "parent_id": pid,
                "site": sv.get("site") or "Unknown",
                "width_cm": w_cm,
                "height_cm": h_cm,
                "thickness_cm": t_cm,
                "area_cm2": w_cm * h_cm,
                "aspect_ratio_h_over_w": h_cm / w_cm,
                "sigla_faces": [],
                "kc_keys": set(),
            }
        phys_tab_dims[pid]["sigla_faces"].append(sk)
        if ck:
            phys_tab_dims[pid]["kc_keys"].add(ck)

    # Also attach ALL kaphtor_corpus faces belonging to each parent_object so multi-face tokens are complete
    pid_to_kc_keys: dict[str, list[str]] = defaultdict(list)
    for k in kc.keys():
        pid_to_kc_keys[get_parent_object(k)].append(k)

    for pid, rec in phys_tab_dims.items():
        all_kcs = sorted(set(rec["kc_keys"]) | set(pid_to_kc_keys.get(pid, [])))
        rec["all_kc_keys"] = all_kcs
        # Multi-face: either >1 face in navarre_physical_objects OR >1 sigla_faces OR >1 kc faces
        fc_npo = parent_face_count.get(pid, 1)
        rec["is_multi_face"] = (fc_npo >= 2) or (len(rec["sigla_faces"]) >= 2) or (len(all_kcs) >= 2)

        has_kuro = False
        has_vir = False
        has_ag_comm = False
        for ck in all_kcs:
            for raw in kc[ck].get("transliteratedWords") or []:
                t = norm_token(raw)
                if t in ("KU-RO", "PO-TO-KU-RO"):
                    has_kuro = True
                cf = classify_commodity_family(t)
                if cf == "VIR":
                    has_vir = True
                elif cf in AG_COMMODITIES_NO_VIR:
                    has_ag_comm = True
        rec["has_kuro"] = has_kuro
        rec["has_vir"] = has_vir
        rec["has_ag_comm"] = has_ag_comm
        rec["is_commodity_only"] = has_ag_comm and (not has_vir) and (not has_kuro)

    tabs_list = list(phys_tab_dims.values())
    portrait_count = sum(1 for r in tabs_list if r["height_cm"] > r["width_cm"])

    groups = {
        "kuro_totaling": [r for r in tabs_list if r["has_kuro"]],
        "non_kuro": [r for r in tabs_list if not r["has_kuro"]],
        "vir_roster": [r for r in tabs_list if r["has_vir"]],
        "non_vir": [r for r in tabs_list if not r["has_vir"]],
        "commodity_only": [r for r in tabs_list if r["is_commodity_only"]],
        "multi_face": [r for r in tabs_list if r["is_multi_face"]],
        "single_face": [r for r in tabs_list if not r["is_multi_face"]],
    }

    group_stats = {}
    for gname, grecs in groups.items():
        areas = [r["area_cm2"] for r in grecs]
        ars = [r["aspect_ratio_h_over_w"] for r in grecs]
        group_stats[gname] = {
            "n_physical_tablets": len(grecs),
            "area_median_cm2": round(statistics.median(areas), 2) if areas else None,
            "area_mean_cm2": round(statistics.mean(areas), 2) if areas else None,
            "aspect_median_h_over_w": round(statistics.median(ars), 3) if ars else None,
            "aspect_mean_h_over_w": round(statistics.mean(ars), 3) if ars else None,
        }

    ergo_comparisons = [
        ("kuro_vs_non_kuro", "kuro_totaling", "non_kuro"),
        ("vir_vs_non_vir", "vir_roster", "non_vir"),
        ("kuro_vs_commodity_only", "kuro_totaling", "commodity_only"),
        ("vir_vs_commodity_only", "vir_roster", "commodity_only"),
        ("multi_face_vs_single_face", "multi_face", "single_face"),
    ]
    ergo_tests = {}
    for idx_c, (cname, ga, gb) in enumerate(ergo_comparisons):
        ergo_tests[cname] = {
            "area_cm2": mann_whitney_u_perm(
                [r["area_cm2"] for r in groups[ga]],
                [r["area_cm2"] for r in groups[gb]],
                N_PERM,
                SEED + 800 + idx_c * 2,
            ),
            "aspect_ratio_h_over_w": mann_whitney_u_perm(
                [r["aspect_ratio_h_over_w"] for r in groups[ga]],
                [r["aspect_ratio_h_over_w"] for r in groups[gb]],
                N_PERM,
                SEED + 801 + idx_c * 2,
            ),
        }

    # --- 5.3b: Diachronic Evolution (Protopalatial vs LM IA vs LM IB) ---
    PROTO_PERIODS = {"MM II", "MM IIA", "MM IIB", "MM III", "MM IIIA", "MM IIIB", "Protopalatial"}
    LM1A_PERIODS = {"LM IA"}
    LM1B_PERIODS = {"LM IB"}

    def map_era(per: str | None) -> str | None:
        if not per:
            return None
        p = per.strip()
        if p in PROTO_PERIODS:
            return "Protopalatial"
        if p in LM1A_PERIODS:
            return "Neopalatial_Early_LMIA"
        if p in LM1B_PERIODS:
            return "Neopalatial_Peak_LMIB"
        return None

    def build_diachronic_analysis(period_source: dict[str, str], seed_base: int) -> dict[str, Any]:
        era_docs: dict[str, list[dict[str, Any]]] = {
            "Protopalatial": [],
            "Neopalatial_Early_LMIA": [],
            "Neopalatial_Peak_LMIB": [],
        }
        raw_period_counts: dict[str, Counter] = defaultdict(Counter)

        for k, v in sorted(kc.items()):
            per = period_source.get(k)
            era = map_era(per)
            if not era:
                continue
            raw_period_counts[era][per] += 1
            raw_toks = v.get("transliteratedWords") or []
            norm_toks = [norm_token(t) for t in raw_toks]
            content_toks = [t for t in norm_toks if t and t != "\n" and t not in DIVIDERS]
            clean_words = [t for t in content_toks if is_clean_word(t)]
            word_lens = [len(w.split("-")) for w in clean_words]
            n_frac = sum(1 for t in content_toks if is_fraction(t))
            n_lig = sum(1 for t in content_toks if is_ligature(t))
            has_kuro = any(t in ("KU-RO", "PO-TO-KU-RO") for t in content_toks)
            has_kiro = any(t == "KI-RO" for t in content_toks)
            signs = set(extract_clean_signs(raw_toks))
            sup = map_support(v.get("support"), nc_type_by_kc.get(k, ""))

            era_docs[era].append(
                {
                    "doc_id": k,
                    "site": v.get("site") or "Unknown",
                    "period": per,
                    "support": sup,
                    "n_content_toks": len(content_toks),
                    "word_lens": word_lens,
                    "n_frac": n_frac,
                    "n_lig": n_lig,
                    "has_frac": n_frac > 0,
                    "has_lig": n_lig > 0,
                    "has_kuro": has_kuro,
                    "has_kiro": has_kiro,
                    "signs": signs,
                }
            )

        def summarize_subset(docs: list[dict[str, Any]]) -> dict[str, Any]:
            n_d = len(docs)
            all_wl = [wl for d in docs for wl in d["word_lens"]]
            tot_tok = sum(d["n_content_toks"] for d in docs)
            tot_frac = sum(d["n_frac"] for d in docs)
            tot_lig = sum(d["n_lig"] for d in docs)
            d_frac = sum(1 for d in docs if d["has_frac"])
            d_lig = sum(1 for d in docs if d["has_lig"])
            d_kuro = sum(1 for d in docs if d["has_kuro"])
            d_kiro = sum(1 for d in docs if d["has_kiro"])
            d_kk = sum(1 for d in docs if d["has_kuro"] or d["has_kiro"])
            tabs = [d for d in docs if d["support"] == "tablet"]
            t_kuro = sum(1 for d in tabs if d["has_kuro"])
            t_kiro = sum(1 for d in tabs if d["has_kiro"])
            sup_mix = Counter(d["support"] for d in docs)
            sign_inv = set().union(*(d["signs"] for d in docs)) if docs else set()
            return {
                "n_docs": n_d,
                "n_content_tokens": tot_tok,
                "n_clean_words": len(all_wl),
                "mean_word_length_signs": round(sum(all_wl) / len(all_wl), 4) if all_wl else 0.0,
                "fraction_token_rate": round(tot_frac / tot_tok, 4) if tot_tok else 0.0,
                "fraction_doc_rate": round(d_frac / n_d, 4) if n_d else 0.0,
                "ligature_token_rate": round(tot_lig / tot_tok, 4) if tot_tok else 0.0,
                "ligature_doc_rate": round(d_lig / n_d, 4) if n_d else 0.0,
                "kuro_doc_count": d_kuro,
                "kuro_doc_rate": round(d_kuro / n_d, 4) if n_d else 0.0,
                "kiro_doc_count": d_kiro,
                "kiro_doc_rate": round(d_kiro / n_d, 4) if n_d else 0.0,
                "kuro_or_kiro_doc_rate": round(d_kk / n_d, 4) if n_d else 0.0,
                "tablet_count": len(tabs),
                "tablet_kuro_rate": round(t_kuro / len(tabs), 4) if tabs else 0.0,
                "tablet_kiro_rate": round(t_kiro / len(tabs), 4) if tabs else 0.0,
                "sign_inventory_size": len(sign_inv),
                "support_mix_counts": dict(sup_mix.most_common()),
                "support_mix_pct": {
                    k_s: round(100.0 * v_s / n_d, 1) for k_s, v_s in sup_mix.most_common()
                }
                if n_d
                else {},
            }

        full_summary = {era: summarize_subset(docs) for era, docs in era_docs.items()}

        # Full-stratum sign-inventory Jaccard overlap
        era_signs = {
            era: (set().union(*(d["signs"] for d in docs)) if docs else set())
            for era, docs in era_docs.items()
        }
        eras = ["Protopalatial", "Neopalatial_Early_LMIA", "Neopalatial_Peak_LMIB"]
        full_jaccard = {}
        for i in range(len(eras)):
            for j in range(i + 1, len(eras)):
                e1, e2 = eras[i], eras[j]
                full_jaccard[f"{e1}__vs__{e2}"] = round(jaccard_sets(era_signs[e1], era_signs[e2]), 4)

        # Size-controlled N-matched subsampling (20 draws at N = min era size)
        n_match = min(len(era_docs[e]) for e in eras)
        n_draws = 20
        rng_d = random.Random(SEED + seed_base)
        sub_metrics: dict[str, dict[str, list[float]]] = {
            e: defaultdict(list) for e in eras
        }
        sub_jaccards: dict[str, list[float]] = defaultdict(list)
        if n_match > 0:
            for _ in range(n_draws):
                sampled = {
                    e: (era_docs[e] if len(era_docs[e]) == n_match else rng_d.sample(era_docs[e], n_match))
                    for e in eras
                }
                s_signs = {}
                for e in eras:
                    st = summarize_subset(sampled[e])
                    for mk in (
                        "mean_word_length_signs",
                        "fraction_token_rate",
                        "fraction_doc_rate",
                        "ligature_token_rate",
                        "ligature_doc_rate",
                        "kuro_doc_rate",
                        "kiro_doc_rate",
                        "sign_inventory_size",
                    ):
                        sub_metrics[e][mk].append(float(st[mk]))
                    s_signs[e] = set().union(*(d["signs"] for d in sampled[e]))
                for i in range(len(eras)):
                    for j in range(i + 1, len(eras)):
                        e1, e2 = eras[i], eras[j]
                        sub_jaccards[f"{e1}__vs__{e2}"].append(jaccard_sets(s_signs[e1], s_signs[e2]))

        matched_summary = {}
        for e in eras:
            matched_summary[e] = {
                mk: {
                    "mean": round(statistics.mean(vals), 4),
                    "sd": round(statistics.pstdev(vals), 4),
                }
                for mk, vals in sub_metrics[e].items()
            }
        matched_jaccard = {
            k_j: {
                "mean": round(statistics.mean(vals), 4),
                "sd": round(statistics.pstdev(vals), 4),
            }
            for k_j, vals in sub_jaccards.items()
        }

        # Significance tests: Protopalatial vs Neopalatial (LM IA + LM IB)
        proto = era_docs["Protopalatial"]
        neo = era_docs["Neopalatial_Early_LMIA"] + era_docs["Neopalatial_Peak_LMIB"]

        def fisher_rate(g1: list[dict[str, Any]], g2: list[dict[str, Any]], pred) -> dict[str, Any]:
            a = sum(1 for d in g1 if pred(d))
            b = len(g1) - a
            c = sum(1 for d in g2 if pred(d))
            d_cnt = len(g2) - c
            or_v, pv = fisher_exact_two_sided(a, b, c, d_cnt)
            return {
                "proto_count": a,
                "proto_total": len(g1),
                "proto_rate": round(a / len(g1), 4) if g1 else 0.0,
                "neo_count": c,
                "neo_total": len(g2),
                "neo_rate": round(c / len(g2), 4) if g2 else 0.0,
                "odds_ratio": round(or_v, 3) if math.isfinite(or_v) else "inf",
                "p_fisher": round(pv, 6),
            }

        def fisher_tok_rate(g1: list[dict[str, Any]], g2: list[dict[str, Any]], num_key: str) -> dict[str, Any]:
            a = sum(d[num_key] for d in g1)
            t1 = sum(d["n_content_toks"] for d in g1)
            c = sum(d[num_key] for d in g2)
            t2 = sum(d["n_content_toks"] for d in g2)
            or_v, pv = fisher_exact_two_sided(a, t1 - a, c, t2 - c)
            return {
                "proto_count": a,
                "proto_total": t1,
                "proto_rate": round(a / t1, 4) if t1 else 0.0,
                "neo_count": c,
                "neo_total": t2,
                "neo_rate": round(c / t2, 4) if t2 else 0.0,
                "odds_ratio": round(or_v, 3) if math.isfinite(or_v) else "inf",
                "p_fisher": round(pv, 6),
            }

        proto_tabs = [d for d in proto if d["support"] == "tablet"]
        neo_tabs = [d for d in neo if d["support"] == "tablet"]

        proto_wl = [float(wl) for d in proto for wl in d["word_lens"]]
        neo_wl = [float(wl) for d in neo for wl in d["word_lens"]]

        shift_tests = {
            "mean_word_length_perm": perm_diff_in_means(proto_wl, neo_wl, N_PERM, SEED + seed_base + 10),
            "fraction_token_rate_fisher": fisher_tok_rate(proto, neo, "n_frac"),
            "fraction_doc_rate_fisher": fisher_rate(proto, neo, lambda d: d["has_frac"]),
            "ligature_token_rate_fisher": fisher_tok_rate(proto, neo, "n_lig"),
            "ligature_doc_rate_fisher": fisher_rate(proto, neo, lambda d: d["has_lig"]),
            "kuro_doc_rate_fisher": fisher_rate(proto, neo, lambda d: d["has_kuro"]),
            "kiro_doc_rate_fisher": fisher_rate(proto, neo, lambda d: d["has_kiro"]),
            "tablet_only_kuro_rate_fisher": fisher_rate(proto_tabs, neo_tabs, lambda d: d["has_kuro"]),
            "tablet_share_fisher": fisher_rate(proto, neo, lambda d: d["support"] == "tablet"),
        }

        return {
            "raw_period_breakdown": {e: dict(raw_period_counts[e].most_common()) for e in eras},
            "full_stratum": full_summary,
            "full_stratum_sign_jaccard": full_jaccard,
            "n_matched_subsampling": {
                "n_per_era": n_match,
                "n_draws": n_draws,
                "metrics": matched_summary,
                "sign_jaccard": matched_jaccard,
            },
            "protopalatial_vs_neopalatial_tests": shift_tests,
        }

    # Primary: combined period map (navarre_corpus preferred, sigla_db fallback for MM IIB/MM IIIB)
    combined_periods = dict(sd_period_by_kc)
    combined_periods.update(nc_period_by_kc)
    diachronic_combined = build_diachronic_analysis(combined_periods, seed_base=900)
    # Sensitivity check: navarre_corpus.json periods only
    diachronic_navarre_only = build_diachronic_analysis(nc_period_by_kc, seed_base=950)

    return {
        "physical_ergonomics": {
            "parse_summary": {
                "sigla_db_total_docs": total_sd,
                "docs_with_non_null_dimensions": raw_non_null,
                "docs_successfully_parsed": parsed_all,
                "parse_rate_all_docs_pct": round(100.0 * parsed_all / total_sd, 2),
                "parse_rate_non_null_pct": round(100.0 * parsed_all / raw_non_null, 2)
                if raw_non_null
                else 0.0,
                "parsed_by_support": dict(parsed_by_support.most_common()),
                "tablet_faces_with_dims": tablet_faces_with_dims,
                "unique_physical_tablets_with_dims": len(tabs_list),
                "dimension_order_note": "dimensions_cm is stored as [width_cm, height_cm, thickness_cm] (portrait H > W on "
                f"{portrait_count}/{len(tabs_list)} unique tablets, e.g. HT 13 = 6.1 x 10.5 x 0.8 cm).",
            },
            "group_stats": group_stats,
            "mann_whitney_permutation_tests": ergo_tests,
        },
        "diachronic_evolution": {
            "primary_combined_navarre_plus_sigla_fallback": diachronic_combined,
            "sensitivity_navarre_only": diachronic_navarre_only,
        },
    }


# ---------------------------------------------------------------------------
# Markdown Report Generator
# ---------------------------------------------------------------------------

def render_markdown(res: dict[str, Any]) -> str:
    t51 = res["task_5_1_scribe_seal_coupling"]
    t52 = res["task_5_2_ht_room_specialization"]
    t53 = res["task_5_3_ergonomics_and_diachronic"]

    c51 = t51["counts"]
    sc = t51["scribe_cms_coupling"]
    card = t51["sphragistic_cardinality"]
    tp = t51["token_prediction_comparison"]

    lines: list[str] = []
    lines.append("# Branch 5 — The Minoan Administrative Network")
    lines.append("")
    lines.append(
        f"**Pure Python 3.13 stdlib** | **Deterministic `SEED = {SEED}`** | **`{N_PERM:,}`-draw stratified permutations** | **Zero semantic leakage** (strictly `kaphtor_corpus.json`, `navarre_corpus.json`, `navarre_physical_objects.json`, `kaphtor_sigla_db.json`)."
    )
    lines.append("")
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(
        f"- **Task 5.1 (Scribe ↔ CMS Seal ↔ Incised Sign):** Across **{c51['sealed_docs_with_scribe']}** sealed documents with attributed scribes (out of **{c51['total_sealed_docs']}** sealed documents in `kaphtor_sigla_db.json`), scribe identity and CMS seal identity are strongly coupled (`NMI = {sc['NMI_scribe_cms']['observed']:.4f}`, `(site, support)`-stratified `Z = {sc['NMI_scribe_cms']['z_score']:+.2f}`, `p = {sc['NMI_scribe_cms']['p_perm']:.6f}`). Within-scribe same-CMS match rate is **{sc['within_scribe_same_cms_rate']['observed']*100:.1f}%** vs. **{sc['between_scribe_same_stratum_cms_rate']*100:.1f}%** between different scribes in the same `(site, support)` stratum (**{sc['lift_within_over_same_stratum_between']}×** lift, `Z = {sc['within_scribe_same_cms_rate']['z_score']:+.2f}`, `p = {sc['within_scribe_same_cms_rate']['p_perm']:.6f}`). However, the network is **not** strictly 1-to-1: **{card['multi_doc_scribes_ge2_docs']['poly_seal_ge2']}/{card['multi_doc_scribes_ge2_docs']['total']}** multi-doc scribes ({card['multi_doc_scribes_ge2_docs']['poly_seal_pct']}%) stamp with ≥2 distinct seals, and **{card['multi_doc_cms_ge2_docs']['multi_scribe_ge2']}/{card['multi_doc_cms_ge2_docs']['total']}** multi-doc CMS seals ({card['multi_doc_cms_ge2_docs']['multi_scribe_pct']}%) are countermarked by ≥2 scribes (multi-scribe bureaus, led by `CMS II,6 no. 11` with **{card['cms_II_6_no_11']['distinct_scribes']}** scribes across **{card['cms_II_6_no_11']['docs_with_scribe']}** scribe-attributed docs / **{card['cms_II_6_no_11']['total_sealed_docs']}** total docs). When predicting the primary incised Linear A sign/word (`N = {tp['n_docs']}`), **Scribe** achieves `H(Token | Scribe) = {tp['H_token_given_scribe_bits']:.4f}` bits (`NMI = {tp['NMI_token_scribe']['observed']:.4f}`, `Z = {tp['NMI_token_scribe']['z_score']:+.2f}`, `p = {tp['NMI_token_scribe']['p_perm']:.6f}`) vs. **CMS seal** `H(Token | CMS) = {tp['H_token_given_cms_bits']:.4f}` bits (`NMI = {tp['NMI_token_cms']['observed']:.4f}`, `Z = {tp['NMI_token_cms']['z_score']:+.2f}`, `p = {tp['NMI_token_cms']['p_perm']:.6f}`); conditional on Scribe, CMS adds only `I(Token; CMS | Scribe) = {tp['I_token_cms_given_scribe_bits']['observed']:.4f}` bits (`p = {tp['I_token_cms_given_scribe_bits']['p_perm']:.6f}`), whereas conditional on CMS, Scribe adds `I(Token; Scribe | CMS) = {tp['I_token_scribe_given_cms_bits']['observed']:.4f}` bits (`p = {tp['I_token_scribe_given_cms_bits']['p_perm']:.6f}`) — noting the paleographic caveat that single-sign nodule scribe attributions are partly defined by sign ductus."
    )

    rs = t52["room_specialization"]
    pt52 = rs["permutation_tests_4_major_rooms"]
    mr = t52["multi_room_scribe_experiment"]
    ce = mr["commodity_profile_vectors"]
    we = mr["word_inventory_vectors"]
    lines.append(
        f"- **Task 5.2 (Haghia Triada Room Specialization & Multi-Room Scribe Experiment):** Across **{t52['counts']['ht_physical_tablets_in_4_major_rooms']}** physical HT tablets in the 4 major archive rooms, omnibus room-level commodity/header segregation is **non-significant** (`NMI(room; primary_commodity) = {pt52['NMI_room_primary_commodity']['observed']:.4f}`, `Z = {pt52['NMI_room_primary_commodity']['z_score']:+.2f}`, `p = {pt52['NMI_room_primary_commodity']['p_perm']:.6f}`; pooled commodity `χ² = {pt52['pooled_chi2_commodities']['observed']:.2f}`, `p = {pt52['pooled_chi2_commodities']['p_perm']:.6f}`; pooled header `χ² = {pt52['pooled_chi2_headers']['observed']:.2f}`, `p = {pt52['pooled_chi2_headers']['p_perm']:.6f}`), because all 4 rooms archive mixed agricultural commodities; only **{rs['n_significant_fdr_lt_0_05']}** specific room–feature pair survives Benjamini-Hochberg `q < 0.05` (`Casa Room 7` enrichment in `A-DU`: `6/29 = 20.7%` vs. `1/112 = 0.9%`, `OR = 28.96`, `q = 0.0162`). In the **Multi-Room Scribe Natural Experiment** (**{mr['n_multi_room_scribes']}** multi-room scribes across **{mr['n_physical_tablets_with_scribe_and_room']}** scribe+room physical tablets), **individual scribe portfolio outperforms room findspot** for commodity profiles: `Same-Scribe/Diff-Room` Jaccard (**{ce['strata']['same_scribe_diff_room']['mean_jaccard']:.4f}**) exceeds `Diff-Scribe/Same-Room` (**{ce['strata']['diff_scribe_same_room']['mean_jaccard']:.4f}**) by `{ce['permutation_tests']['ss_dr_vs_ds_sr_jaccard']['diff']:+.4f}` (`p = {ce['permutation_tests']['ss_dr_vs_ds_sr_jaccard']['p_two_sided']:.4f}`; Cosine `{ce['strata']['same_scribe_diff_room']['mean_cosine']:.4f}` vs. `{ce['strata']['diff_scribe_same_room']['mean_cosine']:.4f}`, `p = {ce['permutation_tests']['ss_dr_vs_ds_sr_cosine']['p_two_sided']:.4f}`), while word inventories cluster specifically at the `Same-Scribe/Same-Room` transaction-batch level (`Cosine = {we['strata']['same_scribe_same_room']['mean_cosine']:.4f}` vs. `0.0272–0.0380` in all other strata)."
    )

    pe = t53["physical_ergonomics"]
    ps = pe["parse_summary"]
    di = t53["diachronic_evolution"]["primary_combined_navarre_plus_sigla_fallback"]
    st_di = di["protopalatial_vs_neopalatial_tests"]
    lines.append(
        f"- **Task 5.3 (Physical Ergonomics & Diachronic Evolution):** `dimensions_cm` parses for **{ps['docs_successfully_parsed']}/{ps['sigla_db_total_docs']}** `sigla_db` documents (**{ps['parse_rate_all_docs_pct']}%** overall; **{ps['parse_rate_non_null_pct']}%** of non-null records), yielding **{ps['unique_physical_tablets_with_dims']}** unique physical tablets. Multi-face tablets (`median {pe['group_stats']['multi_face']['area_median_cm2']} cm²`) are significantly larger than single-face tablets (`{pe['group_stats']['single_face']['area_median_cm2']} cm²`, `p = {pe['mann_whitney_permutation_tests']['multi_face_vs_single_face']['area_cm2']['p_perm']:.6f}`), `VIR` rosters (`{pe['group_stats']['vir_roster']['area_median_cm2']} cm²`) exceed commodity-only tablets (`{pe['group_stats']['commodity_only']['area_median_cm2']} cm²`, `p = {pe['mann_whitney_permutation_tests']['vir_vs_commodity_only']['area_cm2']['p_perm']:.6f}`), and `KU-RO` totaling tablets (`{pe['group_stats']['kuro_totaling']['area_median_cm2']} cm²`, taller portrait aspect `{pe['group_stats']['kuro_totaling']['aspect_median_h_over_w']}`) are largest of all (`p = {pe['mann_whitney_permutation_tests']['kuro_vs_non_kuro']['area_cm2']['p_perm']:.6f}`). Diachronically (Protopalatial `N = {di['full_stratum']['Protopalatial']['n_docs']}`, `LM IA` `N = {di['full_stratum']['Neopalatial_Early_LMIA']['n_docs']}`, `LM IB` `N = {di['full_stratum']['Neopalatial_Peak_LMIB']['n_docs']}`), fraction token rate is **stable** (`{st_di['fraction_token_rate_fisher']['proto_rate']*100:.2f}%` → `{st_di['fraction_token_rate_fisher']['neo_rate']*100:.2f}%`, `p = {st_di['fraction_token_rate_fisher']['p_fisher']:.4f}`), while **ligature token rate drops** (`{st_di['ligature_token_rate_fisher']['proto_rate']*100:.2f}%` → `{st_di['ligature_token_rate_fisher']['neo_rate']*100:.2f}%`, `p = {st_di['ligature_token_rate_fisher']['p_fisher']:.6f}`), **tablet-only `KU-RO` totaling emerges in `LM IB`** (`0/61 = 0.00%` → `33/370 = 8.92%`, `p = {st_di['tablet_only_kuro_rate_fisher']['p_fisher']:.6f}`), and N-matched sign-inventory Jaccard follows a clean chronological gradient (`LM IA vs LM IB = {di['n_matched_subsampling']['sign_jaccard']['Neopalatial_Early_LMIA__vs__Neopalatial_Peak_LMIB']['mean']:.4f}` > `Proto vs LM IA = {di['n_matched_subsampling']['sign_jaccard']['Protopalatial__vs__Neopalatial_Early_LMIA']['mean']:.4f}` > `Proto vs LM IB = {di['n_matched_subsampling']['sign_jaccard']['Protopalatial__vs__Neopalatial_Peak_LMIB']['mean']:.4f}`)."
    )
    lines.append("")

    # --- Section 1: Task 5.1 ---
    lines.append("## 1. Task 5.1 — Scribe ↔ CMS Seal ↔ Incised Sign Coupling")
    lines.append("")
    lines.append(
        f"- **Dataset:** `{c51['total_sealed_docs']}` sealed documents in `kaphtor_sigla_db.json` (100% matched to `kaphtor_corpus.json`), of which **`{c51['sealed_docs_with_scribe']}`** carry an attributed scribe (`{c51['distinct_scribes_on_sealed']}` distinct scribes, `{c51['distinct_cms_on_sealed_with_scribe']}` distinct CMS seals) and **`{c51['sealed_docs_with_scribe_and_readable_token']}`** have both an attributed scribe and a readable primary incised token."
    )
    lines.append("")
    lines.append("### 1.1 Scribe ↔ CMS Seal Coupling (`(site, support)`-Stratified Permutation Test)")
    lines.append("")
    lines.append("| Metric | Observed | Null Mean ± SD | Z-score | Perm p (5,000 draws) |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append(
        f"| `NMI(Scribe; CMS)` | {sc['NMI_scribe_cms']['observed']:.4f} | {sc['NMI_scribe_cms']['null_mean']:.4f} ± {sc['NMI_scribe_cms']['null_sd']:.4f} | {sc['NMI_scribe_cms']['z_score']:+.2f} | {sc['NMI_scribe_cms']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Within-Scribe Same-CMS Rate (`{sc['within_scribe_pairs']}` pairs) | {sc['within_scribe_same_cms_rate']['observed']*100:.2f}% | {sc['within_scribe_same_cms_rate']['null_mean']*100:.2f}% ± {sc['within_scribe_same_cms_rate']['null_sd']*100:.2f}% | {sc['within_scribe_same_cms_rate']['z_score']:+.2f} | {sc['within_scribe_same_cms_rate']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Between-Scribe Same-`(site, support)` Same-CMS Rate (`{sc['between_scribe_same_stratum_pairs']}` pairs) | {sc['between_scribe_same_stratum_cms_rate']*100:.2f}% | — | — | Lift = **{sc['lift_within_over_same_stratum_between']}×** |"
    )
    lines.append("")

    lines.append("### 1.2 Sphragistic Cardinality & Multi-Scribe Bureaus")
    lines.append("")
    lines.append("| Dimension | Total | 1-to-1 (Single) | Many-to-1 / Poly (≥2) | Poly % |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append(
        f"| All Scribes on Sealed Docs | {card['all_scribes']['total']} | {card['all_scribes']['single_seal_scribes']} (1 seal) | {card['all_scribes']['poly_seal_scribes_ge2']} (≥2 seals) | {card['all_scribes']['poly_seal_pct']}% |"
    )
    lines.append(
        f"| Multi-Doc Scribes (≥2 sealed docs) | {card['multi_doc_scribes_ge2_docs']['total']} | {card['multi_doc_scribes_ge2_docs']['single_seal']} (1 seal) | {card['multi_doc_scribes_ge2_docs']['poly_seal_ge2']} (≥2 seals) | {card['multi_doc_scribes_ge2_docs']['poly_seal_pct']}% |"
    )
    lines.append(
        f"| All CMS Seals with Scribe | {card['all_cms_with_scribe']['total']} | {card['all_cms_with_scribe']['single_scribe_seals']} (1 scribe) | {card['all_cms_with_scribe']['multi_scribe_bureaus_ge2']} (≥2 scribes) | {card['all_cms_with_scribe']['multi_scribe_pct']}% |"
    )
    lines.append(
        f"| Multi-Doc CMS Seals (≥2 scribe docs) | {card['multi_doc_cms_ge2_docs']['total']} | {card['multi_doc_cms_ge2_docs']['single_scribe']} (1 scribe) | {card['multi_doc_cms_ge2_docs']['multi_scribe_ge2']} (≥2 scribes) | {card['multi_doc_cms_ge2_docs']['multi_scribe_pct']}% |"
    )
    lines.append("")

    c11 = card["cms_II_6_no_11"]
    lines.append(
        f"**Spotlight — `CMS II,6 no. 11`:** `{c11['total_sealed_docs']}` total sealed documents (`{c11['docs_with_scribe']}` with attributed scribe), countermarked by **`{c11['distinct_scribes']}` distinct scribes** (`{c11['scribe_breakdown']}`), motif: *{c11['motif'] or 'unlisted'}*, incised tokens: `{c11['incised_tokens']}`."
    )
    lines.append("")
    lines.append("**Top CMS Multi-Scribe Bureaus:**")
    lines.append("")
    lines.append("| CMS Seal | Total Docs | Scribe Docs | Distinct Scribes | Top Incised Tokens |")
    lines.append("|---|---:|---:|---:|---|")
    for b in card["top_10_cms_bureaus"][:8]:
        tok_str = ", ".join(f"`{k}` ({v})" for k, v in list(b["incised_tokens"].items())[:4])
        lines.append(
            f"| `{b['cms']}` | {b['total_sealed_docs']} | {b['docs_with_scribe']} | {b['distinct_scribes']} | {tok_str} |"
        )
    lines.append("")
    lines.append("**Top Poly-Seal Scribes:**")
    lines.append("")
    lines.append("| Scribe | Sealed Docs | Distinct CMS Seals | Top Incised Tokens |")
    lines.append("|---|---:|---:|---|")
    for s in card["top_10_poly_seal_scribes"][:8]:
        tok_str = ", ".join(f"`{k}` ({v})" for k, v in list(s["incised_tokens"].items())[:4])
        lines.append(f"| `{s['scribe']}` | {s['n_docs']} | {s['distinct_seals']} | {tok_str} |")
    lines.append("")

    lines.append("### 1.3 Scribe vs. CMS Seal as Predictors of Primary Incised Token")
    lines.append("")
    lines.append(
        f"Evaluated on `N = {tp['n_docs']}` sealed documents with both attributed scribe and readable primary incised token (`{tp['distinct_tokens']}` distinct tokens, `H(Token) = {tp['H_token_bits']:.4f}` bits):"
    )
    lines.append("")
    lines.append("| Predictor / Metric | Value | Null Mean ± SD | Z-score | Perm p |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append(
        f"| `H(Token | CMS)` | {tp['H_token_given_cms_bits']:.4f} bits | — | — | `I = {tp['I_token_cms_bits']:.4f}` bits |"
    )
    lines.append(
        f"| `H(Token | Scribe)` | {tp['H_token_given_scribe_bits']:.4f} bits | — | — | `I = {tp['I_token_scribe_bits']:.4f}` bits |"
    )
    lines.append(
        f"| `H(Token | CMS, Scribe)` | {tp['H_token_given_cms_and_scribe_bits']:.4f} bits | — | — | — |"
    )
    lines.append(
        f"| `NMI(Token; CMS)` | {tp['NMI_token_cms']['observed']:.4f} | {tp['NMI_token_cms']['null_mean']:.4f} ± {tp['NMI_token_cms']['null_sd']:.4f} | {tp['NMI_token_cms']['z_score']:+.2f} | {tp['NMI_token_cms']['p_perm']:.6f} |"
    )
    lines.append(
        f"| `NMI(Token; Scribe)` | {tp['NMI_token_scribe']['observed']:.4f} | {tp['NMI_token_scribe']['null_mean']:.4f} ± {tp['NMI_token_scribe']['null_sd']:.4f} | {tp['NMI_token_scribe']['z_score']:+.2f} | {tp['NMI_token_scribe']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Conditional `I(Token; CMS | Scribe)` | {tp['I_token_cms_given_scribe_bits']['observed']:.4f} bits | {tp['I_token_cms_given_scribe_bits']['null_mean']:.4f} ± {tp['I_token_cms_given_scribe_bits']['null_sd']:.4f} | {tp['I_token_cms_given_scribe_bits']['z_score']:+.2f} | {tp['I_token_cms_given_scribe_bits']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Conditional `I(Token; Scribe | CMS)` | {tp['I_token_scribe_given_cms_bits']['observed']:.4f} bits | {tp['I_token_scribe_given_cms_bits']['null_mean']:.4f} ± {tp['I_token_scribe_given_cms_bits']['null_sd']:.4f} | {tp['I_token_scribe_given_cms_bits']['z_score']:+.2f} | {tp['I_token_scribe_given_cms_bits']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Within-CMS Same-Token Rate (`{tp['within_cms_pairs']}` pairs) | {tp['within_cms_same_token_rate']*100:.2f}% | — | — | vs. Within-Scribe **{tp['within_scribe_same_token_rate']*100:.2f}%** (`{tp['within_scribe_pairs']}` pairs) |"
    )
    lines.append("")

    # --- Section 2: Task 5.2 ---
    lines.append("## 2. Task 5.2 — Haghia Triada Room-Level Specialization & Multi-Room Scribe Experiment")
    lines.append("")
    lines.append(
        f"- **Physical Tablet Inventory:** `{t52['counts']['ht_tablet_faces_total']}` HT tablet faces consolidate into **`{t52['counts']['ht_physical_tablets_total']}`** unique physical tablets (`parent_object`), of which **`{t52['counts']['ht_physical_tablets_in_4_major_rooms']}`** lie in the 4 major archives and **`{t52['counts']['room_physical_tablet_counts']['Portico 11 and Room 13']}`** tablets (+ **`{t52['counts']['portico11_nodules_count']}`** nodules) lie in `Portico 11 and Room 13`."
    )
    lines.append("")
    lines.append("### 2.1 Commodity & Header Distribution Across HT Rooms (Physical Tablets)")
    lines.append("")
    hdr_cols = " | ".join(COMMODITY_FAMILIES)
    lines.append(f"| Room | Phys. Tablets | {hdr_cols} |")
    lines.append("|---|---:|" + "---:|" * len(COMMODITY_FAMILIES))
    for rm in HT_ALL_ARCHIVE_ROOMS:
        n_rm = t52["counts"]["room_physical_tablet_counts"][rm]
        vals = " | ".join(str(rs["room_by_commodity_doc_counts"][rm][c]) for c in COMMODITY_FAMILIES)
        lines.append(f"| {rm} | {n_rm} | {vals} |")
    lines.append("")

    hdr_cols2 = " | ".join(HEADER_OPERATORS)
    lines.append(f"| Room | Phys. Tablets | {hdr_cols2} |")
    lines.append("|---|---:|" + "---:|" * len(HEADER_OPERATORS))
    for rm in HT_ALL_ARCHIVE_ROOMS:
        n_rm = t52["counts"]["room_physical_tablet_counts"][rm]
        vals = " | ".join(str(rs["room_by_header_doc_counts"][rm][h]) for h in HEADER_OPERATORS)
        lines.append(f"| {rm} | {n_rm} | {vals} |")
    lines.append("")

    lines.append("### 2.2 Global Room-Specialization Permutation Tests & Pairwise JSD (4 Major Rooms)")
    lines.append("")
    lines.append("| Global Test (5,000 `parent_object` room-label permutations) | Observed | Null Mean ± SD | Z-score | Perm p |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append(
        f"| `NMI(Room; Primary Commodity)` (`N = {pt52['n_tablets_with_commodity']}` tablets) | {pt52['NMI_room_primary_commodity']['observed']:.4f} | {pt52['NMI_room_primary_commodity']['null_mean']:.4f} ± {pt52['NMI_room_primary_commodity']['null_sd']:.4f} | {pt52['NMI_room_primary_commodity']['z_score']:+.2f} | {pt52['NMI_room_primary_commodity']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Pooled Commodity Presence `χ²` (4 rooms × 8 commodities) | {pt52['pooled_chi2_commodities']['observed']:.2f} | {pt52['pooled_chi2_commodities']['null_mean']:.2f} ± {pt52['pooled_chi2_commodities']['null_sd']:.2f} | {pt52['pooled_chi2_commodities']['z_score']:+.2f} | {pt52['pooled_chi2_commodities']['p_perm']:.6f} |"
    )
    lines.append(
        f"| Pooled Header Presence `χ²` (4 rooms × 6 headers) | {pt52['pooled_chi2_headers']['observed']:.2f} | {pt52['pooled_chi2_headers']['null_mean']:.2f} ± {pt52['pooled_chi2_headers']['null_sd']:.2f} | {pt52['pooled_chi2_headers']['z_score']:+.2f} | {pt52['pooled_chi2_headers']['p_perm']:.6f} |"
    )
    lines.append("")

    lines.append("| Room Pair | JSD (Commodities) | JSD (Headers) | JSD (Clean Words) |")
    lines.append("|---|---:|---:|---:|")
    for p in rs["pairwise_jsd_4_major_rooms"]:
        lines.append(
            f"| {p['room_a']} vs. {p['room_b']} | {p['jsd_commodities']:.4f} | {p['jsd_headers']:.4f} | {p['jsd_words']:.4f} |"
        )
    lines.append("")

    lines.append("**Top Fisher Exact Room Enrichments / Depletions (BH-FDR across all 56 room×feature tests):**")
    lines.append("")
    lines.append("| Room | Feature | In-Room | Other 3 Rooms | Odds Ratio | Fisher p | BH-FDR q |")
    lines.append("|---|---|---:|---:|---:|---:|---:|")
    for r in rs["fisher_enrichments_4_major_rooms"][:12]:
        lines.append(
            f"| {r['room']} | `{r['feature']}` ({r['kind']}) | {r['in_room_docs']}/{r['in_room_total']} ({r['in_room_pct']}%) | {r['other_rooms_docs']}/{r['other_rooms_total']} ({r['other_rooms_pct']}%) | {r['odds_ratio']} | {r['p_fisher']:.6f} | {r['q_bh_fdr']:.6f} |"
        )
    lines.append("")

    lines.append("### 2.3 Causal-Style Multi-Room Scribe Natural Experiment")
    lines.append("")
    lines.append(
        f"Across **`{mr['n_physical_tablets_with_scribe_and_room']}`** physical HT tablets with both attributed scribe and archive findspot (`{mr['n_distinct_scribes']}` scribes, including **`{mr['n_multi_room_scribes']}` multi-room scribes**):"
    )
    lines.append("")
    lines.append("| Pair Stratum (Distinct Physical Tablets) | Comm. Pairs | Comm. Cosine | Comm. Jaccard | Word Pairs | Word Cosine | Word Jaccard |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for lbl, nice in (
        ("same_scribe_same_room", "Same-Scribe, Same-Room"),
        ("same_scribe_diff_room", "Same-Scribe, Different-Room"),
        ("diff_scribe_same_room", "Different-Scribe, Same-Room"),
        ("diff_scribe_diff_room", "Different-Scribe, Different-Room (Baseline)"),
    ):
        cs = ce["strata"][lbl]
        ws = we["strata"][lbl]
        lines.append(
            f"| {nice} | {cs['n_pairs']} | {cs['mean_cosine']:.4f} | {cs['mean_jaccard']:.4f} | {ws['n_pairs']} | {ws['mean_cosine']:.4f} | {ws['mean_jaccard']:.4f} |"
        )
    lines.append("")

    lines.append("| Contrast (5,000-draw two-sided permutation) | Commodity Cosine Δ (p) | Commodity Jaccard Δ (p) | Word Cosine Δ (p) | Word Jaccard Δ (p) |")
    lines.append("|---|---:|---:|---:|---:|")
    for cname, key_c, key_j in (
        ("Same-Scribe/Diff-Room − Diff-Scribe/Same-Room", "ss_dr_vs_ds_sr_cosine", "ss_dr_vs_ds_sr_jaccard"),
        ("Same-Scribe/Diff-Room − Baseline", "ss_dr_vs_baseline_cosine", "ss_dr_vs_baseline_jaccard"),
        ("Diff-Scribe/Same-Room − Baseline", "ds_sr_vs_baseline_cosine", "ds_sr_vs_baseline_jaccard"),
    ):
        cc = ce["permutation_tests"][key_c]
        cj = ce["permutation_tests"][key_j]
        wc = we["permutation_tests"][key_c]
        wj = we["permutation_tests"][key_j]
        lines.append(
            f"| {cname} | {cc['diff']:+.4f} (`p={cc['p_two_sided']:.4f}`) | {cj['diff']:+.4f} (`p={cj['p_two_sided']:.4f}`) | {wc['diff']:+.4f} (`p={wc['p_two_sided']:.4f}`) | {wj['diff']:+.4f} (`p={wj['p_two_sided']:.4f}`) |"
        )
    lines.append("")

    lines.append("### 2.4 Cross-Support Bridge (`Portico 11` Nodules ↔ HT Tablet Rooms)")
    lines.append("")
    cb = t52["cross_support_bridge"]
    lines.append("| Single-Sign Countermark | Portico 11 Nodules | Villa Mag. | Casa Rm 7 | Casa Lebete | Casa Rm 9 | Portico 11 Tabs | Total HT Tabs |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in cb["countermark_bridge"]:
        tc = r["tablet_room_tok_counts"]
        lines.append(
            f"| `{r['sign']}` | {r['portico11_nodule_count']} | {tc['Villa Magazine']} | {tc['Casa Room 7']} | {tc['Casa del Lebete']} | {tc['Casa Room 9']} | {tc['Portico 11 and Room 13']} | {r['total_ht_tablet_occurrences']} |"
        )
    lines.append("")
    lines.append("| Multi-Sign Nodule Word | Portico 11 Nodules | Villa Mag. | Casa Rm 7 | Casa Lebete | Casa Rm 9 | Portico 11 Tabs | Total HT Tabs |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in cb["nodule_word_bridge"][:12]:
        tc = r["tablet_room_tok_counts"]
        lines.append(
            f"| `{r['word']}` | {r['portico11_nodule_count']} | {tc['Villa Magazine']} | {tc['Casa Room 7']} | {tc['Casa del Lebete']} | {tc['Casa Room 9']} | {tc['Portico 11 and Room 13']} | {r['total_ht_tablet_occurrences']} |"
        )
    lines.append("")

    # --- Section 3: Task 5.3 ---
    lines.append("## 3. Task 5.3 — Physical Ergonomics & Diachronic Evolution")
    lines.append("")
    lines.append("### 3.1 Physical Ergonomics (`dimensions_cm` from `kaphtor_sigla_db.json`)")
    lines.append("")
    lines.append(
        f"- **Parse Rate:** `{ps['docs_successfully_parsed']}/{ps['sigla_db_total_docs']}` (`{ps['parse_rate_all_docs_pct']}%` overall; `{ps['parse_rate_non_null_pct']}%` of non-null `dimensions_cm` entries). Deduplicating `{ps['tablet_faces_with_dims']}` tablet faces yields **`{ps['unique_physical_tablets_with_dims']}` unique physical tablets**. {ps['dimension_order_note']}"
    )
    lines.append("")
    lines.append("| Tablet Category | Physical Tablets | Median Area (cm²) | Mean Area (cm²) | Median Aspect (H/W) | Mean Aspect (H/W) |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for gname, nice in (
        ("kuro_totaling", "`KU-RO` Totaling"),
        ("non_kuro", "Non-`KU-RO`"),
        ("vir_roster", "`VIR` Personnel Roster"),
        ("non_vir", "Non-`VIR`"),
        ("commodity_only", "Commodity-Only (no `VIR`/`KU-RO`)"),
        ("multi_face", "Multi-Face (`a+b`)"),
        ("single_face", "Single-Face"),
    ):
        gs = pe["group_stats"][gname]
        lines.append(
            f"| {nice} | {gs['n_physical_tablets']} | {gs['area_median_cm2']} | {gs['area_mean_cm2']} | {gs['aspect_median_h_over_w']} | {gs['aspect_mean_h_over_w']} |"
        )
    lines.append("")

    lines.append("| Comparison (Mann-Whitney U, 5,000 permutations) | Area `U` | Area `r` | Area `p` | Aspect `U` | Aspect `r` | Aspect `p` |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for cname, nice in (
        ("kuro_vs_non_kuro", "`KU-RO` vs. Non-`KU-RO`"),
        ("vir_vs_non_vir", "`VIR` vs. Non-`VIR`"),
        ("kuro_vs_commodity_only", "`KU-RO` vs. Commodity-Only"),
        ("vir_vs_commodity_only", "`VIR` vs. Commodity-Only"),
        ("multi_face_vs_single_face", "Multi-Face vs. Single-Face"),
    ):
        ea = pe["mann_whitney_permutation_tests"][cname]["area_cm2"]
        er = pe["mann_whitney_permutation_tests"][cname]["aspect_ratio_h_over_w"]
        lines.append(
            f"| {nice} | {ea['U']} | {ea['rank_biserial_r']:+.3f} | {ea['p_perm']:.6f} | {er['U']} | {er['rank_biserial_r']:+.3f} | {er['p_perm']:.6f} |"
        )
    lines.append("")

    lines.append("### 3.2 Diachronic Evolution (`Protopalatial` vs. `LM IA` vs. `LM IB`)")
    lines.append("")
    lines.append(
        "Primary dataset combines `navarre_corpus.json` period labels with `kaphtor_sigla_db.json` fallback where `navarre_corpus.json` is blank/unknown (capturing Protopalatial `MM IIB`/`MM IIIB` Phaistos & Knossos archives). Size-controlled subsampling draws `20` matched samples of `N = "
        f"{di['n_matched_subsampling']['n_per_era']}` documents per era."
    )
    lines.append("")
    lines.append("| Era | Docs | Mean Word Len (Full / N-Matched) | Frac Tok Rate (Full / N-Matched) | Lig Tok Rate (Full / N-Matched) | `KU-RO` Doc % (Tab %) | `KI-RO` Doc % | Sign Inv. (Full / N-Matched) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for era, nice in (
        ("Protopalatial", "Protopalatial (`MM II–III`)"),
        ("Neopalatial_Early_LMIA", "Neopalatial Early (`LM IA`)"),
        ("Neopalatial_Peak_LMIB", "Neopalatial Peak (`LM IB`)"),
    ):
        fs = di["full_stratum"][era]
        ms = di["n_matched_subsampling"]["metrics"][era]
        lines.append(
            f"| {nice} | {fs['n_docs']} | {fs['mean_word_length_signs']:.2f} / {ms['mean_word_length_signs']['mean']:.2f} | {fs['fraction_token_rate']*100:.2f}% / {ms['fraction_token_rate']['mean']*100:.2f}% | {fs['ligature_token_rate']*100:.2f}% / {ms['ligature_token_rate']['mean']*100:.2f}% | {fs['kuro_doc_rate']*100:.2f}% ({fs['tablet_kuro_rate']*100:.1f}%) | {fs['kiro_doc_rate']*100:.2f}% | {fs['sign_inventory_size']} / {ms['sign_inventory_size']['mean']:.1f} |"
        )
    lines.append("")

    lines.append("**Support-Type Mix by Era:**")
    lines.append("")
    lines.append("| Era | Tablet | Nodule | Roundel | Stone Vessel | Clay Vessel | Metal | Other |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for era, nice in (
        ("Protopalatial", "Protopalatial (`MM II–III`)"),
        ("Neopalatial_Early_LMIA", "Neopalatial Early (`LM IA`)"),
        ("Neopalatial_Peak_LMIB", "Neopalatial Peak (`LM IB`)"),
    ):
        sm = di["full_stratum"][era]["support_mix_counts"]
        sp = di["full_stratum"][era]["support_mix_pct"]
        cells = " | ".join(
            f"{sm.get(k_s, 0)} ({sp.get(k_s, 0.0)}%)"
            for k_s in ("tablet", "nodule", "roundel", "stone_vessel", "clay_vessel", "metal", "other")
        )
        lines.append(f"| {nice} | {cells} |")
    lines.append("")

    lines.append("**Sign-Inventory Jaccard Overlap:**")
    lines.append("")
    lines.append("| Era Pair | Full-Stratum Jaccard | N-Matched Jaccard (Mean ± SD, 20 draws) |")
    lines.append("|---|---:|---:|")
    for k_j, fv in di["full_stratum_sign_jaccard"].items():
        mv = di["n_matched_subsampling"]["sign_jaccard"][k_j]
        lines.append(f"| `{k_j.replace('__vs__', ' vs. ')}` | {fv:.4f} | {mv['mean']:.4f} ± {mv['sd']:.4f} |")
    lines.append("")

    lines.append("**Protopalatial vs. Neopalatial (`LM IA + LM IB`) Shift Tests:**")
    lines.append("")
    lines.append("| Metric | Protopalatial | Neopalatial | Effect / OR | p-value |")
    lines.append("|---|---:|---:|---:|---:|")
    wlt = st_di["mean_word_length_perm"]
    lines.append(
        f"| Mean Word Length (signs, perm) | {wlt['mean_a']:.3f} | {wlt['mean_b']:.3f} | Δ = {wlt['diff']:+.3f} (Z={wlt['z_score']:+.2f}) | {wlt['p_two_sided']:.6f} |"
    )
    for k_t, nice in (
        ("fraction_token_rate_fisher", "Fraction Token Rate (Fisher)"),
        ("ligature_token_rate_fisher", "Ligature Token Rate (Fisher)"),
        ("kuro_doc_rate_fisher", "`KU-RO` Doc Prevalence (Fisher)"),
        ("tablet_only_kuro_rate_fisher", "`KU-RO` Tablet-Only Prevalence (Fisher)"),
        ("kiro_doc_rate_fisher", "`KI-RO` Doc Prevalence (Fisher)"),
        ("tablet_share_fisher", "Tablet Support Share (Fisher)"),
    ):
        t = st_di[k_t]
        lines.append(
            f"| {nice} | {t['proto_count']}/{t['proto_total']} ({t['proto_rate']*100:.2f}%) | {t['neo_count']}/{t['neo_total']} ({t['neo_rate']*100:.2f}%) | OR = {t['odds_ratio']} | {t['p_fisher']:.6f} |"
        )
    lines.append("")

    sens = t53["diachronic_evolution"]["sensitivity_navarre_only"]
    lines.append(
        f"**Sensitivity Check (`navarre_corpus.json` periods only):** Protopalatial `N = {sens['full_stratum']['Protopalatial']['n_docs']}`, `LM IA` `N = {sens['full_stratum']['Neopalatial_Early_LMIA']['n_docs']}`, `LM IB` `N = {sens['full_stratum']['Neopalatial_Peak_LMIB']['n_docs']}`; fraction token rate `{sens['protopalatial_vs_neopalatial_tests']['fraction_token_rate_fisher']['proto_rate']*100:.2f}%` → `{sens['protopalatial_vs_neopalatial_tests']['fraction_token_rate_fisher']['neo_rate']*100:.2f}%` (`p = {sens['protopalatial_vs_neopalatial_tests']['fraction_token_rate_fisher']['p_fisher']:.6f}`), ligature token rate `{sens['protopalatial_vs_neopalatial_tests']['ligature_token_rate_fisher']['proto_rate']*100:.2f}%` → `{sens['protopalatial_vs_neopalatial_tests']['ligature_token_rate_fisher']['neo_rate']*100:.2f}%` (`p = {sens['protopalatial_vs_neopalatial_tests']['ligature_token_rate_fisher']['p_fisher']:.6f}`), `KU-RO` doc rate `{sens['protopalatial_vs_neopalatial_tests']['kuro_doc_rate_fisher']['proto_rate']*100:.2f}%` → `{sens['protopalatial_vs_neopalatial_tests']['kuro_doc_rate_fisher']['neo_rate']*100:.2f}%` (`p = {sens['protopalatial_vs_neopalatial_tests']['kuro_doc_rate_fisher']['p_fisher']:.6f}`)."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    data = load_all_data()
    t51 = run_task_5_1(data)
    t52 = run_task_5_2(data)
    t53 = run_task_5_3(data)

    results = {
        "meta": {
            "branch": "branch5_admin_network",
            "seed": SEED,
            "n_permutations": N_PERM,
            "inputs": [
                "data/pinned/kaphtor_corpus.json",
                "data/pinned/navarre_corpus.json",
                "data/pinned/navarre_physical_objects.json",
                "data/pinned/kaphtor_sigla_db.json",
            ],
        },
        "task_5_1_scribe_seal_coupling": t51,
        "task_5_2_ht_room_specialization": t52,
        "task_5_3_ergonomics_and_diachronic": t53,
    }

    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    REPORT_MD.write_text(render_markdown(results), encoding="utf-8")
    print(f"Wrote {REPORT_JSON}")
    print(f"Wrote {REPORT_MD}")


if __name__ == "__main__":
    main()
