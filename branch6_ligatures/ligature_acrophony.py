#!/usr/bin/env python3
"""
Branch 6 — Minoan Ligature Anatomy, Acrophony & Metrology
Pure Python 3.13 stdlib ONLY. Deterministic seed = 20261203.
Zero semantic leakage: reads only pinned structural corpus files and branch4a roles.
"""

from __future__ import annotations

import collections
import fractions
import json
import math
import pathlib
import random
import re
import statistics
import unicodedata
from typing import Any

SEED = 20261203
BASE_DIR = pathlib.Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
REPORTS_DIR = BASE_DIR / "reports"

# =============================================================================
# 1. Normalization & Sign Inventories
# =============================================================================

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
SUPERSCRIPT_MAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")

# Clean Linear A syllabograms (normalized ASCII uppercase)
SYLLABOGRAMS = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JI", "JO", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU", "PA3", "PA2",
    "QA", "QE", "QI", "QO", "QU", "QA2",
    "RA", "RE", "RI", "RO", "RU", "RA2", "RA3",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "TA2",
    "WA", "WE", "WI", "WO", "WU",
    "ZA", "ZE", "ZI", "ZO", "ZU",
    "NWA", "PU2", "AU", "AI", "DWE", "DWO", "PTE", "TWO", "RYA", "TYA",
}

# Dual-role signs appearing both as syllabograms and as fractions
DUAL_ROLE_AE = {"A", "E"}

# Unambiguous Linear A fraction signs (plus E in primary metrological class)
UNAMBIGUOUS_FRACTIONS = {
    "B", "D", "F", "H", "J", "K", "L", "L2", "L3", "L4", "L6",
    "W", "X", "Y", "DD", "BB", "JE", "ABB", "QIf", "Ω", "OMEGA",
}
PRIMARY_FRACTIONS = UNAMBIGUOUS_FRACTIONS | {"E"}

# Commodity / administrative logogram bases (including vessel *40x and *30x logograms)
COMMODITY_BASES = {
    "OLE", "GRA", "CYP", "VIN", "VINb", "OLIV", "*OLIV", "FIC", "NI",
    "VIR", "MUL", "OVIS", "CAP", "CAPm", "CAPf", "SUS", "BOS", "BOSm", "BOSf",
    "HIDE", "TELA", "LANA", "AES", "AUR", "AROM", "FAR", "HORD",
    "*303", "*304", "*306", "*307", "*308", "*316", "*318", "*330", "*341",
    "*401", "*402", "*404", "*405", "*406", "*406VAS", "*407", "*408",
    "*409", "*410", "*411", "*412", "*412VAS", "*413", "*414", "*415",
    "*416", "*417", "*418",
}

BARE_CORE_COMMODITIES = {"GRA", "OLE", "CYP", "VIN", "OLIV"}

# Corazza et al. (2020) H16/A24 baseline for Linear A fraction Unicode codepoints U+10740..U+10755
CORAZZA_CP_FRACTIONS: dict[int, fractions.Fraction] = {
    0x10740: fractions.Fraction(1, 24),   # A701 A  (A24)
    0x10741: fractions.Fraction(1, 5),    # A702 B
    0x10742: fractions.Fraction(1, 6),    # A703 D
    0x10743: fractions.Fraction(1, 4),    # A704 E
    0x10744: fractions.Fraction(1, 8),    # A705 F
    0x10745: fractions.Fraction(1, 16),   # A706 H  (H16)
    0x10746: fractions.Fraction(1, 2),    # A707 J
    0x10747: fractions.Fraction(1, 10),   # A708 K
    0x10748: fractions.Fraction(1, 12),   # A709 L
    0x10749: fractions.Fraction(1, 20),   # A709-2 L2
    0x1074A: fractions.Fraction(1, 30),   # A709-3 L3
    0x1074B: fractions.Fraction(1, 40),   # A709-4 L4
    0x1074C: fractions.Fraction(1, 60),   # A709-6 L6
    0x1074D: fractions.Fraction(1, 12),   # A710 W
    0x1074E: fractions.Fraction(1, 12),   # A711 X
    0x1074F: fractions.Fraction(1, 24),   # A712 Y
    0x10750: fractions.Fraction(1, 12),   # A713 OMEGA
    0x10751: fractions.Fraction(11, 24),  # A714 ABB (1/24 + 2/5 ~ 11/24)
    0x10752: fractions.Fraction(2, 5),    # A715 BB
    0x10753: fractions.Fraction(1, 3),    # A717 DD (2 * 1/6)
    0x10754: fractions.Fraction(3, 8),    # A726 EYYY
    0x10755: fractions.Fraction(3, 4),    # A732 JE (1/2 + 1/4)
}

ASCII_FRACTION_VALUES: dict[str, fractions.Fraction] = {
    "J": fractions.Fraction(1, 2),
    "JE": fractions.Fraction(3, 4),
    "E": fractions.Fraction(1, 4),
    "B": fractions.Fraction(1, 5),
    "D": fractions.Fraction(1, 6),
    "F": fractions.Fraction(1, 8),
    "K": fractions.Fraction(1, 10),
    "L": fractions.Fraction(1, 12),
    "H": fractions.Fraction(1, 16),
    "L2": fractions.Fraction(1, 20),
    "A": fractions.Fraction(1, 24),
    "W": fractions.Fraction(1, 12),
    "X": fractions.Fraction(1, 12),
}


def norm_subscripts(s: str) -> str:
    return s.translate(SUBSCRIPT_MAP)


def strip_editorial_brackets(s: str) -> str:
    # Remove outer/edge editorial brackets like [[...]], [...], ]..., ...[
    # while preserving interior [?] or [ ] damage markers.
    s = s.strip()
    s = s.replace("\U0001076b", "")
    # Protect [?] and [ ] temporarily
    s = s.replace("[?]", "<<<Q>>>").replace("[ ]", "<<<S>>>")
    s = s.replace("[[", "").replace("]]", "").replace("[", "").replace("]", "")
    s = s.replace("<<<Q>>>", "[?]").replace("<<<S>>>", "[ ]")
    return s.strip()


def normalize_base_label(b: str) -> str:
    if b == "*OLIV":
        return "OLIV"
    return b


def parse_ligature_token(raw_token: str) -> dict[str, Any]:
    """
    Parse a `+`-containing token from kaphtor_corpus transliteratedWords into:
    (canonical_form, base, modifiers, has_damage, raw_token, tax_class, dual_role_AE).
    """
    normed = norm_subscripts(str(raw_token))
    cleaned = strip_editorial_brackets(normed)
    has_damage = ("[?]" in cleaned) or ("[ ]" in cleaned)

    # Some tokens have hyphenated prefix/suffix around a ligature (e.g., PA-OLE+MI, TE-GRA+F,
    # *307+*307-GRA+QE, VIR+KA-VIN, A-KA-...-VIR+[?]-ZA).
    # Extract the `+`-containing segment(s). If multiple `+`-segments exist (only `*307+*307-GRA+QE`),
    # prioritize a commodity-bearing `+`-segment as primary, else the first `+`-segment.
    hyphen_parts = [p for p in cleaned.split("-") if "+" in p]
    if len(hyphen_parts) > 1:
        chosen = None
        for hp in hyphen_parts:
            comps = hp.split("+")
            if any(c in COMMODITY_BASES for c in comps):
                chosen = hp
                break
        lig_seg = chosen or hyphen_parts[0]
    elif len(hyphen_parts) == 1:
        lig_seg = hyphen_parts[0]
    else:
        lig_seg = cleaned

    parts = [p for p in lig_seg.split("+") if p != ""]
    if not parts:
        return {
            "raw_token": raw_token,
            "canonical": cleaned,
            "base": cleaned,
            "modifiers": [],
            "has_damage": True,
            "tax_class": "Class 4 (Damaged/Uncertain)",
            "dual_role_AE": False,
            "hyphen_attached": "-" in cleaned,
        }

    # Determine base vs modifiers. Usually parts[0] is base, except rare prefix cases
    # like QE+GRA+PA or TI+*412VAS where a commodity is at parts[1].
    if parts[0] in COMMODITY_BASES:
        base = normalize_base_label(parts[0])
        modifiers = parts[1:]
    elif len(parts) >= 2 and parts[1] in COMMODITY_BASES and parts[0] in SYLLABOGRAMS:
        base = normalize_base_label(parts[1])
        modifiers = [parts[0]] + parts[2:]
    else:
        base = normalize_base_label(parts[0])
        modifiers = parts[1:]

    canonical = "+".join([base] + modifiers)
    is_commodity_base = (parts[0] in COMMODITY_BASES) or (
        len(parts) >= 2 and parts[1] in COMMODITY_BASES and parts[0] in SYLLABOGRAMS
    )
    dual_role_ae = is_commodity_base and any(m in DUAL_ROLE_AE for m in modifiers)

    # 4 mutually exclusive classes:
    if has_damage:
        tax_class = "Class 4 (Damaged/Uncertain)"
    elif is_commodity_base:
        # Check if modifiers are fractions or clean syllabograms
        if modifiers and all(m in PRIMARY_FRACTIONS for m in modifiers):
            tax_class = "Class 2 (Fraction/Metrological-Modified Commodity)"
        elif modifiers and any(m in UNAMBIGUOUS_FRACTIONS for m in modifiers):
            # Mixed syllabogram + unambiguous fraction (e.g. HIDE+SA+L, HIDE+SA+B)
            tax_class = "Class 2 (Fraction/Metrological-Modified Commodity)"
        elif modifiers and all(m in SYLLABOGRAMS for m in modifiers):
            if all(m in DUAL_ROLE_AE for m in modifiers):
                # e.g. OLE+A, *407+A, *404+A: in primary, keep A in Class 1 (since A is rarely
                # a standalone commodity fraction modifier compared to E), flag dual_role_AE=True
                # so sensitivity excludes/includes both A and E cleanly.
                tax_class = "Class 1 (Phonetic/Syllabogram-Modified Commodity)"
            else:
                tax_class = "Class 1 (Phonetic/Syllabogram-Modified Commodity)"
        else:
            # Commodity + non-syllabogram sign (e.g. VIR+*313b, VIR+*307, *401+*304, TELA+*312, GRA+BOSm)
            tax_class = "Class 3 (Composite Sign+Sign Monogram/Compound)"
    else:
        # Non-commodity base (e.g., *86+*188, *301+*311, MI+JA+RU, QI+SI, J+L2)
        if all(p in PRIMARY_FRACTIONS for p in parts):
            tax_class = "Class 2 (Fraction/Metrological-Modified Commodity)"
        else:
            tax_class = "Class 3 (Composite Sign+Sign Monogram/Compound)"

    return {
        "raw_token": raw_token,
        "canonical": canonical,
        "base": base,
        "modifiers": modifiers,
        "has_damage": has_damage,
        "tax_class": tax_class,
        "dual_role_AE": dual_role_ae,
        "is_commodity_base": is_commodity_base,
        "hyphen_attached": "-" in cleaned,
    }


# =============================================================================
# 2. Exact Statistical Primitives (Pure Python stdlib)
# =============================================================================

def log_comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return -math.inf
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hypergeom_pmf(k: int, n1: int, n2: int, m1: int) -> float:
    # P(X = k) where X ~ Hypergeom(N=n1+n2, K=m1, n=n1)
    return math.exp(log_comb(m1, k) + log_comb(n1 + n2 - m1, n1 - k) - log_comb(n1 + n2, n1))


def fisher_exact_one_sided(a: int, b: int, c: int, d: int) -> float:
    """One-sided (greater) Fisher exact p-value for [[a, b], [c, d]]."""
    row1 = a + b
    row2 = c + d
    col1 = a + c
    total = row1 + row2
    if total == 0:
        return 1.0
    max_a = min(row1, col1)
    p = 0.0
    for k in range(a, max_a + 1):
        p += hypergeom_pmf(k, row1, row2, col1)
    return min(1.0, max(0.0, p))


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p-value for [[a, b], [c, d]]."""
    row1 = a + b
    row2 = c + d
    col1 = a + c
    total = row1 + row2
    if total == 0:
        return 1.0
    min_a = max(0, col1 - row2)
    max_a = min(row1, col1)
    p_obs = hypergeom_pmf(a, row1, row2, col1)
    p = 0.0
    for k in range(min_a, max_a + 1):
        pk = hypergeom_pmf(k, row1, row2, col1)
        if pk <= p_obs + 1e-12:
            p += pk
    return min(1.0, max(0.0, p))


def binomial_two_sided_p(k: int, n: int, p0: float = 0.5) -> float:
    if n == 0:
        return 1.0
    pmf_obs = math.exp(log_comb(n, k) + k * math.log(p0) + (n - k) * math.log(1.0 - p0))
    total_p = 0.0
    for i in range(n + 1):
        pmf_i = math.exp(log_comb(n, i) + i * math.log(p0) + (n - i) * math.log(1.0 - p0))
        if pmf_i <= pmf_obs + 1e-12:
            total_p += pmf_i
    return min(1.0, max(0.0, total_p))


def mann_whitney_u_perm(xs: list[float], ys: list[float], n_perm: int, rng: random.Random) -> dict[str, Any]:
    """Mann-Whitney U statistic with two-sided permutation p-value and rank-biserial r."""
    n1, n2 = len(xs), len(ys)
    if n1 == 0 or n2 == 0:
        return {"n1": n1, "n2": n2, "U": None, "rank_biserial_r": None, "p_perm_two_sided": 1.0}
    combined = [(v, 0) for v in xs] + [(v, 1) for v in ys]
    combined.sort(key=lambda t: t[0])
    # Assign average ranks (1-based)
    N = n1 + n2
    ranks = [0.0] * N
    i = 0
    while i < N:
        j = i
        while j + 1 < N and combined[j + 1][0] == combined[i][0]:
            j += 1
        avg_r = (i + j + 2) / 2.0
        for idx in range(i, j + 1):
            ranks[idx] = avg_r
        i = j + 1

    r1_obs = sum(ranks[idx] for idx in range(N) if combined[idx][1] == 0)
    u1_obs = r1_obs - n1 * (n1 + 1) / 2.0
    mean_u = n1 * n2 / 2.0
    dev_obs = abs(u1_obs - mean_u)
    rb_r = (2.0 * u1_obs) / (n1 * n2) - 1.0

    # Fast permutation of group 0 indices over precomputed ranks
    indices = list(range(N))
    ge = 0
    for _ in range(n_perm):
        chosen = rng.sample(indices, n1)
        r1 = sum(ranks[idx] for idx in chosen)
        u1 = r1 - n1 * (n1 + 1) / 2.0
        if abs(u1 - mean_u) >= dev_obs - 1e-12:
            ge += 1
    p_val = (1 + ge) / (1 + n_perm)
    return {
        "n1": n1,
        "n2": n2,
        "U": round(u1_obs, 3),
        "rank_biserial_r": round(rb_r, 4),
        "p_perm_two_sided": round(p_val, 5),
    }


def compute_nmi(xs: list[str], ys: list[str]) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    cx = collections.Counter(xs)
    cy = collections.Counter(ys)
    cxy = collections.Counter(zip(xs, ys))
    hx = -sum((v / n) * math.log2(v / n) for v in cx.values())
    hy = -sum((v / n) * math.log2(v / n) for v in cy.values())
    if hx == 0.0 or hy == 0.0:
        return 0.0
    mi = 0.0
    for (x, y), v in cxy.items():
        pxy = v / n
        mi += pxy * math.log2(pxy / ((cx[x] / n) * (cy[y] / n)))
    return mi / math.sqrt(hx * hy)


def median_iqr(vals: list[float]) -> dict[str, Any]:
    if not vals:
        return {"n": 0, "median": None, "q25": None, "q75": None, "mean": None, "min": None, "max": None}
    s = sorted(vals)
    n = len(s)
    med = statistics.median(s)
    q25 = s[int(0.25 * (n - 1))]
    q75 = s[int(0.75 * (n - 1))]
    return {
        "n": n,
        "median": round(med, 4),
        "q25": round(q25, 4),
        "q75": round(q75, 4),
        "mean": round(sum(s) / n, 4),
        "min": round(s[0], 4),
        "max": round(s[-1], 4),
    }


# =============================================================================
# 3. Quantity & Fraction Parser (Exact fractions.Fraction)
# =============================================================================

VULGAR_RE = re.compile(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)\s*⁄\s*([₀₁₂₃₄₅₆₇₈₉]+)")
PURE_INT_RE = re.compile(r"^[\[\]\s]*(\d+)[\[\]\s]*$")


def parse_single_qty_token(tok: str) -> tuple[str | None, fractions.Fraction | None, bool]:
    """
    Returns (kind, value, is_damaged) where kind in {'int', 'frac', 'approx_marker', None}.
    """
    s = str(tok).strip()
    if not s or s in ("\n", "𐄁", "—", "[ ]", "[?]"):
        return None, None, False

    is_damaged = ("[" in s) or ("]" in s) or ("\U0001076b" in s)
    s_clean = s.replace("\U0001076b", "").replace("[[", "").replace("]]", "").replace("[", "").replace("]", "").strip()
    if not s_clean:
        return None, None, is_damaged

    if s_clean == "≈":
        return "approx_marker", fractions.Fraction(0), is_damaged

    # Decimal like '.3' (kaphtor transliteration of U+1074E X)
    if s_clean == ".3":
        return "frac", CORAZZA_CP_FRACTIONS[0x1074E], is_damaged

    # Pure integer
    if s_clean.isdigit():
        return "int", fractions.Fraction(int(s_clean), 1), is_damaged

    # Vulgar fraction (possibly prefixed with '≈ ')
    m = VULGAR_RE.search(s_clean)
    if m:
        num = int(m.group(1).translate(SUPERSCRIPT_MAP))
        den = int(m.group(2).translate(SUBSCRIPT_MAP))
        if den > 0:
            return "frac", fractions.Fraction(num, den), is_damaged

    # Linear A fraction Unicode codepoints U+10740..U+10755 (can be multi-char like '𐝇𐝉')
    cps = [ord(c) for c in s_clean]
    if cps and all(0x10740 <= cp <= 0x10755 for cp in cps):
        total = fractions.Fraction(0)
        for cp in cps:
            total += CORAZZA_CP_FRACTIONS[cp]
        return "frac", total, is_damaged

    # Standalone ASCII fraction letter (only if explicitly in ASCII_FRACTION_VALUES and length <= 2)
    # Note: In kaphtor transliteratedWords, 'L' appears 3 times as a standalone fraction.
    if s_clean in ("L", "L2", "L3", "L4", "L6"):
        return "frac", ASCII_FRACTION_VALUES.get(s_clean, fractions.Fraction(1, 12)), is_damaged

    return None, None, False


def extract_following_quantity(tws: list[str], start_idx: int) -> dict[str, Any]:
    """
    Parse (integer, fractions) immediately following token at start_idx.
    Allows skipping at most one formatting token ('\\n' or '𐄁') before the quantity starts.
    """
    i = start_idx + 1
    n = len(tws)
    # Skip at most one newline or divider
    if i < n and str(tws[i]).strip() in ("", "𐄁"):
        i += 1
    # Also handle \U0001076b alone
    if i < n and str(tws[i]) == "\U0001076b":
        i += 1

    int_part = fractions.Fraction(0)
    frac_part = fractions.Fraction(0)
    has_int = False
    has_frac = False
    has_damage = False
    raw_qty_tokens: list[str] = []
    unparsed_numeric_like = False

    while i < n:
        tok = str(tws[i])
        kind, val, dmg = parse_single_qty_token(tok)
        if kind == "approx_marker":
            raw_qty_tokens.append(tok)
            has_damage = has_damage or dmg
            i += 1
            continue
        elif kind == "int":
            if has_int or has_frac:
                # Next line/entry's number
                break
            int_part += val
            has_int = True
            has_damage = has_damage or dmg
            raw_qty_tokens.append(tok)
            i += 1
        elif kind == "frac":
            frac_part += val
            has_frac = True
            has_damage = has_damage or dmg
            raw_qty_tokens.append(tok)
            i += 1
        else:
            # Check if the very next token looks numeric/fraction-like but failed to parse
            if not raw_qty_tokens and (
                re.search(r"\d", tok) and not re.search(r"[A-Z\*]", tok)
                or any(0x10740 <= ord(c) <= 0x10755 for c in tok)
                or "⁄" in tok
            ):
                unparsed_numeric_like = True
            break

    total = int_part + frac_part
    found = has_int or has_frac
    return {
        "found": found,
        "has_int": has_int,
        "has_frac": has_frac,
        "int_part": int(int_part) if has_int else 0,
        "frac_str": str(frac_part),
        "total_float": float(total) if found else None,
        "total_str": str(total) if found else None,
        "has_damage": has_damage,
        "raw_tokens": raw_qty_tokens,
        "unparsed_numeric_like": unparsed_numeric_like,
    }


# =============================================================================
# 4. Word & Tablet Helpers
# =============================================================================

def parse_clean_multisyllable_word(raw_tok: str) -> list[str] | None:
    """
    Parse a transliterated token into a list of clean syllabograms if it is a
    multi-syllable word (k >= 2) with no '+' and no damage markers.
    """
    s = norm_subscripts(str(raw_tok))
    if "+" in s or "[?]" in s or "[ ]" in s:
        return None
    if "-" not in s:
        return None
    s_clean = strip_editorial_brackets(s)
    if not s_clean or "-" not in s_clean:
        return None
    if s_clean.startswith("-") or s_clean.endswith("-"):
        return None
    parts = [p for p in s_clean.split("-") if p]
    if len(parts) < 2:
        return None
    # Require every syllable to be a known clean syllabogram (no *xxx or commodity logograms)
    if not all(p in SYLLABOGRAMS for p in parts):
        return None
    return parts


def get_parent_object_id(doc_name: str, nav_by_lineara: dict[str, dict]) -> str:
    nd = nav_by_lineara.get(doc_name)
    if nd and nd.get("parent_object"):
        return str(nd["parent_object"])
    # Strip trailing face letter a/b/c/d after digits (e.g., HT86a -> HT86, HT116b -> HT116)
    m = re.match(r"^([A-Za-z]+\s*(?:[A-Za-z]{1,2}\s*)?\d+)[a-z]$", doc_name)
    if m:
        return m.group(1)
    return doc_name


def normalize_site(site: str) -> str:
    s = (site or "").strip()
    return s if s else "Unknown"


def main() -> None:
    rng = random.Random(SEED)

    # -------------------------------------------------------------------------
    # Load ONLY allowed pinned files (zero semantic leakage)
    # -------------------------------------------------------------------------
    kc_raw = json.loads((BASE_DIR / "data/pinned/kaphtor_corpus.json").read_text(encoding="utf-8"))
    kc_docs: dict[str, dict] = kc_raw if isinstance(kc_raw, dict) else {d["name"]: d for d in kc_raw}
    nc_docs: dict[str, dict] = json.loads((BASE_DIR / "data/pinned/navarre_corpus.json").read_text(encoding="utf-8"))
    ns_signs: dict[str, dict] = json.loads((BASE_DIR / "data/pinned/navarre_signs.json").read_text(encoding="utf-8"))
    sigla_db: dict[str, Any] = json.loads((BASE_DIR / "data/pinned/kaphtor_sigla_db.json").read_text(encoding="utf-8"))
    sigla_map: dict[str, Any] = json.loads((BASE_DIR / "data/pinned/kaphtor_sigla_sign_map.json").read_text(encoding="utf-8"))
    branch4a: dict[str, Any] = json.loads((BASE_DIR / "reports/branch4a_distributional_roles.json").read_text(encoding="utf-8"))

    # Index navarre_corpus by lineara_id
    nav_by_lineara: dict[str, dict] = {}
    for fid, nd in nc_docs.items():
        lid = nd.get("lineara_id")
        if lid:
            nav_by_lineara[lid] = nd

    # Index sigla_db by corpus_id and corpus_key
    sigla_docs = sigla_db["documents"]
    sigla_by_corpus_id: dict[str, dict] = {}
    sigla_by_corpus_key: dict[str, list[dict]] = collections.defaultdict(list)
    for sid, sd in sigla_docs.items():
        cid = sd.get("corpus_id")
        ckey = sd.get("corpus_key")
        if cid:
            sigla_by_corpus_id[cid] = sd
        if ckey:
            sigla_by_corpus_key[ckey].append(sd)

    # =========================================================================
    # TASK 6.1 — 3-Class (+ Class 4 Damaged) Ligature Taxonomy & SigLA Crosswalk
    # =========================================================================
    lig_occurrences: list[dict[str, Any]] = []
    raw_token_counts = collections.Counter()
    canonical_counts = collections.Counter()
    class_counts = collections.Counter()
    class_distinct = collections.defaultdict(set)
    base_counts = collections.Counter()
    dual_role_ae_occs = 0
    dual_role_ae_forms = collections.Counter()

    # Also build Unicode single-glyph -> transliterated ligature mapping from kaphtor_corpus
    glyph_to_translit: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)

    for doc_name, doc in sorted(kc_docs.items()):
        tws = doc.get("transliteratedWords", []) or []
        ws = doc.get("words", []) or []
        site = normalize_site(doc.get("site", ""))
        support = (doc.get("support", "") or "Unknown").strip()
        findspot = (doc.get("findspot", "") or "").strip()
        if not findspot and doc_name in nav_by_lineara and nav_by_lineara[doc_name].get("findspot"):
            findspot = str(nav_by_lineara[doc_name]["findspot"]).strip()
        parent_obj = get_parent_object_id(doc_name, nav_by_lineara)

        aligned_ws = (len(ws) == len(tws))
        for idx, tok in enumerate(tws):
            s_tok = str(tok)
            if "+" not in s_tok:
                continue
            parsed = parse_ligature_token(s_tok)
            raw_token_counts[s_tok] += 1
            canonical_counts[parsed["canonical"]] += 1
            class_counts[parsed["tax_class"]] += 1
            class_distinct[parsed["tax_class"]].add(parsed["canonical"])
            base_counts[parsed["base"]] += 1
            if parsed["dual_role_AE"]:
                dual_role_ae_occs += 1
                dual_role_ae_forms[parsed["canonical"]] += 1

            glyph = None
            if aligned_ws:
                g_clean = str(ws[idx]).replace("\U0001076b", "")
                if len(g_clean) == 1:
                    glyph = g_clean
                    glyph_to_translit[g_clean][parsed["canonical"]] += 1

            lig_occurrences.append({
                "doc_name": doc_name,
                "parent_object": parent_obj,
                "site": site,
                "support": support,
                "findspot": findspot,
                "token_idx": idx,
                "glyph": glyph,
                **parsed,
            })

    # Cross-check against navarre_signs.json (64 ligatures + 6 compound_logograms)
    nav_ligatures = {
        k: v for k, v in ns_signs.items()
        if k != "provenance" and v.get("category") in ("ligature", "compound_logogram")
    }
    nav_lig_cat_counts = collections.Counter(v["category"] for v in nav_ligatures.values())
    nav_lig_decoded_via_unicode = {}
    for k, v in sorted(nav_ligatures.items()):
        ug = v.get("unicode")
        if ug and ug in glyph_to_translit:
            top_can, cnt = glyph_to_translit[ug].most_common(1)[0]
            nav_lig_decoded_via_unicode[k] = {
                "navarre_category": v["category"],
                "unicode": ug,
                "decoded_ligature": top_can,
                "kaphtor_occs": cnt,
                "navarre_occs": v.get("occurrences", 0),
            }
        elif "/" in str(v.get("primary_reading", "")):
            # e.g. A1000/SUS+SI+RE
            dec = str(v["primary_reading"]).split("/", 1)[1]
            nav_lig_decoded_via_unicode[k] = {
                "navarre_category": v["category"],
                "unicode": ug,
                "decoded_ligature": dec,
                "kaphtor_occs": canonical_counts.get(dec, 0),
                "navarre_occs": v.get("occurrences", 0),
            }

    # Automated SigLA A5xx/A6xx (and A3xx/A4xx) <-> Decomposed Ligature <-> CMS Seal Crosswalk
    sigla_code_to_unicode: dict[str, str] = {}
    for entry in sigla_map.get("signs", []):
        ab = str(entry.get("ab_number", ""))
        ug = entry.get("unicode_glyph", "")
        if ab and ug:
            sigla_code_to_unicode[ab] = ug
    for k, v in ns_signs.items():
        if k != "provenance" and v.get("unicode") and k not in sigla_code_to_unicode:
            sigla_code_to_unicode[k] = v["unicode"]

    # Gather all SigLA A3xx..A6xx occurrences and seal associations from kaphtor_sigla_db.json
    sigla_a_occs = collections.Counter()
    sigla_a_docs: dict[str, set[str]] = collections.defaultdict(set)
    sigla_a_seals: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    sigla_a_doc_aligned_candidates: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)

    for sid, sd in sorted(sigla_docs.items()):
        cid = sd.get("corpus_id")
        seals = sd.get("seals", []) or []
        kc_doc = kc_docs.get(cid) if cid else None
        kc_ligs_in_doc = []
        if kc_doc:
            for t in (kc_doc.get("transliteratedWords", []) or []):
                if "+" in str(t):
                    kc_ligs_in_doc.append(parse_ligature_token(str(t))["canonical"])

        if len(kc_ligs_in_doc) == 1 and len(doc_a_codes := set()) == 0:
            pass
        doc_a_codes = set()
        for pos in sd.get("positions", []) or []:
            for sg in pos.get("signs", []) or []:
                code = sg.get("sign_id") or sg.get("code") or ""
                if re.match(r"^A[3456]\d{2}$", code):
                    sigla_a_occs[code] += 1
                    sigla_a_docs[code].add(sid)
                    doc_a_codes.add(code)
        # Only use doc co-alignment when a doc has exactly 1 A3xx-A6xx code and 1 '+' ligature
        # AND the Kaphtor doc has no opaque '*NNN' token matching that code
        if len(doc_a_codes) == 1 and len(kc_ligs_in_doc) == 1 and kc_doc:
            only_code = next(iter(doc_a_codes))
            opaque_tok = "*" + only_code[1:]
            kc_toks_str = {str(t) for t in (kc_doc.get("transliteratedWords", []) or [])}
            if opaque_tok not in kc_toks_str:
                sigla_a_doc_aligned_candidates[only_code][kc_ligs_in_doc[0]] += 1

        if seals:
            for code in doc_a_codes:
                for sl in seals:
                    sigla_a_seals[code].append({
                        "sigla_doc": sid,
                        "corpus_id": cid,
                        "cms": sl.get("cms"),
                        "motif": sl.get("motif"),
                        "impressions": sl.get("count"),
                    })

    crosswalk_rows: list[dict[str, Any]] = []
    for code, occs in sigla_a_occs.most_common():
        ug = sigla_code_to_unicode.get(code)
        decoded = None
        decode_method = None
        if ug and ug in glyph_to_translit:
            decoded = glyph_to_translit[ug].most_common(1)[0][0]
            decode_method = "unicode_glyph_exact"
        elif code in sigla_a_doc_aligned_candidates:
            cand, cnt = sigla_a_doc_aligned_candidates[code].most_common(1)[0]
            # Only accept document co-alignment if it appears in >=1 doc and is a ligature
            if cnt >= 1:
                decoded = cand
                decode_method = "doc_coalignment"

        seals_list = sigla_a_seals.get(code, [])
        motif_counts = collections.Counter(s["motif"] for s in seals_list if s.get("motif"))
        cms_ids = sorted({s["cms"] for s in seals_list if s.get("cms")})

        # Determine taxonomy class if decoded
        tax_cls = None
        if decoded:
            tax_cls = parse_ligature_token(decoded)["tax_class"]

        is_a56 = code.startswith("A5") or code.startswith("A6")
        if is_a56 or decoded or seals_list:
            crosswalk_rows.append({
                "sigla_code": code,
                "is_A5xx_A6xx": is_a56,
                "sigla_occs": occs,
                "sigla_docs": len(sigla_a_docs[code]),
                "unicode_glyph": ug,
                "decoded_ligature": decoded,
                "decode_method": decode_method,
                "taxonomy_class": tax_cls,
                "seal_doc_links": len(seals_list),
                "cms_ids": cms_ids,
                "top_seal_motifs": motif_counts.most_common(5),
                "sample_seal_records": seals_list[:3],
            })

    a56_total = sum(1 for r in crosswalk_rows if r["is_A5xx_A6xx"])
    a56_decoded = sum(1 for r in crosswalk_rows if r["is_A5xx_A6xx"] and r["decoded_ligature"])
    a56_with_seals = sum(1 for r in crosswalk_rows if r["is_A5xx_A6xx"] and r["seal_doc_links"] > 0)
    a56_decoded_with_seals = sum(
        1 for r in crosswalk_rows if r["is_A5xx_A6xx"] and r["decoded_ligature"] and r["seal_doc_links"] > 0
    )

    # =========================================================================
    # TASK 6.2 — Permutation-Validated Test of Minoan Acrophony
    # =========================================================================
    # Precompute clean multi-syllable words per doc, per parent_object, and per HT findspot
    doc_clean_words: dict[str, list[tuple[int, str, list[str]]]] = {}
    tablet_clean_words: dict[str, list[tuple[str, list[str]]]] = collections.defaultdict(list)
    tablet_meta: dict[str, tuple[str, str]] = {}  # parent_obj -> (site, support)
    ht_room_tablets: dict[str, set[str]] = collections.defaultdict(set)

    # Also build edge-intact SigLA words per doc/tablet (sigla_word_flag == [0, 0])
    sigla_intact_words_by_doc: dict[str, list[tuple[str, list[str]]]] = collections.defaultdict(list)
    sigla_intact_words_by_tablet: dict[str, list[tuple[str, list[str]]]] = collections.defaultdict(list)

    for sid, sd in sigla_docs.items():
        cid = sd.get("corpus_id")
        if not cid:
            continue
        pobj = get_parent_object_id(cid, nav_by_lineara)
        for wobj in sd.get("words", []) or []:
            flag = wobj.get("sigla_word_flag")
            if flag == [0, 0]:
                wtxt = str(wobj.get("text", ""))
                syls = parse_clean_multisyllable_word(wtxt)
                if syls:
                    sigla_intact_words_by_doc[cid].append((wtxt, syls))
                    sigla_intact_words_by_tablet[pobj].append((wtxt, syls))

    # Build non-formatting token stream per doc for immediate window (±3 tokens)
    doc_stream: dict[str, list[tuple[int, str, list[str] | None]]] = {}
    doc_idx_to_stream_pos: dict[str, dict[int, int]] = {}

    for doc_name, doc in sorted(kc_docs.items()):
        tws = doc.get("transliteratedWords", []) or []
        site = normalize_site(doc.get("site", ""))
        support = (doc.get("support", "") or "Unknown").strip()
        findspot = (doc.get("findspot", "") or "").strip()
        if not findspot and doc_name in nav_by_lineara and nav_by_lineara[doc_name].get("findspot"):
            findspot = str(nav_by_lineara[doc_name]["findspot"]).strip()
        pobj = get_parent_object_id(doc_name, nav_by_lineara)
        if pobj not in tablet_meta:
            tablet_meta[pobj] = (site, support)
        if site == "Haghia Triada" and findspot:
            ht_room_tablets[findspot].add(pobj)

        cwords = []
        stream = []
        idx_map = {}
        for idx, tok in enumerate(tws):
            s_tok = str(tok).strip()
            if s_tok in ("", "𐄁", "—"):
                continue
            syls = parse_clean_multisyllable_word(s_tok)
            if syls:
                cwords.append((idx, norm_subscripts(strip_editorial_brackets(s_tok)), syls))
                tablet_clean_words[pobj].append((norm_subscripts(strip_editorial_brackets(s_tok)), syls))
            idx_map[idx] = len(stream)
            stream.append((idx, s_tok, syls))
        doc_clean_words[doc_name] = cwords
        doc_stream[doc_name] = stream
        doc_idx_to_stream_pos[doc_name] = idx_map

    # Build sets of initial/medial/final syllables per tablet for fast permutation tests
    def build_pos_sets(word_list: list[tuple[str, list[str]]]) -> dict[str, list[set[str]]]:
        # Returns list of per-word syllable sets for initial, medial, final
        init_list = [{syls[0]} for _, syls in word_list]
        final_list = [{syls[-1]} for _, syls in word_list]
        medial_list = [set(syls[1:-1]) for _, syls in word_list if len(syls) >= 3]
        return {"initial": init_list, "medial": medial_list, "final": final_list}

    tablet_pos_sets = {pobj: build_pos_sets(wl) for pobj, wl in tablet_clean_words.items()}
    tablet_intact_pos_sets = {pobj: build_pos_sets(wl) for pobj, wl in sigla_intact_words_by_tablet.items()}

    # Precompute HT room syllable sets (excluding same tablet to isolate room-level signal)
    def get_room_words_excl_tablet(findspot: str, excl_pobj: str) -> list[tuple[str, list[str]]]:
        res = []
        for other_pobj in ht_room_tablets.get(findspot, set()):
            if other_pobj != excl_pobj:
                res.extend(tablet_clean_words.get(other_pobj, []))
        return res

    # Select clean Class 1 phonetic ligature occurrences
    # Primary: Class 1, single clean syllabogram modifier, excluding dual-role A/E, type freq >= 2
    # Sensitivity (+A/E): include dual-role A/E commodity ligatures (OLE+E, CYP+E, GRA+E, OLE+A, *412+E, etc.)
    def select_phonetic_occurrences(include_ae: bool = False, min_freq: int = 2) -> list[dict[str, Any]]:
        cands = []
        for occ in lig_occurrences:
            if occ["has_damage"] or not occ["is_commodity_base"]:
                continue
            mods = occ["modifiers"]
            if len(mods) != 1:
                continue
            m = mods[0]
            if m not in SYLLABOGRAMS:
                continue
            if not include_ae:
                if occ["tax_class"] != "Class 1 (Phonetic/Syllabogram-Modified Commodity)":
                    continue
                if m in DUAL_ROLE_AE:
                    continue
            else:
                # Include Class 1 + dual-role A/E commodities
                if occ["tax_class"] != "Class 1 (Phonetic/Syllabogram-Modified Commodity)" and not occ["dual_role_AE"]:
                    continue
            cands.append(occ)
        freq = collections.Counter(o["canonical"] for o in cands)
        return [o for o in cands if freq[o["canonical"]] >= min_freq]

    primary_c1_occs = select_phonetic_occurrences(include_ae=False, min_freq=2)
    sens_ae_c1_occs = select_phonetic_occurrences(include_ae=True, min_freq=2)

    # Helper to extract scoped word-syllable lists for an occurrence
    def get_scope_words_for_occ(occ: dict[str, Any], scope: str, use_intact: bool = False) -> list[tuple[str, list[str]]]:
        if scope == "window_pm3":
            doc_name = occ["doc_name"]
            stream = doc_stream.get(doc_name, [])
            pos = doc_idx_to_stream_pos.get(doc_name, {}).get(occ["token_idx"])
            if pos is None:
                return []
            lo = max(0, pos - 3)
            hi = min(len(stream), pos + 4)
            words = []
            for j in range(lo, hi):
                if j == pos:
                    continue
                _, st, syls = stream[j]
                if syls:
                    words.append((st, syls))
            if use_intact:
                intact_set = {w for w, _ in sigla_intact_words_by_doc.get(doc_name, [])}
                words = [(w, s) for w, s in words if w in intact_set]
            return words
        elif scope == "same_tablet":
            pobj = occ["parent_object"]
            return sigla_intact_words_by_tablet.get(pobj, []) if use_intact else tablet_clean_words.get(pobj, [])
        elif scope == "same_ht_room":
            if occ["site"] != "Haghia Triada" or not occ["findspot"]:
                return []
            return get_room_words_excl_tablet(occ["findspot"], occ["parent_object"])
        return []

    def score_acrophony(
        occs: list[dict[str, Any]],
        mod_map: dict[str, str],
        scope_word_sets: list[list[set[str]]],
    ) -> tuple[float, float, int, int]:
        """
        Returns (occ_hit_rate, pair_match_rate, hits, n_eligible_occs).
        Eligible occs = occs with >= 1 word in scope having the target syllable position.
        """
        hits = 0
        elig = 0
        pair_hits = 0
        pair_tot = 0
        for occ, wsets in zip(occs, scope_word_sets):
            if not wsets:
                continue
            elig += 1
            m = mod_map[occ["canonical"]]
            matched = False
            for sset in wsets:
                pair_tot += 1
                if m in sset:
                    pair_hits += 1
                    matched = True
            if matched:
                hits += 1
        hit_rate = hits / elig if elig > 0 else 0.0
        pair_rate = pair_hits / pair_tot if pair_tot > 0 else 0.0
        return hit_rate, pair_rate, hits, elig

    def run_acrophony_suite(
        occs: list[dict[str, Any]],
        scope: str,
        position: str,
        n_perm: int,
        use_intact: bool = False,
        run_null2: bool = True,
    ) -> dict[str, Any]:
        # Precompute word syllable sets per occurrence
        scope_sets: list[list[set[str]]] = []
        for occ in occs:
            wl = get_scope_words_for_occ(occ, scope, use_intact=use_intact)
            if position == "initial":
                ws = [{syls[0]} for _, syls in wl]
            elif position == "final":
                ws = [{syls[-1]} for _, syls in wl]
            else:
                ws = [set(syls[1:-1]) for _, syls in wl if len(syls) >= 3]
            scope_sets.append(ws)

        # Distinct ligature types -> modifier
        types = sorted({o["canonical"] for o in occs})
        orig_map = {}
        for o in occs:
            orig_map[o["canonical"]] = o["modifiers"][0]
        mod_list = [orig_map[t] for t in types]

        obs_hit, obs_pair, obs_hits_n, n_elig = score_acrophony(occs, orig_map, scope_sets)

        # Null 1: Modifier-Label Permutation across ligature types
        null1_hits = []
        null1_pairs = []
        ge_hit_1 = 0
        ge_pair_1 = 0
        for _ in range(n_perm):
            perm_mods = mod_list[:]
            rng.shuffle(perm_mods)
            pmap = dict(zip(types, perm_mods))
            hr, pr, _, _ = score_acrophony(occs, pmap, scope_sets)
            null1_hits.append(hr)
            null1_pairs.append(pr)
            if hr >= obs_hit - 1e-12:
                ge_hit_1 += 1
            if pr >= obs_pair - 1e-12:
                ge_pair_1 += 1

        n1_hit_mean = sum(null1_hits) / len(null1_hits) if null1_hits else 0.0
        n1_hit_sd = statistics.pstdev(null1_hits) if len(null1_hits) > 1 else 0.0
        n1_pair_mean = sum(null1_pairs) / len(null1_pairs) if null1_pairs else 0.0
        n1_pair_sd = statistics.pstdev(null1_pairs) if len(null1_pairs) > 1 else 0.0

        res: dict[str, Any] = {
            "scope": scope,
            "position": position,
            "use_intact_sigla_words": use_intact,
            "n_occs_total": len(occs),
            "n_types": len(types),
            "n_eligible_occs": n_elig,
            "obs_hits": obs_hits_n,
            "obs_hit_rate": round(obs_hit, 4),
            "obs_pair_rate": round(obs_pair, 4),
            "null1_modifier_perm": {
                "n_perm": n_perm,
                "null_hit_mean": round(n1_hit_mean, 4),
                "null_hit_sd": round(n1_hit_sd, 4),
                "hit_lift": round(obs_hit / n1_hit_mean, 3) if n1_hit_mean > 0 else None,
                "hit_z": round((obs_hit - n1_hit_mean) / n1_hit_sd, 3) if n1_hit_sd > 0 else 0.0,
                "p_hit_one_sided": round((1 + ge_hit_1) / (1 + n_perm), 5),
                "null_pair_mean": round(n1_pair_mean, 4),
                "pair_lift": round(obs_pair / n1_pair_mean, 3) if n1_pair_mean > 0 else None,
                "pair_z": round((obs_pair - n1_pair_mean) / n1_pair_sd, 3) if n1_pair_sd > 0 else 0.0,
                "p_pair_one_sided": round((1 + ge_pair_1) / (1 + n_perm), 5),
            },
        }

        # Null 2: Stratified Document-Shuffle within (site, support) strata (applicable to same_tablet)
        if run_null2 and scope == "same_tablet":
            # Build strata of tablets that have at least one clean word (or all tablets)
            pos_src = tablet_intact_pos_sets if use_intact else tablet_pos_sets
            strata: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
            for pobj, meta in tablet_meta.items():
                strata[meta].append(pobj)

            # Group occurrences by tablet for fast scoring
            occ_tablets = [o["parent_object"] for o in occs]
            occ_mods = [orig_map[o["canonical"]] for o in occs]
            strata_keys = [k for k, v in strata.items() if len(v) > 1]

            null2_hits = []
            null2_pairs = []
            ge_hit_2 = 0
            ge_pair_2 = 0

            # Pre-extract per-tablet word sets for target position
            tab_wsets = {
                pobj: pos_src.get(pobj, {"initial": [], "medial": [], "final": []})[position]
                for pobj in tablet_meta
            }

            for _ in range(n_perm):
                # Shuffle word inventories within each (site, support) stratum
                remap: dict[str, str] = {}
                for sk in strata_keys:
                    tabs = strata[sk]
                    shuf = tabs[:]
                    rng.shuffle(shuf)
                    for a, b in zip(tabs, shuf):
                        remap[a] = b

                hits = 0
                elig = 0
                phits = 0
                ptot = 0
                for pobj, m in zip(occ_tablets, occ_mods):
                    wsets = tab_wsets.get(remap.get(pobj, pobj), [])
                    if not wsets:
                        continue
                    elig += 1
                    matched = False
                    for sset in wsets:
                        ptot += 1
                        if m in sset:
                            phits += 1
                            matched = True
                    if matched:
                        hits += 1
                hr = hits / elig if elig > 0 else 0.0
                pr = phits / ptot if ptot > 0 else 0.0
                null2_hits.append(hr)
                null2_pairs.append(pr)
                if hr >= obs_hit - 1e-12:
                    ge_hit_2 += 1
                if pr >= obs_pair - 1e-12:
                    ge_pair_2 += 1

            n2_hit_mean = sum(null2_hits) / len(null2_hits) if null2_hits else 0.0
            n2_hit_sd = statistics.pstdev(null2_hits) if len(null2_hits) > 1 else 0.0
            n2_pair_mean = sum(null2_pairs) / len(null2_pairs) if null2_pairs else 0.0
            n2_pair_sd = statistics.pstdev(null2_pairs) if len(null2_pairs) > 1 else 0.0
            res["null2_stratified_doc_shuffle"] = {
                "n_perm": n_perm,
                "null_hit_mean": round(n2_hit_mean, 4),
                "null_hit_sd": round(n2_hit_sd, 4),
                "hit_lift": round(obs_hit / n2_hit_mean, 3) if n2_hit_mean > 0 else None,
                "hit_z": round((obs_hit - n2_hit_mean) / n2_hit_sd, 3) if n2_hit_sd > 0 else 0.0,
                "p_hit_one_sided": round((1 + ge_hit_2) / (1 + n_perm), 5),
                "null_pair_mean": round(n2_pair_mean, 4),
                "pair_lift": round(obs_pair / n2_pair_mean, 3) if n2_pair_mean > 0 else None,
                "pair_z": round((obs_pair - n2_pair_mean) / n2_pair_sd, 3) if n2_pair_sd > 0 else 0.0,
                "p_pair_one_sided": round((1 + ge_pair_2) / (1 + n_perm), 5),
            }
        return res

    # --- 6.2(a) Synthetic Planted-Acrophony Monte Carlo Calibration (200 trials) ---
    # Uses exact Linear A tablet/word geometry for primary_c1_occs on same_tablet scope
    cal_types = sorted({o["canonical"] for o in primary_c1_occs})
    cal_orig_mods = [next(o["modifiers"][0] for o in primary_c1_occs if o["canonical"] == t) for t in cal_types]
    cal_base_wsets = [
        [{syls[0]} for _, syls in tablet_clean_words.get(o["parent_object"], [])]
        for o in primary_c1_occs
    ]

    calibration_results = []
    n_mc_trials = 200
    n_inner_perm = 400
    for plant_rate in [0.0, 0.15, 0.30, 0.50]:
        reject_hit = 0
        reject_pair = 0
        obs_lifts = []
        for _ in range(n_mc_trials):
            # Step 1: Generate null modifier assignment (true 0% acrophony baseline)
            sim_mods = cal_orig_mods[:]
            rng.shuffle(sim_mods)
            sim_map = dict(zip(cal_types, sim_mods))

            # Step 2: Plant acrophonic links with probability plant_rate on eligible occurrences
            sim_wsets = []
            for occ, wsets in zip(primary_c1_occs, cal_base_wsets):
                if wsets and plant_rate > 0.0 and rng.random() < plant_rate:
                    m = sim_map[occ["canonical"]]
                    new_ws = list(wsets)
                    ridx = rng.randrange(len(new_ws))
                    new_ws[ridx] = {m}
                    sim_wsets.append(new_ws)
                else:
                    sim_wsets.append(wsets)

            obs_h, obs_p, _, _ = score_acrophony(primary_c1_occs, sim_map, sim_wsets)
            ge_h = 0
            ge_p = 0
            n_h_sum = 0.0
            for _ in range(n_inner_perm):
                pm = sim_mods[:]
                rng.shuffle(pm)
                pmap = dict(zip(cal_types, pm))
                nh, np_, _, _ = score_acrophony(primary_c1_occs, pmap, sim_wsets)
                n_h_sum += nh
                if nh >= obs_h - 1e-12:
                    ge_h += 1
                if np_ >= obs_p - 1e-12:
                    ge_p += 1
            p_h = (1 + ge_h) / (1 + n_inner_perm)
            p_p = (1 + ge_p) / (1 + n_inner_perm)
            if p_h <= 0.05:
                reject_hit += 1
            if p_p <= 0.05:
                reject_pair += 1
            mean_nh = n_h_sum / n_inner_perm
            obs_lifts.append(obs_h / mean_nh if mean_nh > 0 else 1.0)

        calibration_results.append({
            "planted_rate": plant_rate,
            "n_trials": n_mc_trials,
            "n_inner_perm": n_inner_perm,
            "rejection_rate_hit_alpha05": round(reject_hit / n_mc_trials, 4),
            "rejection_rate_pair_alpha05": round(reject_pair / n_mc_trials, 4),
            "mean_observed_hit_lift": round(sum(obs_lifts) / len(obs_lifts), 3),
        })

    # --- 6.2(b) Primary Acrophony Tests (10,000 draws) & Internal Positional Controls ---
    N_PERM = 10000
    acrophony_primary = {
        "window_pm3_initial": run_acrophony_suite(primary_c1_occs, "window_pm3", "initial", N_PERM, False, False),
        "same_tablet_initial": run_acrophony_suite(primary_c1_occs, "same_tablet", "initial", N_PERM, False, True),
        "same_ht_room_initial": run_acrophony_suite(primary_c1_occs, "same_ht_room", "initial", N_PERM, False, False),
    }
    acrophony_positional_controls = {
        "same_tablet_initial": acrophony_primary["same_tablet_initial"],
        "same_tablet_medial": run_acrophony_suite(primary_c1_occs, "same_tablet", "medial", N_PERM, False, True),
        "same_tablet_final": run_acrophony_suite(primary_c1_occs, "same_tablet", "final", N_PERM, False, True),
        "window_pm3_medial": run_acrophony_suite(primary_c1_occs, "window_pm3", "medial", N_PERM, False, False),
        "window_pm3_final": run_acrophony_suite(primary_c1_occs, "window_pm3", "final", N_PERM, False, False),
    }
    acrophony_sensitivity = {
        "same_tablet_edge_intact_sigla_words": run_acrophony_suite(primary_c1_occs, "same_tablet", "initial", N_PERM, True, True),
        "same_tablet_including_AE_modifiers": run_acrophony_suite(sens_ae_c1_occs, "same_tablet", "initial", N_PERM, False, True),
        "window_pm3_including_AE_modifiers": run_acrophony_suite(sens_ae_c1_occs, "window_pm3", "initial", N_PERM, False, False),
    }

    # --- 6.2(c) Acrophony Candidate Atlas (recurring phonetic ligatures freq >= 4) ---
    # Universe of tablets with at least one clean multi-syllable word
    tablets_with_words = {pobj for pobj, wl in tablet_clean_words.items() if wl}
    n_tab_univ = len(tablets_with_words)

    word_tablets: dict[str, set[str]] = collections.defaultdict(set)
    word_initial_syl: dict[str, str] = {}
    for pobj, wl in tablet_clean_words.items():
        for wtxt, syls in wl:
            word_tablets[wtxt].add(pobj)
            word_initial_syl[wtxt] = syls[0]

    lig_tablets_by_type: dict[str, set[str]] = collections.defaultdict(set)
    lig_occ_freq = collections.Counter()
    lig_mod_by_type: dict[str, str] = {}
    for occ in sens_ae_c1_occs:
        can = occ["canonical"]
        lig_occ_freq[can] += 1
        lig_mod_by_type[can] = occ["modifiers"][0]
        if occ["parent_object"] in tablets_with_words:
            lig_tablets_by_type[can].add(occ["parent_object"])

    candidate_atlas = []
    for can, freq in lig_occ_freq.most_common():
        if freq < 4:
            continue
        mod = lig_mod_by_type[can]
        ltabs = lig_tablets_by_type[can]
        n_lt = len(ltabs)
        # Find all words starting with `mod` that co-occur on at least 1 tablet with `can`
        cooc_words = []
        for wtxt, wtabs in word_tablets.items():
            if word_initial_syl[wtxt] != mod:
                continue
            a = len(ltabs & wtabs)
            if a == 0:
                continue
            b = n_lt - a
            c = len(wtabs) - a
            d = n_tab_univ - a - b - c
            exp = (n_lt * len(wtabs)) / n_tab_univ if n_tab_univ > 0 else 0.0
            lift = a / exp if exp > 0 else 0.0
            p_f = fisher_exact_one_sided(a, b, c, d)
            cooc_words.append({
                "word": wtxt,
                "cooc_tablets": a,
                "word_total_tablets": len(wtabs),
                "lift": round(lift, 2),
                "fisher_p": round(p_f, 5),
            })
        cooc_words.sort(key=lambda x: (-x["cooc_tablets"], x["fisher_p"], -x["lift"]))
        candidate_atlas.append({
            "ligature": can,
            "modifier": mod,
            "dual_role_AE": mod in DUAL_ROLE_AE,
            "total_occs": freq,
            "tablets_with_words": n_lt,
            "n_distinct_matching_initial_words": len(cooc_words),
            "top_cooccurring_words": cooc_words[:5],
        })

    # =========================================================================
    # TASK 6.3 — Metrology, Fraction Attachment, Commodity Bundles & Localization
    # =========================================================================
    metro_records = []
    unparsed_qty_count = 0
    qty_attempted_count = 0

    for doc_name, doc in sorted(kc_docs.items()):
        tws = doc.get("transliteratedWords", []) or []
        site = normalize_site(doc.get("site", ""))
        findspot = (doc.get("findspot", "") or "").strip()
        if not findspot and doc_name in nav_by_lineara and nav_by_lineara[doc_name].get("findspot"):
            findspot = str(nav_by_lineara[doc_name]["findspot"]).strip()
        pobj = get_parent_object_id(doc_name, nav_by_lineara)

        for idx, tok in enumerate(tws):
            s_tok = str(tok)
            s_clean = strip_editorial_brackets(norm_subscripts(s_tok))
            group = None
            can = None
            base = None
            if "+" in s_tok:
                parsed = parse_ligature_token(s_tok)
                can = parsed["canonical"]
                base = parsed["base"]
                if parsed["tax_class"].startswith("Class 1"):
                    group = "Class 1 (Phonetic Ligature)"
                elif parsed["tax_class"].startswith("Class 2"):
                    group = "Class 2 (Fraction Ligature)"
                elif parsed["tax_class"].startswith("Class 3"):
                    group = "Class 3 (Composite)"
                else:
                    group = "Class 4 (Damaged)"
            elif s_clean in BARE_CORE_COMMODITIES:
                group = "Bare Core Commodity"
                can = s_clean
                base = s_clean
            else:
                continue

            q = extract_following_quantity(tws, idx)
            if q["found"] or q["unparsed_numeric_like"]:
                qty_attempted_count += 1
                if q["unparsed_numeric_like"]:
                    unparsed_qty_count += 1

            metro_records.append({
                "doc_name": doc_name,
                "parent_object": pobj,
                "site": site,
                "findspot": findspot,
                "group": group,
                "canonical": can,
                "base": base,
                **q,
            })

    parse_rate = (qty_attempted_count - unparsed_qty_count) / qty_attempted_count if qty_attempted_count > 0 else 1.0

    # Group-level metrology summary
    group_names = [
        "Class 1 (Phonetic Ligature)",
        "Class 2 (Fraction Ligature)",
        "Bare Core Commodity",
        "Class 3 (Composite)",
        "Class 4 (Damaged)",
    ]
    metro_by_group: dict[str, dict[str, Any]] = {}
    group_vals: dict[str, list[float]] = {}
    group_frac_counts: dict[str, tuple[int, int]] = {}  # (has_frac, total_quantified)

    for g in group_names:
        recs = [r for r in metro_records if r["group"] == g]
        q_recs = [r for r in recs if r["found"] and r["total_float"] is not None]
        f_recs = [r for r in q_recs if r["has_frac"]]
        vals = [r["total_float"] for r in q_recs]
        group_vals[g] = vals
        group_frac_counts[g] = (len(f_recs), len(q_recs))
        metro_by_group[g] = {
            "total_occurrences": len(recs),
            "quantified_occurrences": len(q_recs),
            "quantified_rate": round(len(q_recs) / len(recs), 4) if recs else 0.0,
            "fraction_attached_count": len(f_recs),
            "fraction_attachment_rate": round(len(f_recs) / len(q_recs), 4) if q_recs else 0.0,
            "quantity_stats": median_iqr(vals),
        }

    # Pairwise comparisons: Class 1 vs Class 2, Class 1 vs Bare, Class 2 vs Bare
    metro_comparisons = {}
    for g1, g2, key in [
        ("Class 1 (Phonetic Ligature)", "Class 2 (Fraction Ligature)", "class1_vs_class2"),
        ("Class 1 (Phonetic Ligature)", "Bare Core Commodity", "class1_vs_bare"),
        ("Class 2 (Fraction Ligature)", "Bare Core Commodity", "class2_vs_bare"),
    ]:
        f1, n1 = group_frac_counts[g1]
        f2, n2 = group_frac_counts[g2]
        p_frac = fisher_exact_two_sided(f1, n1 - f1, f2, n2 - f2)
        mwu = mann_whitney_u_perm(group_vals[g1], group_vals[g2], 10000, rng)
        metro_comparisons[key] = {
            "group1": g1,
            "group2": g2,
            "frac_rate_g1": round(f1 / n1, 4) if n1 else 0.0,
            "frac_rate_g2": round(f2 / n2, 4) if n2 else 0.0,
            "frac_rate_fisher_p_two_sided": round(p_frac, 5),
            "quantity_mwu": mwu,
        }

    # Also per-commodity breakdown (OLE, GRA, CYP: bare vs phonetic ligature vs fraction ligature)
    per_commodity_metro = {}
    for comm in ["OLE", "GRA", "CYP", "VIN", "OLIV"]:
        sub = {}
        for g in ["Bare Core Commodity", "Class 1 (Phonetic Ligature)", "Class 2 (Fraction Ligature)"]:
            recs = [r for r in metro_records if r["base"] == comm and r["group"] == g]
            q_recs = [r for r in recs if r["found"] and r["total_float"] is not None]
            f_recs = [r for r in q_recs if r["has_frac"]]
            sub[g] = {
                "total_occs": len(recs),
                "quantified": len(q_recs),
                "frac_attached": len(f_recs),
                "frac_rate": round(len(f_recs) / len(q_recs), 4) if q_recs else 0.0,
                "stats": median_iqr([r["total_float"] for r in q_recs]),
            }
        per_commodity_metro[comm] = sub

    # --- Within-Tablet Ligature Bundles & Systematic Quantity Ratios (OLE+*, GRA+*, CYP+*) ---
    # All tablets in corpus
    all_tablets = set(tablet_meta.keys())
    n_all_tabs = len(all_tablets)

    # Map ligature -> set of tablets, and (tablet, ligature) -> sum of parsed quantities
    lig_tab_presence: dict[str, set[str]] = collections.defaultdict(set)
    tab_lig_qty_sum: dict[tuple[str, str], float] = collections.defaultdict(float)
    tab_lig_has_qty: dict[tuple[str, str], bool] = collections.defaultdict(bool)

    for r in metro_records:
        if r["base"] in ("OLE", "GRA", "CYP") and r["group"].startswith(("Class 1", "Class 2")):
            lig_tab_presence[r["canonical"]].add(r["parent_object"])
            if r["found"] and r["total_float"] is not None and r["total_float"] > 0:
                tab_lig_qty_sum[(r["parent_object"], r["canonical"])] += r["total_float"]
                tab_lig_has_qty[(r["parent_object"], r["canonical"])] = True

    bundle_pairs = []
    target_ligs = sorted([k for k, tabs in lig_tab_presence.items() if len(tabs) >= 2])
    for i in range(len(target_ligs)):
        for j in range(i + 1, len(target_ligs)):
            l1, l2 = target_ligs[i], target_ligs[j]
            t1, t2 = lig_tab_presence[l1], lig_tab_presence[l2]
            shared = t1 & t2
            a = len(shared)
            if a < 2:
                continue
            b = len(t1) - a
            c = len(t2) - a
            d = n_all_tabs - a - b - c
            p_ab = a / n_all_tabs
            p_a = len(t1) / n_all_tabs
            p_b = len(t2) / n_all_tabs
            pmi = math.log2(p_ab / (p_a * p_b)) if (p_ab > 0 and p_a > 0 and p_b > 0) else 0.0
            p_fish = fisher_exact_one_sided(a, b, c, d)

            # Within-tablet quantity ratios
            ratios = []
            l1_gt = 0
            l2_gt = 0
            ties = 0
            per_tab_detail = []
            for tab in sorted(shared):
                if tab_lig_has_qty[(tab, l1)] and tab_lig_has_qty[(tab, l2)]:
                    q1 = tab_lig_qty_sum[(tab, l1)]
                    q2 = tab_lig_qty_sum[(tab, l2)]
                    if q1 > 0 and q2 > 0:
                        ratios.append(q1 / q2)
                        if q1 > q2:
                            l1_gt += 1
                        elif q2 > q1:
                            l2_gt += 1
                        else:
                            ties += 1
                        per_tab_detail.append({"tablet": tab, "q1": round(q1, 4), "q2": round(q2, 4), "ratio": round(q1 / q2, 3)})

            n_non_tie = l1_gt + l2_gt
            sign_p = binomial_two_sided_p(max(l1_gt, l2_gt), n_non_tie) if n_non_tie > 0 else 1.0

            bundle_pairs.append({
                "lig1": l1,
                "lig2": l2,
                "same_commodity": l1.split("+")[0] == l2.split("+")[0],
                "cooc_tablets": a,
                "lig1_tablets": len(t1),
                "lig2_tablets": len(t2),
                "pmi": round(pmi, 3),
                "fisher_p_one_sided": float(f"{p_fish:.3e}") if p_fish < 1e-4 else round(p_fish, 6),
                "quantified_shared_tablets": len(ratios),
                "median_ratio_q1_over_q2": round(statistics.median(ratios), 3) if ratios else None,
                "l1_gt_l2": l1_gt,
                "l2_gt_l1": l2_gt,
                "ties": ties,
                "sign_test_p_two_sided": round(sign_p, 5),
                "tablet_quantities": per_tab_detail[:10],
            })

    bundle_pairs.sort(key=lambda x: (-x["cooc_tablets"], x["fisher_p_one_sided"]))

    # --- Site & HT-Room Localization of Ligatures ---
    # Filter to non-damaged ligatures with freq >= 3 for NMI & enrichment
    clean_lig_occs = [o for o in lig_occurrences if not o["has_damage"]]
    lig_site_xs = [o["canonical"] for o in clean_lig_occs]
    lig_site_ys = [o["site"] for o in clean_lig_occs]
    nmi_site_obs = compute_nmi(lig_site_xs, lig_site_ys)

    ge_nmi = 0
    shuf_ys = lig_site_ys[:]
    for _ in range(2000):
        rng.shuffle(shuf_ys)
        if compute_nmi(lig_site_xs, shuf_ys) >= nmi_site_obs - 1e-12:
            ge_nmi += 1
    nmi_site_p = (1 + ge_nmi) / 2001.0

    # Site enrichments (Fisher exact one-sided)
    site_totals = collections.Counter(lig_site_ys)
    lig_totals = collections.Counter(lig_site_xs)
    n_clean_lig = len(clean_lig_occs)
    site_enrichments = []
    for lig, ltot in lig_totals.most_common():
        if ltot < 3:
            continue
        l_by_site = collections.Counter(o["site"] for o in clean_lig_occs if o["canonical"] == lig)
        for st, a in l_by_site.most_common():
            if a < 2:
                continue
            b = ltot - a
            c = site_totals[st] - a
            d = n_clean_lig - a - b - c
            pf = fisher_exact_one_sided(a, b, c, d)
            if pf <= 0.05:
                site_enrichments.append({
                    "ligature": lig,
                    "site": st,
                    "count": a,
                    "lig_total": ltot,
                    "site_share_of_lig": round(a / ltot, 3),
                    "fisher_p": float(f"{pf:.3e}") if pf < 1e-4 else round(pf, 6),
                })
    site_enrichments.sort(key=lambda x: (x["fisher_p"], -x["count"]))

    # HT-Room localization
    ht_clean_occs = [o for o in clean_lig_occs if o["site"] == "Haghia Triada" and o["findspot"]]
    ht_xs = [o["canonical"] for o in ht_clean_occs]
    ht_ys = [o["findspot"] for o in ht_clean_occs]
    nmi_ht_room_obs = compute_nmi(ht_xs, ht_ys)
    ge_ht = 0
    shuf_ht = ht_ys[:]
    for _ in range(2000):
        rng.shuffle(shuf_ht)
        if compute_nmi(ht_xs, shuf_ht) >= nmi_ht_room_obs - 1e-12:
            ge_ht += 1
    nmi_ht_room_p = (1 + ge_ht) / 2001.0

    ht_room_totals = collections.Counter(ht_ys)
    ht_lig_totals = collections.Counter(ht_xs)
    n_ht_clean = len(ht_clean_occs)
    ht_room_enrichments = []
    for lig, ltot in ht_lig_totals.most_common():
        if ltot < 3:
            continue
        l_by_rm = collections.Counter(o["findspot"] for o in ht_clean_occs if o["canonical"] == lig)
        for rm, a in l_by_rm.most_common():
            if a < 2:
                continue
            b = ltot - a
            c = ht_room_totals[rm] - a
            d = n_ht_clean - a - b - c
            pf = fisher_exact_one_sided(a, b, c, d)
            if pf <= 0.05:
                ht_room_enrichments.append({
                    "ligature": lig,
                    "ht_room": rm,
                    "count": a,
                    "ht_lig_total": ltot,
                    "room_share_of_lig": round(a / ltot, 3),
                    "fisher_p": float(f"{pf:.3e}") if pf < 1e-4 else round(pf, 6),
                })
    ht_room_enrichments.sort(key=lambda x: (x["fisher_p"], -x["count"]))

    # =========================================================================
    # Assemble JSON Output
    # =========================================================================
    output = {
        "metadata": {
            "branch": "Branch 6 — Minoan Ligature Anatomy, Acrophony & Metrology",
            "seed": SEED,
            "python_stdlib_only": True,
            "zero_semantic_leakage": True,
            "linear_b_control_note": (
                "data/pinned/kaphtor_linear_b_tokens.jsonl contains 13,254 syllabic-only rows "
                "(0 ideograms/ligatures), so acrophony calibration uses (a) 200-trial synthetic "
                "planted-acrophony Monte Carlo FPR/power calibration on exact Linear A corpus geometry "
                "and (b) internal initial vs. medial/final sign-position negative controls."
            ),
            "corpus_counts": {
                "kaphtor_docs": len(kc_docs),
                "navarre_faces": len(nc_docs),
                "sigla_docs": len(sigla_docs),
                "docs_with_ligatures": len({o["doc_name"] for o in lig_occurrences}),
                "total_ligature_occurrences": len(lig_occurrences),
                "distinct_raw_ligature_tokens": len(raw_token_counts),
                "distinct_canonical_ligatures": len(canonical_counts),
            },
        },
        "task_6_1_taxonomy_and_crosswalk": {
            "class_summary": {
                cls: {
                    "occurrences": class_counts[cls],
                    "share_pct": round(100.0 * class_counts[cls] / len(lig_occurrences), 2),
                    "distinct_canonical_forms": len(class_distinct[cls]),
                    "top_forms": collections.Counter(
                        o["canonical"] for o in lig_occurrences if o["tax_class"] == cls
                    ).most_common(15),
                }
                for cls in [
                    "Class 1 (Phonetic/Syllabogram-Modified Commodity)",
                    "Class 2 (Fraction/Metrological-Modified Commodity)",
                    "Class 3 (Composite Sign+Sign Monogram/Compound)",
                    "Class 4 (Damaged/Uncertain)",
                ]
            },
            "dual_role_AE_sensitivity": {
                "total_occurrences": dual_role_ae_occs,
                "forms": dual_role_ae_forms.most_common(),
            },
            "navarre_signs_crosscheck": {
                "category_counts": dict(nav_lig_cat_counts),
                "total_navarre_ligature_entries": len(nav_ligatures),
                "decoded_entries_count": len(nav_lig_decoded_via_unicode),
                "sample_decoded": dict(list(nav_lig_decoded_via_unicode.items())[:25]),
            },
            "sigla_crosswalk_summary": {
                "total_A5xx_A6xx_in_sigla_db": a56_total,
                "decoded_A5xx_A6xx": a56_decoded,
                "A5xx_A6xx_with_cms_seals": a56_with_seals,
                "decoded_A5xx_A6xx_with_cms_seals": a56_decoded_with_seals,
            },
            "sigla_crosswalk_top": crosswalk_rows[:60],
            "sigla_crosswalk_with_seals": [r for r in crosswalk_rows if r["seal_doc_links"] > 0],
        },
        "task_6_2_acrophony": {
            "monte_carlo_calibration": calibration_results,
            "primary_tests": acrophony_primary,
            "internal_positional_controls": acrophony_positional_controls,
            "sensitivity_checks": acrophony_sensitivity,
            "acrophony_candidate_atlas": candidate_atlas,
        },
        "task_6_3_metrology_bundles_localization": {
            "quantity_parser": {
                "fraction_baseline": "Corazza et al. (2020) H16/A24 + exact Unicode vulgar fractions",
                "quantified_or_attempted_entries": qty_attempted_count,
                "unparsed_numeric_like_entries": unparsed_qty_count,
                "parse_rate": round(parse_rate, 5),
            },
            "metrology_by_class": metro_by_group,
            "pairwise_class_comparisons": metro_comparisons,
            "per_commodity_metrology": per_commodity_metro,
            "within_tablet_bundles_and_ratios": bundle_pairs[:40],
            "site_localization": {
                "n_clean_ligature_occs": n_clean_lig,
                "nmi_ligature_site": round(nmi_site_obs, 4),
                "nmi_perm_p": round(nmi_site_p, 5),
                "site_totals": dict(site_totals.most_common()),
                "significant_enrichments_p05": site_enrichments[:30],
            },
            "ht_room_localization": {
                "n_ht_clean_ligature_occs": n_ht_clean,
                "nmi_ligature_ht_room": round(nmi_ht_room_obs, 4),
                "nmi_perm_p": round(nmi_ht_room_p, 5),
                "room_totals": dict(ht_room_totals.most_common()),
                "significant_enrichments_p05": ht_room_enrichments[:30],
            },
        },
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = REPORTS_DIR / "branch6_ligatures.json"
    json_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    # =========================================================================
    # Generate Markdown Report (100% derived from `output` dict for consistency)
    # =========================================================================
    md = build_markdown_report(output)
    md_path = REPORTS_DIR / "branch6_ligatures.md"
    md_path.write_text(md, encoding="utf-8")

    print(f"Wrote {json_path} ({json_path.stat().st_size:,} bytes)")
    print(f"Wrote {md_path} ({md_path.stat().st_size:,} bytes)")
    print("\n=== HEADLINE SUMMARY ===")
    print("Total ligatures:", output["metadata"]["corpus_counts"]["total_ligature_occurrences"],
          "across", output["metadata"]["corpus_counts"]["distinct_raw_ligature_tokens"], "raw /",
          output["metadata"]["corpus_counts"]["distinct_canonical_ligatures"], "canonical forms")
    for cls, info in output["task_6_1_taxonomy_and_crosswalk"]["class_summary"].items():
        print(f"  {cls}: {info['occurrences']} ({info['share_pct']}%), {info['distinct_canonical_forms']} canonical forms")
    print("SigLA A5xx/A6xx:", output["task_6_1_taxonomy_and_crosswalk"]["sigla_crosswalk_summary"])
    print("\nMC Calibration:")
    for row in calibration_results:
        print(f"  plant={row['planted_rate']:.2f}: rej_hit={row['rejection_rate_hit_alpha05']:.3f}, rej_pair={row['rejection_rate_pair_alpha05']:.3f}, lift={row['mean_observed_hit_lift']}")
    print("\nAcrophony Primary:")
    for k, v in acrophony_primary.items():
        n1 = v["null1_modifier_perm"]
        n2 = v.get("null2_stratified_doc_shuffle")
        n2s = f" | Null2 p_hit={n2['p_hit_one_sided']}, lift={n2['hit_lift']}" if n2 else ""
        print(f"  {k}: hit={v['obs_hit_rate']} ({v['obs_hits']}/{v['n_eligible_occs']}), Null1 p_hit={n1['p_hit_one_sided']}, lift={n1['hit_lift']}, p_pair={n1['p_pair_one_sided']}{n2s}")
    print("\nPositional Controls (same_tablet):")
    for k in ["same_tablet_initial", "same_tablet_medial", "same_tablet_final"]:
        v = acrophony_positional_controls[k]
        n1 = v["null1_modifier_perm"]
        print(f"  {k}: hit={v['obs_hit_rate']}, lift={n1['hit_lift']}, p_hit={n1['p_hit_one_sided']}, p_pair={n1['p_pair_one_sided']}")
    print("\nMetrology parse rate:", output["task_6_3_metrology_bundles_localization"]["quantity_parser"])
    for k, v in metro_comparisons.items():
        print(f"  {k}: frac {v['frac_rate_g1']} vs {v['frac_rate_g2']} (p={v['frac_rate_fisher_p_two_sided']}), MWU p={v['quantity_mwu']['p_perm_two_sided']} r={v['quantity_mwu']['rank_biserial_r']}")
    print("\nLocalization:")
    print("  Site NMI:", output["task_6_3_metrology_bundles_localization"]["site_localization"]["nmi_ligature_site"],
          "p=", output["task_6_3_metrology_bundles_localization"]["site_localization"]["nmi_perm_p"])
    print("  HT Room NMI:", output["task_6_3_metrology_bundles_localization"]["ht_room_localization"]["nmi_ligature_ht_room"],
          "p=", output["task_6_3_metrology_bundles_localization"]["ht_room_localization"]["nmi_perm_p"])


def build_markdown_report(out: dict[str, Any]) -> str:
    meta = out["metadata"]
    cc = meta["corpus_counts"]
    t1 = out["task_6_1_taxonomy_and_crosswalk"]
    t2 = out["task_6_2_acrophony"]
    t3 = out["task_6_3_metrology_bundles_localization"]

    lines: list[str] = []
    lines.append("# Branch 6 — Minoan Ligature Anatomy, Acrophony & Metrology")
    lines.append("")
    lines.append(f"**Seed:** `{meta['seed']}` | **Engine:** Pure Python 3.13 stdlib | **Semantic Leakage:** Zero (structural corpora only)")
    lines.append("")
    lines.append("> **Calibration & Control Transparency:** `data/pinned/kaphtor_linear_b_tokens.jsonl` contains `13,254` syllabic-only rows (`0` ideograms/ligatures). Accordingly, acrophony testing is calibrated via (a) a `200`-trial synthetic planted-acrophony Monte Carlo FPR/power benchmark on the exact Linear A tablet/word geometry, and (b) internal `initial` vs. `medial`/`final` sign-position negative controls.")
    lines.append("")

    # --- Executive Summary ---
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"- **Corpus Ligature Inventory:** `{cc['total_ligature_occurrences']}` `+`-ligature occurrences across `{cc['docs_with_ligatures']}` documents (`{cc['distinct_raw_ligature_tokens']}` distinct raw tokens; `{cc['distinct_canonical_ligatures']}` distinct canonical forms) out of `{cc['kaphtor_docs']}` Kaphtor documents.")
    sw = t1["sigla_crosswalk_summary"]
    lines.append(f"- **SigLA `A5xx/A6xx` Crosswalk:** `{sw['decoded_A5xx_A6xx']}/{sw['total_A5xx_A6xx_in_sigla_db']}` attested `A5xx/A6xx` codes decoded to exact `+`-ligatures (`{sw['decoded_A5xx_A6xx_with_cms_seals']}` directly linked to CMS seal impressions).")
    st_init = t2["primary_tests"]["same_tablet_initial"]
    n1 = st_init["null1_modifier_perm"]
    n2 = st_init["null2_stratified_doc_shuffle"]
    lines.append(
        f"- **Acrophony Test (`same_tablet`, `initial` syllable):** Observed hit rate `{st_init['obs_hit_rate']:.4f}` (`{st_init['obs_hits']}/{st_init['n_eligible_occs']}` eligible Class 1 occurrences); "
        f"Null 1 (modifier permutation) lift `{n1['hit_lift']}x`, `p = {n1['p_hit_one_sided']}`; "
        f"Null 2 (stratified document shuffle) lift `{n2['hit_lift']}x`, `p = {n2['p_hit_one_sided']}`."
    )
    qp = t3["quantity_parser"]
    c12 = t3["pairwise_class_comparisons"]["class1_vs_class2"]
    c1b = t3["pairwise_class_comparisons"]["class1_vs_bare"]
    c2b = t3["pairwise_class_comparisons"]["class2_vs_bare"]
    lines.append(
        f"- **Metrology & Fraction Attachment:** Quantity parse rate `{qp['parse_rate']*100:.2f}%` (`{qp['quantified_or_attempted_entries'] - qp['unparsed_numeric_like_entries']}/{qp['quantified_or_attempted_entries']}`). "
        f"Fraction attachment: Class 1 `{c12['frac_rate_g1']*100:.1f}%` vs. Class 2 `{c12['frac_rate_g2']*100:.1f}%` (Fisher `p = {c12['frac_rate_fisher_p_two_sided']}`) vs. Bare Commodities `{c1b['frac_rate_g2']*100:.1f}%` (Class 1 vs. Bare `p = {c1b['frac_rate_fisher_p_two_sided']}`, Class 2 vs. Bare `p = {c2b['frac_rate_fisher_p_two_sided']}`)."
    )
    sl = t3["site_localization"]
    hl = t3["ht_room_localization"]
    lines.append(
        f"- **Spatial Localization:** `NMI(ligature; site) = {sl['nmi_ligature_site']}` (`p = {sl['nmi_perm_p']}`); "
        f"within Haghia Triada, `NMI(ligature; HT room) = {hl['nmi_ligature_ht_room']}` (`p = {hl['nmi_perm_p']}`)."
    )
    lines.append("")

    # --- Task 6.1 ---
    lines.append("## Task 6.1 — 4-Class Ligature Taxonomy & SigLA `A5xx/A6xx` ↔ CMS Seal Crosswalk")
    lines.append("")
    lines.append("### 6.1.1 Mutually Exclusive Ligature Taxonomy")
    lines.append("")
    lines.append("| Class | Occurrences | Share (%) | Distinct Canonical Forms | Top Forms (Count) |")
    lines.append("|---|---:|---:|---:|---|")
    for cls, info in t1["class_summary"].items():
        top_str = ", ".join(f"`{k}` ({v})" for k, v in info["top_forms"][:6])
        lines.append(f"| {cls} | {info['occurrences']} | {info['share_pct']:.2f}% | {info['distinct_canonical_forms']} | {top_str} |")
    lines.append("")
    ae = t1["dual_role_AE_sensitivity"]
    ae_str = ", ".join(f"`{k}` ({v})" for k, v in ae["forms"])
    lines.append(f"- **Dual-Role `A`/`E` Sensitivity Flag:** `{ae['total_occurrences']}` commodity-ligature occurrences carry `A` or `E` ({ae_str}). In the primary taxonomy, `E`-modified commodities (`CYP+E`, `OLE+E`, `GRA+E`, `*412+E`) are assigned to Class 2 (metrological fraction `E = 1/4`) while `A`/`E` are jointly tracked in acrophony sensitivity runs.")
    ns_chk = t1["navarre_signs_crosscheck"]
    lines.append(f"- **`navarre_signs.json` Cross-Check:** `{ns_chk['total_navarre_ligature_entries']}` entries (`{ns_chk['category_counts'].get('ligature', 0)}` `ligature` + `{ns_chk['category_counts'].get('compound_logogram', 0)}` `compound_logogram`); `{ns_chk['decoded_entries_count']}` directly cross-linked to Kaphtor `+`-decompositions via Unicode codepoints or compound readings.")
    lines.append("")

    lines.append("### 6.1.2 Automated `SigLA A5xx/A6xx ↔ Decomposed Ligature ↔ CMS Seal` Crosswalk")
    lines.append("")
    lines.append("#### Top Decoded `A5xx/A6xx` Ligatures Linked to CMS Seals")
    lines.append("")
    lines.append("| SigLA Code | Decoded Ligature | Decode Method | SigLA Occs | Seal Links | CMS IDs | Top Seal Motifs |")
    lines.append("|---|---|---|---:|---:|---|---|")
    seal_rows = [r for r in t1["sigla_crosswalk_with_seals"] if r["is_A5xx_A6xx"]]
    for r in seal_rows[:25]:
        dec = f"`{r['decoded_ligature']}`" if r["decoded_ligature"] else "*(undecoded)*"
        cms = ", ".join(r["cms_ids"][:3]) + ("..." if len(r["cms_ids"]) > 3 else "")
        mot = ", ".join(f"{m} ({c})" for m, c in r["top_seal_motifs"][:3])
        lines.append(f"| `{r['sigla_code']}` | {dec} | {r['decode_method'] or '—'} | {r['sigla_occs']} | {r['seal_doc_links']} | {cms} | {mot} |")
    lines.append("")

    lines.append("#### Top High-Frequency `A5xx/A6xx` Codes (Overall)")
    lines.append("")
    lines.append("| SigLA Code | Decoded Ligature | Taxonomy Class | SigLA Occs | SigLA Docs | Seal Links |")
    lines.append("|---|---|---|---:|---:|---:|")
    top_a56 = [r for r in t1["sigla_crosswalk_top"] if r["is_A5xx_A6xx"]][:20]
    for r in top_a56:
        dec = f"`{r['decoded_ligature']}`" if r["decoded_ligature"] else "*(undecoded)*"
        tc = r["taxonomy_class"] or "—"
        lines.append(f"| `{r['sigla_code']}` | {dec} | {tc} | {r['sigla_occs']} | {r['sigla_docs']} | {r['seal_doc_links']} |")
    lines.append("")

    # --- Task 6.2 ---
    lines.append("## Task 6.2 — Permutation-Validated Test of Minoan Acrophony")
    lines.append("")
    lines.append("### 6.2.1 Synthetic Planted-Acrophony Monte Carlo Calibration (`200` trials)")
    lines.append("")
    lines.append("| Planted Acrophony Rate | Trials | Inner Perms | Rejection Rate (Hit, α=0.05) | Rejection Rate (Pair, α=0.05) | Mean Observed Hit Lift |")
    lines.append("|---:|---:|---:|---:|---:|---:|")
    for row in t2["monte_carlo_calibration"]:
        lines.append(
            f"| {row['planted_rate']*100:.0f}% | {row['n_trials']} | {row['n_inner_perm']} | "
            f"{row['rejection_rate_hit_alpha05']:.4f} | {row['rejection_rate_pair_alpha05']:.4f} | {row['mean_observed_hit_lift']:.3f}x |"
        )
    lines.append("")

    lines.append("### 6.2.2 Primary Acrophony Tests (`10,000` Permutations) & Positional Controls")
    lines.append("")
    lines.append("| Test / Control | Scope | Position | Eligible Occs | Obs Hit Rate | Null 1 Mean | Null 1 Lift | Null 1 `p` (Hit) | Null 1 `p` (Pair) | Null 2 Lift | Null 2 `p` (Hit) |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    ordered_tests = [
        ("Primary: Immediate Window", t2["primary_tests"]["window_pm3_initial"]),
        ("Primary: Same Tablet", t2["primary_tests"]["same_tablet_initial"]),
        ("Primary: Same HT Room (excl. tablet)", t2["primary_tests"]["same_ht_room_initial"]),
        ("Control: Same Tablet (Medial)", t2["internal_positional_controls"]["same_tablet_medial"]),
        ("Control: Same Tablet (Final)", t2["internal_positional_controls"]["same_tablet_final"]),
        ("Control: Window ±3 (Medial)", t2["internal_positional_controls"]["window_pm3_medial"]),
        ("Control: Window ±3 (Final)", t2["internal_positional_controls"]["window_pm3_final"]),
        ("Sensitivity: Edge-Intact SigLA Words", t2["sensitivity_checks"]["same_tablet_edge_intact_sigla_words"]),
        ("Sensitivity: Including `A`/`E` Modifiers (Tablet)", t2["sensitivity_checks"]["same_tablet_including_AE_modifiers"]),
        ("Sensitivity: Including `A`/`E` Modifiers (Window ±3)", t2["sensitivity_checks"]["window_pm3_including_AE_modifiers"]),
    ]
    for label, d in ordered_tests:
        n1 = d["null1_modifier_perm"]
        n2 = d.get("null2_stratified_doc_shuffle")
        n2_lift = f"{n2['hit_lift']:.3f}x" if n2 and n2["hit_lift"] is not None else "—"
        n2_p = f"{n2['p_hit_one_sided']:.5f}" if n2 else "—"
        n1_lift = f"{n1['hit_lift']:.3f}x" if n1["hit_lift"] is not None else "—"
        lines.append(
            f"| {label} | `{d['scope']}` | `{d['position']}` | {d['n_eligible_occs']} | "
            f"{d['obs_hit_rate']:.4f} | {n1['null_hit_mean']:.4f} | {n1_lift} | {n1['p_hit_one_sided']:.5f} | "
            f"{n1['p_pair_one_sided']:.5f} | {n2_lift} | {n2_p} |"
        )
    lines.append("")

    lines.append("### 6.2.3 Acrophony Candidate Atlas (Recurring Phonetic Ligatures, `freq >= 4`)")
    lines.append("")
    lines.append("| Ligature | Mod | Dual `A`/`E` | Total Occs | Tablets w/ Words | Top Co-occurring `SYL-` Words (Count, Lift, Fisher `p`) |")
    lines.append("|---|---|---|---:|---:|---|")
    for row in t2["acrophony_candidate_atlas"]:
        wstr = "; ".join(
            f"`{w['word']}` (n={w['cooc_tablets']}/{w['word_total_tablets']}, {w['lift']}x, p={w['fisher_p']})"
            for w in row["top_cooccurring_words"][:3]
        ) or "*(none)*"
        lines.append(
            f"| `{row['ligature']}` | `{row['modifier']}` | {'Yes' if row['dual_role_AE'] else 'No'} | "
            f"{row['total_occs']} | {row['tablets_with_words']} | {wstr} |"
        )
    lines.append("")

    # --- Task 6.3 ---
    lines.append("## Task 6.3 — Metrology, Fraction Attachment, Commodity Bundles & Localization")
    lines.append("")
    lines.append("### 6.3.1 Quantity Magnitude & Fraction-Attachment Rates by Class")
    lines.append("")
    lines.append("| Class | Total Occs | Quantified | Quantified Rate | Fraction-Attached | Fraction Rate | Median Qty | IQR (Q25–Q75) | Mean Qty |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for g, info in t3["metrology_by_class"].items():
        st = info["quantity_stats"]
        med = f"{st['median']:.2f}" if st["median"] is not None else "—"
        iqr = f"{st['q25']:.2f}–{st['q75']:.2f}" if st["q25"] is not None else "—"
        mn = f"{st['mean']:.2f}" if st["mean"] is not None else "—"
        lines.append(
            f"| {g} | {info['total_occurrences']} | {info['quantified_occurrences']} | "
            f"{info['quantified_rate']*100:.1f}% | {info['fraction_attached_count']} | "
            f"{info['fraction_attachment_rate']*100:.1f}% | {med} | {iqr} | {mn} |"
        )
    lines.append("")

    lines.append("#### Pairwise Statistical Comparisons")
    lines.append("")
    lines.append("| Comparison | Frac Rate G1 vs G2 | Fisher `p` (2-sided) | Mann-Whitney `U` | Rank-Biserial `r` | MWU Perm `p` (2-sided) |")
    lines.append("|---|---|---|---|---:|---:|")
    for k, c in t3["pairwise_class_comparisons"].items():
        mwu = c["quantity_mwu"]
        lines.append(
            f"| {c['group1']} vs. {c['group2']} | {c['frac_rate_g1']*100:.1f}% vs. {c['frac_rate_g2']*100:.1f}% | "
            f"`{c['frac_rate_fisher_p_two_sided']}` | {mwu['U']} | {mwu['rank_biserial_r']} | `{mwu['p_perm_two_sided']}` |"
        )
    lines.append("")

    lines.append("### 6.3.2 Within-Tablet Ligature Bundles & Systematic Quantity Ratios (`OLE+*`, `GRA+*`, `CYP+*`)")
    lines.append("")
    lines.append("| Pair | Co-occ Tablets | PMI | Fisher `p` | Quantified Shared | Median Ratio (`q1/q2`) | `q1 > q2` vs `q2 > q1` (Ties) | Sign Test `p` |")
    lines.append("|---|---:|---:|---:|---:|---:|---|---:|")
    for b in t3["within_tablet_bundles_and_ratios"][:20]:
        med_r = f"{b['median_ratio_q1_over_q2']:.3f}" if b["median_ratio_q1_over_q2"] is not None else "—"
        lines.append(
            f"| `{b['lig1']}` : `{b['lig2']}` | {b['cooc_tablets']} | {b['pmi']:.3f} | `{b['fisher_p_one_sided']}` | "
            f"{b['quantified_shared_tablets']} | {med_r} | {b['l1_gt_l2']} vs {b['l2_gt_l1']} ({b['ties']}) | `{b['sign_test_p_two_sided']}` |"
        )
    lines.append("")

    lines.append("### 6.3.3 Site & Haghia Triada Room Localization")
    lines.append("")
    lines.append(f"- **Site Localization:** `NMI(ligature; site) = {sl['nmi_ligature_site']}` (`p = {sl['nmi_perm_p']}`, `n = {sl['n_clean_ligature_occs']}` clean ligature occurrences).")
    lines.append(f"- **HT Room Localization:** `NMI(ligature; HT room) = {hl['nmi_ligature_ht_room']}` (`p = {hl['nmi_perm_p']}`, `n = {hl['n_ht_clean_ligature_occs']}` clean HT ligatures with recorded findspot).")
    lines.append("")
    lines.append("#### Significant Site Enrichments (`p <= 0.05`)")
    lines.append("")
    lines.append("| Ligature | Site | Count / Total | Site Share | Fisher `p` |")
    lines.append("|---|---|---:|---:|---:|")
    for e in sl["significant_enrichments_p05"][:15]:
        lines.append(f"| `{e['ligature']}` | {e['site']} | {e['count']}/{e['lig_total']} | {e['site_share_of_lig']*100:.1f}% | `{e['fisher_p']}` |")
    lines.append("")

    lines.append("#### Significant Haghia Triada Room Enrichments (`p <= 0.05`)")
    lines.append("")
    lines.append("| Ligature | HT Findspot / Room | Count / HT Total | Room Share | Fisher `p` |")
    lines.append("|---|---|---:|---:|---:|")
    for e in hl["significant_enrichments_p05"][:15]:
        lines.append(f"| `{e['ligature']}` | {e['ht_room']} | {e['count']}/{e['ht_lig_total']} | {e['room_share_of_lig']*100:.1f}% | `{e['fisher_p']}` |")
    lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    main()
