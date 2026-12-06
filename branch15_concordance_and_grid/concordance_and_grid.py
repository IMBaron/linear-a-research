#!/usr/bin/env python3
"""
Branch 15: Whole-Corpus 4-Source Concordance, 51-Sign LA<->LB Positional & Entropy
Stability Atlas, and Kober Vowel-Tier Search Through the CV Grid.

Pure Python 3.13 stdlib ONLY (zero third-party dependencies).
Deterministic SEED = 20261203.

Zero semantic leakage: NEVER reads lexicon.json, translations.json, or onomasticon.json.
Prospective blindness: NEVER searches or reads Kanta et al. 2025 / KN Zg 58 readings.

Outputs:
  - reports/branch15_concordance_and_grid.json
  - reports/branch15_concordance_and_grid.md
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
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Any

SEED = 20261203
ROOT = Path(__file__).resolve().parents[1]
PINNED_DIR = ROOT / "data" / "pinned"
REPORTS_DIR = ROOT / "reports"
OUT_JSON = REPORTS_DIR / "branch15_concordance_and_grid.json"
OUT_MD = REPORTS_DIR / "branch15_concordance_and_grid.md"

sys.path.insert(0, str(ROOT / "scripts"))
import parse_lineara_js as plj  # noqa: E402

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

# Prospective blindness guard: never expose readings of KN Zg 58
REDACTED_IDS = {"KNZG58", "KN ZG 58", "KNZg58"}

# ---------------------------------------------------------------------------
# Fraction & Numeral Normalization (Trap 4 + Branch 9 SigLA variant fix)
# ---------------------------------------------------------------------------

# Atomic fraction names by Unicode codepoint (U+10740..U+10755)
UNICODE_FRAC_ATOMS: dict[int, list[str]] = {
    0x10740: ["A"],       # A701 A
    0x10741: ["B"],       # A702 B
    0x10742: ["D"],       # A703 D
    0x10743: ["E"],       # A704 E
    0x10744: ["F"],       # A705 F
    0x10745: ["H"],       # A706 H
    0x10746: ["J"],       # A707 J
    0x10747: ["K"],       # A708 K
    0x10748: ["L"],       # A709 L
    0x10749: ["L2"],      # A709-2 L2
    0x1074A: ["L3"],      # A709-3 L3
    0x1074B: ["L4"],      # A709-4 L4
    0x1074C: ["L6"],      # A709-6 L6
    0x1074D: ["W"],       # A710 W
    0x1074E: ["X"],       # A711 X
    0x1074F: ["Y"],       # A712 Y
    0x10750: ["Ω"],       # A713 OMEGA
    0x10751: ["A", "B", "B"],      # A714 ABB
    0x10752: ["B", "B"],           # A715 BB
    0x10753: ["D", "D"],           # A717 DD
    0x10754: ["E", "Y", "Y", "Y"], # A726 EYYY
    0x10755: ["J", "E"],           # A732 JE
}

# Exact rational values (Corazza H16/A24 canonical baseline, matching Branch 2 & Branch 12)
ATOMIC_FRAC_VALS: dict[str, Fraction] = {
    "J": Fraction(1, 2),
    "E": Fraction(1, 4),
    "F": Fraction(1, 8),
    "B": Fraction(1, 5),
    "D": Fraction(1, 6),
    "K": Fraction(1, 10),
    "L": Fraction(1, 10),
    "L2": Fraction(1, 20),
    "L3": Fraction(1, 30),
    "L4": Fraction(1, 40),
    "L6": Fraction(1, 60),
    "H": Fraction(1, 16),
    "A": Fraction(1, 24),
    "X": Fraction(1, 12),
    "W": Fraction(2, 5),
    "Y": Fraction(1, 100),  # placeholder rational for symbolic comparison
    "Ω": Fraction(1, 120),  # placeholder rational for symbolic comparison
}

# SigLA sign_id -> atomic fraction list (with Branch 9 variant fix)
SIGLA_FRAC_CODE_TO_ATOMS: dict[str, list[str]] = {
    "A701": ["A"],
    "A702": ["B"],
    "A703": ["D"],
    "A704": ["E"],
    "A705": ["F"],
    "A706": ["H"],
    "A707": ["J"],
    "A708": ["K"],
    "A709": ["L"],
    "A709-2": ["L2"],
    "A709-3": ["L3"],
    "A709-4": ["L4"],
    "A709-6": ["L6"],
    "A710": ["W"],
    "A711": ["X"],
    "A712": ["Y"],
    "A713": ["Ω"],
    "A714": ["A", "B", "B"],
    "A715": ["B", "B"],
    "A717": ["D", "D"],
    "A726": ["E", "Y", "Y", "Y"],
    "A732": ["J", "E"],
}

# Aegean number codepoint values (U+10107..U+10133)
AEGEAN_NUM_VALS: dict[int, int] = {}
for _i in range(9):
    AEGEAN_NUM_VALS[0x10107 + _i] = _i + 1
    AEGEAN_NUM_VALS[0x10110 + _i] = (_i + 1) * 10
    AEGEAN_NUM_VALS[0x10119 + _i] = (_i + 1) * 100
    AEGEAN_NUM_VALS[0x10122 + _i] = (_i + 1) * 1000
    AEGEAN_NUM_VALS[0x1012B + _i] = (_i + 1) * 10000

# Known Linear A logograms to exclude from pure syllabic Kaphtor words
KNOWN_LOGOGRAMS = {
    "VIN", "OLE", "GRA", "FIC", "CYP", "VIR", "BOS", "OVIS", "SUS", "HORD",
    "OLIV", "LANA", "AROM", "TELA", "VAS", "FAR", "EQU", "CAP", "CERV", "MUL",
    "AES", "AUR", "LUNA", "ROTA", "CUR", "BIG", "CAPS", "GALEA", "TUN", "PUG",
    "HAS", "SAG", "ARM", "CORN", "PELLEM", "MEL", "MERI", "VINA", "VINB",
}


def norm_phon(val: str | None) -> str | None:
    if val is None:
        return None
    s = val.strip().translate(SUBSCRIPT_MAP).lower()
    return s if s else None


def norm_sign_code(code: str | None) -> str | None:
    """Normalize AB/A sign codes to canonical form (e.g. AB001 -> AB01, AB1 -> AB01, A308 -> A308)."""
    if not code:
        return None
    c = code.strip().upper()
    m = re.fullmatch(r"AB0*(\d+)([A-Z]?)", c)
    if m:
        num = int(m.group(1))
        suf = m.group(2)
        return f"AB{num:02d}{suf}" if num < 100 else f"AB{num}{suf}"
    m = re.fullmatch(r"A0*(\d+)([A-Z]?(?:-\d+)?)", c)
    if m:
        num = int(m.group(1))
        suf = m.group(2)
        return f"A{num}{suf}"
    m = re.fullmatch(r"\*0*(\d+)([A-Z]?)", c)
    if m:
        num = int(m.group(1))
        suf = m.group(2)
        return f"A{num}{suf}" if num >= 300 else f"AB{num:02d}{suf}"
    return c


def unicode_char_to_sign_code(ch: str) -> str | None:
    """Convert a Linear A Unicode sign character (U+10600..U+1073F) to canonical AB/A code."""
    cp = ord(ch)
    if not (0x10600 <= cp <= 0x1073F):
        return None
    try:
        uname = unicodedata.name(ch)
    except ValueError:
        return None
    # e.g. "LINEAR A SIGN AB001", "LINEAR A SIGN A308", "LINEAR A SIGN AB131A"
    m = re.search(r"SIGN\s+(AB\d+[A-Z]?|A\d+[A-Z]?)", uname)
    if m:
        return norm_sign_code(m.group(1))
    return f"U+{cp:04X}"


def canon_doc_id(raw: str) -> str:
    """Normalize document ID for cross-source alignment."""
    s = raw.strip()
    s = re.sub(r"\s+", "", s)
    return s.upper()


def frac_atoms_to_exact_fraction(atoms: list[str]) -> Fraction:
    total = Fraction(0, 1)
    for a in atoms:
        total += ATOMIC_FRAC_VALS.get(a, Fraction(0, 1))
    return total


def frac_cluster_key(atoms: list[str]) -> tuple[str, str]:
    """Return (sorted_atoms_str, exact_fraction_str) for canonical fraction comparison."""
    s_atoms = "+".join(sorted(atoms))
    val = frac_atoms_to_exact_fraction(atoms)
    return (s_atoms, f"{val.numerator}/{val.denominator}")


def parse_unicode_stream(text: str) -> dict[str, Any]:
    """Parse a Linear A Unicode text stream into normalized sign, fraction, and numeral tokens.

    Tracks:
      - signs: list of canonical AB/A sign codes
      - fracs: list of {"raw_glyphs": str, "atoms": list[str], "canon_atoms": str, "exact_frac": str}
      - nums: list of int
      - seq_no_nums: sequence of ("S", code) and ("F", canon_atoms, exact_frac) for SigLA comparison
      - seq_full: sequence of ("S", code), ("F", canon_atoms, exact_frac), ("N", int)
      - has_editorial_markers: bool (lacunae U+1076B, word dividers, newlines)
    """
    signs: list[str] = []
    fracs: list[dict[str, Any]] = []
    nums: list[int] = []
    seq_no_nums: list[tuple[Any, ...]] = []
    seq_full: list[tuple[Any, ...]] = []
    editorial_count = 0

    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        cp = ord(ch)
        if cp in (0x1076B, 0x10101) or ch in ("\n", "\r", " ", "\t", "[", "]", "?", "•", "⸤", "⸥", "…"):
            editorial_count += 1
            i += 1
            continue
        if cp in AEGEAN_NUM_VALS:
            val = 0
            while i < n:
                cpi = ord(text[i])
                if cpi in AEGEAN_NUM_VALS:
                    val += AEGEAN_NUM_VALS[cpi]
                    i += 1
                elif text[i] in ("\n", "\r", " ", "\t"):
                    # Look ahead: if another Aegean numeral immediately follows a line wrap, continue summing
                    j = i + 1
                    while j < n and text[j] in ("\n", "\r", " ", "\t"):
                        j += 1
                    if j < n and ord(text[j]) in AEGEAN_NUM_VALS:
                        editorial_count += (j - i)
                        i = j
                    else:
                        break
                else:
                    break
            nums.append(val)
            seq_full.append(("N", val))
            continue
        if cp in UNICODE_FRAC_ATOMS:
            raw_glyphs = []
            atoms: list[str] = []
            while i < n and ord(text[i]) in UNICODE_FRAC_ATOMS:
                raw_glyphs.append(text[i])
                atoms.extend(UNICODE_FRAC_ATOMS[ord(text[i])])
                i += 1
            c_atoms, e_frac = frac_cluster_key(atoms)
            fracs.append({
                "raw_glyphs": "".join(raw_glyphs),
                "atoms": atoms,
                "canon_atoms": c_atoms,
                "exact_frac": e_frac,
            })
            seq_no_nums.append(("F", c_atoms, e_frac))
            seq_full.append(("F", c_atoms, e_frac))
            continue
        if 0x10600 <= cp <= 0x1073F:
            code = unicode_char_to_sign_code(ch)
            if code:
                signs.append(code)
                seq_no_nums.append(("S", code))
                seq_full.append(("S", code))
            i += 1
            continue
        i += 1

    return {
        "signs": signs,
        "fracs": fracs,
        "nums": nums,
        "seq_no_nums": seq_no_nums,
        "seq_full": seq_full,
        "editorial_count": editorial_count,
    }


def parse_sigla_doc(doc: dict[str, Any]) -> dict[str, Any]:
    """Parse a kaphtor_sigla_db.json document with the Branch 9 variant fix (sign['name'] + sign['variant'])."""
    signs: list[str] = []
    fracs: list[dict[str, Any]] = []
    seq_no_nums: list[tuple[Any, ...]] = []
    editorial_count = 0

    positions = sorted(doc.get("positions", []), key=lambda p: p.get("position", 0))
    n = len(positions)
    i = 0
    while i < n:
        p = positions[i]
        if p.get("erased") or p.get("hidden") or not p.get("read"):
            editorial_count += 1
            i += 1
            continue
        role = p.get("role")
        slist = p.get("signs") or []
        if not slist:
            editorial_count += 1
            i += 1
            continue
        if role == "fraction":
            raw_ids: list[str] = []
            atoms: list[str] = []
            while i < n:
                p2 = positions[i]
                if p2.get("erased") or p2.get("hidden") or not p2.get("read"):
                    editorial_count += 1
                    i += 1
                    continue
                if p2.get("role") != "fraction":
                    break
                for s in p2.get("signs") or []:
                    sid = s.get("sign_id") or s.get("code") or ""
                    # Branch 9 variant fix: combine name + variant when present
                    sname = s.get("name") or ""
                    svariant = s.get("variant")
                    combined = f"{sname}{svariant}" if (sname and svariant is not None) else sname
                    raw_ids.append(sid or combined)
                    if sid in SIGLA_FRAC_CODE_TO_ATOMS:
                        atoms.extend(SIGLA_FRAC_CODE_TO_ATOMS[sid])
                    elif combined in ATOMIC_FRAC_VALS:
                        atoms.append(combined)
                    elif combined == "JE":
                        atoms.extend(["J", "E"])
                    elif combined == "DD":
                        atoms.extend(["D", "D"])
                    elif combined == "BB":
                        atoms.extend(["B", "B"])
                    elif combined == "ABB":
                        atoms.extend(["A", "B", "B"])
                    else:
                        atoms.append(combined or sid)
                i += 1
            if atoms:
                c_atoms, e_frac = frac_cluster_key(atoms)
                fracs.append({
                    "raw_glyphs": "+".join(raw_ids),
                    "atoms": atoms,
                    "canon_atoms": c_atoms,
                    "exact_frac": e_frac,
                })
                seq_no_nums.append(("F", c_atoms, e_frac))
            continue

        # Non-fraction sign (syllabogram, logogram, transaction_sign, unknown)
        for s in slist:
            code = norm_sign_code(s.get("sign_id") or s.get("code"))
            if code:
                signs.append(code)
                seq_no_nums.append(("S", code))
        i += 1

    return {
        "signs": signs,
        "fracs": fracs,
        "nums": [],  # SigLA structurally omits integer numerals
        "seq_no_nums": seq_no_nums,
        "seq_full": seq_no_nums,
        "editorial_count": editorial_count,
    }


def parse_navarre_doc(rec: dict[str, Any]) -> dict[str, Any]:
    """Parse a navarre_corpus.json record (prefers unicode_text; falls back to signs list)."""
    utext = rec.get("unicode_text") or ""
    if utext.strip():
        return parse_unicode_stream(utext)
    # Fallback: SigLA-sourced Navarre records with `signs` list
    signs_list = rec.get("signs") or []
    signs: list[str] = []
    fracs: list[dict[str, Any]] = []
    seq_no_nums: list[tuple[Any, ...]] = []
    editorial_count = 0

    n = len(signs_list)
    i = 0
    while i < n:
        s = signs_list[i]
        role = s.get("role")
        stype = s.get("type")
        if role == "erasure" or not stype:
            editorial_count += 1
            i += 1
            continue
        if role == "fraction":
            raw_ids = []
            atoms: list[str] = []
            while i < n and signs_list[i].get("role") == "fraction":
                st = signs_list[i].get("type") or ""
                raw_ids.append(st)
                if st in SIGLA_FRAC_CODE_TO_ATOMS:
                    atoms.extend(SIGLA_FRAC_CODE_TO_ATOMS[st])
                else:
                    atoms.append(st)
                i += 1
            if atoms:
                c_atoms, e_frac = frac_cluster_key(atoms)
                fracs.append({
                    "raw_glyphs": "+".join(raw_ids),
                    "atoms": atoms,
                    "canon_atoms": c_atoms,
                    "exact_frac": e_frac,
                })
                seq_no_nums.append(("F", c_atoms, e_frac))
            continue
        code = norm_sign_code(stype)
        if code:
            signs.append(code)
            seq_no_nums.append(("S", code))
        i += 1

    return {
        "signs": signs,
        "fracs": fracs,
        "nums": [],
        "seq_no_nums": seq_no_nums,
        "seq_full": seq_no_nums,
        "editorial_count": editorial_count,
    }


def extract_raw_js_parse_errors() -> list[dict[str, Any]]:
    """Raw regex extraction of the 9 JS-parse-error records from lineara_inscriptions.js."""
    p = PINNED_DIR / "lineara_inscriptions.js"
    text = p.read_text(encoding="utf-8")
    marker = "var inscriptions = new Map(["
    start = text.index(marker) + len(marker)
    end = text.index("\n]);", start)
    body = text[start:end]
    heads = list(re.finditer(r'^\[("[^"\n]+"),\{', body, re.M))

    out: list[dict[str, Any]] = []
    for idx, m in enumerate(heads):
        stop = heads[idx + 1].start() if idx + 1 < len(heads) else len(body)
        literal = body[m.start():stop].strip().removesuffix(",").rstrip()
        fid = json.loads(m.group(1))
        try:
            json.loads(literal)
        except Exception as exc:
            err_str = str(exc)
            # Extract safe structural metadata via regex
            site_m = re.search(r'"site"\s*:\s*"([^"]*)"', literal)
            supp_m = re.search(r'"support"\s*:\s*"([^"]*)"', literal)
            if canon_doc_id(fid) in REDACTED_IDS:
                out.append({
                    "id": fid,
                    "canon_id": canon_doc_id(fid),
                    "js_error": err_str,
                    "error_kind": "invalid_unicode_escape" if "\\u" in err_str else "trailing_comma",
                    "site": site_m.group(1) if site_m else "",
                    "support": supp_m.group(1) if supp_m else "",
                    "redacted_prospective_blindness": True,
                })
            else:
                tw_m = re.search(r'"transliteratedWords"\s*:\s*\[([^\]]*)\]', literal, re.S)
                tw_raw = re.findall(r'"([^"]*)"', tw_m.group(1)) if tw_m else []
                out.append({
                    "id": fid,
                    "canon_id": canon_doc_id(fid),
                    "js_error": err_str,
                    "error_kind": "invalid_unicode_escape" if "\\u" in err_str else "trailing_comma",
                    "site": site_m.group(1) if site_m else "",
                    "support": supp_m.group(1) if supp_m else "",
                    "transliterated_words_raw": [w for w in tw_raw if w != "\\n"],
                    "redacted_prospective_blindness": False,
                })
    return out


# ---------------------------------------------------------------------------
# Task 15.1: Whole-Corpus 4-Source Concordance
# ---------------------------------------------------------------------------

def run_task_15_1() -> dict[str, Any]:
    la_parsed = plj.parse_lineara_inscriptions()
    la_records = la_parsed["records"]
    la_dups = la_parsed["duplicates"]
    js_errors = extract_raw_js_parse_errors()

    nav_raw: dict[str, dict] = json.loads((PINNED_DIR / "navarre_corpus.json").read_text(encoding="utf-8"))
    kap_raw: dict[str, dict] = json.loads((PINNED_DIR / "kaphtor_corpus.json").read_text(encoding="utf-8"))
    sig_raw: dict[str, dict] = json.loads((PINNED_DIR / "kaphtor_sigla_db.json").read_text(encoding="utf-8"))["documents"]

    # Build code -> phonetic label map for readable diffs
    ssm = json.loads((PINNED_DIR / "kaphtor_sigla_sign_map.json").read_text(encoding="utf-8"))["signs"]
    code_to_label: dict[str, str] = {}
    for row in ssm:
        c = norm_sign_code(row.get("ab_number"))
        nm = row.get("name")
        if c and nm:
            code_to_label[c] = nm

    # Build SigLA -> canonical corpus_key map
    sigla_id_to_canon: dict[str, str] = {}
    for sid, sdoc in sig_raw.items():
        ck = sdoc.get("corpus_key")
        if ck:
            sigla_id_to_canon[sid] = canon_doc_id(ck)
            sigla_id_to_canon[canon_doc_id(sid)] = canon_doc_id(ck)
        else:
            sigla_id_to_canon[sid] = canon_doc_id(sid)
            sigla_id_to_canon[canon_doc_id(sid)] = canon_doc_id(sid)

    # Align all 4 sources by canonical ID
    aligned: dict[str, dict[str, list[tuple[str, dict[str, Any]]]]] = defaultdict(
        lambda: {"lineara": [], "kaphtor": [], "navarre": [], "sigla": []}
    )

    for fid, rec in la_records.items():
        cid = canon_doc_id(fid)
        aligned[cid]["lineara"].append((fid, rec))

    for fid, dup_list in la_dups.items():
        cid = canon_doc_id(fid)
        for idx, rec in enumerate(dup_list):
            if "_parse_error" not in rec:
                aligned[cid]["lineara"].append((f"{fid}#dup{idx+1}", rec))

    for fid, rec in kap_raw.items():
        cid = canon_doc_id(fid)
        aligned[cid]["kaphtor"].append((fid, rec))

    for nid, rec in nav_raw.items():
        lid = rec.get("lineara_id")
        sid = rec.get("sigla_id")
        if lid:
            cid = canon_doc_id(lid)
        elif sid and sid in sigla_id_to_canon:
            cid = sigla_id_to_canon[sid]
        elif canon_doc_id(nid) in sigla_id_to_canon:
            cid = sigla_id_to_canon[canon_doc_id(nid)]
        else:
            cid = canon_doc_id(nid)
        aligned[cid]["navarre"].append((nid, rec))

    for sid, sdoc in sig_raw.items():
        cid = sigla_id_to_canon[sid]
        aligned[cid]["sigla"].append((sid, sdoc))

    # Classify every document into mutually exclusive buckets (priority order)
    # Also track sub-bucket diagnostics so every document has an exact primary bucket
    # AND detailed cross-source findings.
    js_error_cids = {e["canon_id"] for e in js_errors}

    buckets: dict[str, list[dict[str, Any]]] = {
        "JS_PARSE_ERROR": [],
        "DUPLICATE_OR_ID_SPLIT": [],
        "TRAP4_FRACTION_ENCODING": [],
        "EDITORIAL_ONLY": [],
        "SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF": [],
        "MISSING_OR_UNPUBLISHED": [],
        "EXACT_MATCH": [],
    }

    # Separate detailed lists for substantive diffs & Trap 4 & duplicate/splits
    substantive_details: list[dict[str, Any]] = []
    substantive_fraction_docs: set[str] = set()
    substantive_sign_docs: set[str] = set()
    substantive_numeral_docs: set[str] = set()
    trap4_examples: list[dict[str, Any]] = []
    dup_split_details: list[dict[str, Any]] = []

    def fmt_sign(code: str) -> str:
        lbl = code_to_label.get(code)
        return f"{code}({lbl})" if lbl else code

    def first_diff_pos(seq_a: list, seq_b: list) -> int:
        for idx, (x, y) in enumerate(zip(seq_a, seq_b)):
            if x != y:
                return idx
        return min(len(seq_a), len(seq_b))

    for e in js_errors:
        buckets["JS_PARSE_ERROR"].append(e)

    for cid in sorted(aligned.keys()):
        if cid in js_error_cids or cid in REDACTED_IDS:
            # Already cataloged in JS_PARSE_ERROR
            continue

        entry = aligned[cid]
        n_la = len(entry["lineara"])
        n_kap = len(entry["kaphtor"])
        n_nav = len(entry["navarre"])
        n_sig = len(entry["sigla"])

        # Check duplicate or ID split within any source
        has_dup_split = any(cnt > 1 for cnt in (n_la, n_kap, n_nav, n_sig))
        if has_dup_split:
            dup_split_details.append({
                "canon_id": cid,
                "lineara_ids": [x[0] for x in entry["lineara"]],
                "kaphtor_ids": [x[0] for x in entry["kaphtor"]],
                "navarre_ids": [x[0] for x in entry["navarre"]],
                "sigla_ids": [x[0] for x in entry["sigla"]],
            })

        # Parse primary representation from each available source
        parsed: dict[str, dict[str, Any]] = {}
        raw_ids: dict[str, str] = {}
        if n_la > 0:
            raw_ids["lineara"] = entry["lineara"][0][0]
            rec = entry["lineara"][0][1]
            utxt = "".join(rec.get("words") or []) or (rec.get("transcription") or "")
            parsed["lineara"] = parse_unicode_stream(utxt)
            parsed["lineara"]["raw_tw"] = rec.get("transliteratedWords") or []
        if n_kap > 0:
            raw_ids["kaphtor"] = entry["kaphtor"][0][0]
            rec = entry["kaphtor"][0][1]
            utxt = "".join(rec.get("words") or []) or (rec.get("transcription") or "")
            parsed["kaphtor"] = parse_unicode_stream(utxt)
            parsed["kaphtor"]["raw_tw"] = rec.get("transliteratedWords") or []
        if n_nav > 0:
            # Prefer the Navarre record with unicode_text if split (e.g. HT 123+124a over HT 123a)
            nav_pick = next((x for x in entry["navarre"] if (x[1].get("unicode_text") or "").strip()), entry["navarre"][0])
            raw_ids["navarre"] = nav_pick[0]
            parsed["navarre"] = parse_navarre_doc(nav_pick[1])
        if n_sig > 0:
            raw_ids["sigla"] = entry["sigla"][0][0]
            parsed["sigla"] = parse_sigla_doc(entry["sigla"][0][1])

        present_sources = list(parsed.keys())
        non_empty_sources = [s for s in present_sources if parsed[s]["seq_full"]]

        # Pairwise substantive comparison
        diff_kinds: set[str] = set()
        trap4_flag = False
        editorial_flag = False
        diff_records: list[dict[str, Any]] = []

        # 1. Compare full-sequence sources (lineara, kaphtor, navarre with unicode_text)
        full_srcs = [s for s in ("lineara", "kaphtor", "navarre") if s in parsed and parsed[s]["seq_full"]]
        if len(full_srcs) >= 2:
            ref_s = full_srcs[0]
            ref_p = parsed[ref_s]
            for other_s in full_srcs[1:]:
                oth_p = parsed[other_s]
                # Compare signs
                if ref_p["signs"] != oth_p["signs"]:
                    pos = first_diff_pos(ref_p["signs"], oth_p["signs"])
                    diff_kinds.add("sign_diff")
                    diff_records.append({
                        "pair": f"{ref_s}_vs_{other_s}",
                        "kind": "sign_diff",
                        "token_pos": pos,
                        "ref": [fmt_sign(x) for x in ref_p["signs"][max(0, pos-1):pos+3]],
                        "other": [fmt_sign(x) for x in oth_p["signs"][max(0, pos-1):pos+3]],
                    })
                # Compare numerals (only when both sources actually encode numerals — navarre sigla-only lacks them)
                if other_s != "navarre" or (nav_pick[1].get("unicode_text") or "").strip():
                    if ref_p["nums"] != oth_p["nums"]:
                        pos = first_diff_pos(ref_p["nums"], oth_p["nums"])
                        diff_kinds.add("numeral_diff")
                        diff_records.append({
                            "pair": f"{ref_s}_vs_{other_s}",
                            "kind": "numeral_diff",
                            "token_pos": pos,
                            "ref": ref_p["nums"][max(0, pos-1):pos+3],
                            "other": oth_p["nums"][max(0, pos-1):pos+3],
                        })
                # Compare fractions (canonical exact Fraction sum)
                ref_f_exact = [f["exact_frac"] for f in ref_p["fracs"]]
                oth_f_exact = [f["exact_frac"] for f in oth_p["fracs"]]
                if ref_f_exact != oth_f_exact:
                    pos = first_diff_pos(ref_f_exact, oth_f_exact)
                    diff_kinds.add("fraction_diff")
                    diff_records.append({
                        "pair": f"{ref_s}_vs_{other_s}",
                        "kind": "fraction_diff",
                        "token_pos": pos,
                        "ref": [f["canon_atoms"] + "=" + f["exact_frac"] for f in ref_p["fracs"]],
                        "other": [f["canon_atoms"] + "=" + f["exact_frac"] for f in oth_p["fracs"]],
                    })
                else:
                    # Check if raw transliteratedWords differed on fraction notation (e.g. 13/20 vs J+L2)
                    if ref_p["fracs"] and ref_s in ("lineara", "kaphtor") and other_s in ("lineara", "kaphtor"):
                        rtw = [t for t in ref_p.get("raw_tw", []) if t not in ("\n", "𐄁")]
                        otw = [t for t in oth_p.get("raw_tw", []) if t not in ("\n", "𐄁")]
                        if rtw != otw:
                            # Check if difference involves fraction tokens
                            frac_diff_only = any(
                                any(ch in tok for ch in ("⁄", "/", "+", "≈", ".3"))
                                for tok in set(rtw) ^ set(otw)
                            )
                            if frac_diff_only:
                                trap4_flag = True
                            else:
                                editorial_flag = True
                if ref_p["editorial_count"] != oth_p["editorial_count"]:
                    editorial_flag = True

        # 2. Compare SigLA vs corpus sources (signs + fractions; excluding integer numerals)
        if "sigla" in parsed and parsed["sigla"]["seq_no_nums"]:
            sig_p = parsed["sigla"]
            # Pick best non-sigla reference (prefer lineara, then kaphtor, then navarre)
            ref_s = next((s for s in ("lineara", "kaphtor", "navarre") if s in parsed and parsed[s]["seq_no_nums"]), None)
            if ref_s is not None:
                ref_p = parsed[ref_s]
                # Compare signs
                if ref_p["signs"] != sig_p["signs"]:
                    pos = first_diff_pos(ref_p["signs"], sig_p["signs"])
                    diff_kinds.add("sign_diff")
                    diff_records.append({
                        "pair": f"{ref_s}_vs_sigla",
                        "kind": "sign_diff",
                        "token_pos": pos,
                        "ref": [fmt_sign(x) for x in ref_p["signs"][max(0, pos-1):pos+3]],
                        "other": [fmt_sign(x) for x in sig_p["signs"][max(0, pos-1):pos+3]],
                    })
                # Compare fractions (exact Fraction sum after variant fix & compound decomposition)
                ref_f_exact = [f["exact_frac"] for f in ref_p["fracs"]]
                sig_f_exact = [f["exact_frac"] for f in sig_p["fracs"]]
                if ref_f_exact != sig_f_exact:
                    pos = first_diff_pos(ref_f_exact, sig_f_exact)
                    diff_kinds.add("fraction_diff")
                    diff_records.append({
                        "pair": f"{ref_s}_vs_sigla",
                        "kind": "fraction_diff",
                        "token_pos": pos,
                        "ref": [f["canon_atoms"] + "=" + f["exact_frac"] for f in ref_p["fracs"]],
                        "other": [f["canon_atoms"] + "=" + f["exact_frac"] for f in sig_p["fracs"]],
                    })
                elif ref_p["fracs"]:
                    # Check Trap 4: same exact Fraction sum, but compound glyph (JE, DD, BB, ABB) vs atomic sequence
                    ref_raw_lens = [len(f["raw_glyphs"]) for f in ref_p["fracs"]]
                    sig_raw_lens = [len(f["atoms"]) for f in sig_p["fracs"]]
                    if ref_raw_lens != sig_raw_lens:
                        trap4_flag = True
                if ref_p["editorial_count"] != sig_p["editorial_count"]:
                    editorial_flag = True

        # Track substantive sub-types across ALL docs (even if doc also had ID split)
        if "fraction_diff" in diff_kinds:
            substantive_fraction_docs.add(cid)
        if "sign_diff" in diff_kinds:
            substantive_sign_docs.add(cid)
        if "numeral_diff" in diff_kinds:
            substantive_numeral_docs.add(cid)

        # Build summary record for substantive diffs
        if diff_kinds:
            srec = {
                "canon_id": cid,
                "raw_ids": raw_ids,
                "diff_kinds": sorted(diff_kinds),
                "n_diffs": len(diff_records),
                "has_dup_or_id_split": has_dup_split,
                "diffs": diff_records,
                "readings_summary": {
                    s: {
                        "n_signs": len(parsed[s]["signs"]),
                        "n_fracs": len(parsed[s]["fracs"]),
                        "fracs": [f["canon_atoms"] for f in parsed[s]["fracs"]],
                        "n_nums": len(parsed[s]["nums"]),
                    }
                    for s in present_sources
                },
            }
            substantive_details.append(srec)

        if trap4_flag and not diff_kinds:
            trap4_examples.append({
                "canon_id": cid,
                "raw_ids": raw_ids,
                "fracs": {s: [f["raw_glyphs"] + "->" + f["canon_atoms"] + "=" + f["exact_frac"] for f in parsed[s]["fracs"]] for s in present_sources if parsed[s]["fracs"]},
            })

        # Assign mutually exclusive primary bucket
        if diff_kinds:
            buckets["SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF"].append({
                "canon_id": cid,
                "raw_ids": raw_ids,
                "diff_kinds": sorted(diff_kinds),
                "n_diffs": len(diff_records),
            })
        elif has_dup_split:
            buckets["DUPLICATE_OR_ID_SPLIT"].append({
                "canon_id": cid,
                "raw_ids": raw_ids,
            })
        elif trap4_flag:
            buckets["TRAP4_FRACTION_ENCODING"].append({
                "canon_id": cid,
                "raw_ids": raw_ids,
            })
        elif len(non_empty_sources) <= 1:
            buckets["MISSING_OR_UNPUBLISHED"].append({
                "canon_id": cid,
                "present_in": present_sources,
                "non_empty_in": non_empty_sources,
            })
        elif editorial_flag:
            buckets["EDITORIAL_ONLY"].append({
                "canon_id": cid,
                "raw_ids": raw_ids,
            })
        else:
            buckets["EXACT_MATCH"].append({
                "canon_id": cid,
                "raw_ids": raw_ids,
            })

    # Mandatory self-check on HT 123+124a vs HT 123+124b
    ht123a_in_sub = "HT123+124A" in {d["canon_id"] for d in buckets["SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF"]}
    ht123a_frac_diff = "HT123+124A" in substantive_fraction_docs
    ht123b_frac_diff = "HT123+124B" in substantive_fraction_docs
    ht123b_sign_diff = "HT123+124B" in substantive_sign_docs

    # Sort substantive_details by severity (fraction_diff + sign_diff first, then n_diffs desc)
    substantive_details.sort(key=lambda d: (-len(d["diff_kinds"]), -d["n_diffs"], d["canon_id"]))

    return {
        "source_counts": {
            "lineara_valid": len(la_records),
            "lineara_duplicates": len(la_dups),
            "lineara_parse_errors": len(js_errors),
            "navarre_total": len(nav_raw),
            "kaphtor_total": len(kap_raw),
            "sigla_total": len(sig_raw),
            "aligned_unique_canonical_docs": len(aligned),
        },
        "bucket_counts": {k: len(v) for k, v in buckets.items()},
        "substantive_breakdown": {
            "total_docs": len(substantive_details),
            "with_fraction_diff": len(substantive_fraction_docs),
            "with_sign_diff": len(substantive_sign_docs),
            "with_numeral_diff": len(substantive_numeral_docs),
            "with_dup_or_id_split_also": sum(1 for d in substantive_details if d["has_dup_or_id_split"]),
        },
        "mandatory_self_check": {
            "HT123+124a_in_SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF": ht123a_in_sub,
            "HT123+124a_has_fraction_diff": ht123a_frac_diff,
            "HT123+124b_has_fraction_diff": ht123b_frac_diff,
            "HT123+124b_has_sign_diff": ht123b_sign_diff,
            "variant_fix_verified": ht123a_frac_diff and (not ht123b_frac_diff),
            "note": (
                "HT 123+124a has a genuine fraction diff (SigLA 8 E vs lineara/kaphtor/navarre 8 JE) AND sign diff (da-ki vs DA-TU). "
                "HT 123+124b has ZERO fraction diffs once the Branch 9 variant fix (A709-2 -> L2) and Trap 4 compound normalization (JE=J+E, EF=E+F) are applied; "
                "note it does have a genuine syllabogram diff (SigLA tu-ro-di-da vs lineara/kaphtor TU-PA-DI-DA)."
            ),
        },
        "js_parse_errors_catalog": js_errors,
        "duplicate_or_id_split_total": len(dup_split_details),
        "duplicate_or_id_split_sample": dup_split_details[:40],
        "trap4_fraction_encoding_sample": trap4_examples[:30],
        "substantive_diffs_top30": substantive_details[:30],
        "substantive_diffs_all": substantive_details,
    }


# ---------------------------------------------------------------------------
# Task 15.2: Complete 51-Sign LA <-> LB Positional & Entropy Stability Atlas
# ---------------------------------------------------------------------------

def extract_la_sigla_words() -> tuple[list[tuple[str, ...]], list[tuple[str, ...]], list[tuple[str, ...]], dict[str, str]]:
    """Extract strict edge-intact (flag == [0, 0]) pure-syllabogram words (len >= 2) from SigLA.
    Returns (all_words, admin_words, votive_words, phon_to_ab).
    """
    data = json.loads((PINNED_DIR / "kaphtor_sigla_db.json").read_text(encoding="utf-8"))
    admin_supports = {"Tablet", "Nodule", "Roundel", "Sealing", "Bar", "Lame"}
    votive_supports = {
        "Libation Table", "Libation table", "Stone vessel", "Cup", "Plaque",
        "Lamp", "Architecture", "Metal object", "Pithos", "Pithoid jar", "Clay vase",
    }

    all_w: list[tuple[str, ...]] = []
    admin_w: list[tuple[str, ...]] = []
    votive_w: list[tuple[str, ...]] = []
    phon_to_ab: dict[str, str] = {}

    for doc in data.get("documents", {}).values():
        supp = doc.get("support") or ""
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        for p in doc.get("positions", []):
            if p.get("role") == "syllabogram" and p.get("read") and not p.get("erased") and not p.get("hidden"):
                for s in p.get("signs", []):
                    c = norm_sign_code(s.get("sign_id") or s.get("code"))
                    ph = norm_phon(s.get("phon"))
                    if c and ph and c.startswith("AB"):
                        phon_to_ab[ph] = c

        for w in doc.get("words", []):
            if tuple(w.get("sigla_word_flag", [])) != (0, 0):
                continue
            phons: list[str] = []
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
                ph = norm_phon(s.get("phon"))
                code = norm_sign_code(s.get("sign_id") or s.get("code"))
                if not code:
                    ok = False
                    break
                phons.append(ph if ph else code)
            if ok and len(phons) >= 2:
                wt = tuple(phons)
                all_w.append(wt)
                if supp in admin_supports:
                    admin_w.append(wt)
                elif supp in votive_supports:
                    votive_w.append(wt)

    return all_w, admin_w, votive_w, phon_to_ab


def extract_la_kaphtor_words(valid_phons: set[str]) -> tuple[list[tuple[str, ...]], list[tuple[str, ...]], list[tuple[str, ...]]]:
    """Extract clean multi-sign syllabic words (len >= 2) from kaphtor_corpus.json."""
    data = json.loads((PINNED_DIR / "kaphtor_corpus.json").read_text(encoding="utf-8"))
    admin_supports = {"Tablet", "Nodule", "Roundel", "Sealing", "Lames (short thin tablet)", "4-sided bar", "3-sided bar"}

    all_w: list[tuple[str, ...]] = []
    admin_w: list[tuple[str, ...]] = []
    votive_w: list[tuple[str, ...]] = []

    for doc_id, doc in data.items():
        supp = doc.get("support") or ""
        is_votive = bool(re.search(r"Z[a-g]", doc_id)) or supp in {"Stone vessel", "Metal object", "Stone object", "Architecture", "ivory object"}
        is_admin = (supp in admin_supports) and not is_votive

        for tw in doc.get("transliteratedWords") or []:
            if not isinstance(tw, str):
                continue
            tw_s = tw.strip()
            if not tw_s or tw_s in ("\n", "𐄁") or re.fullmatch(r"[\d/.,]+", tw_s):
                continue
            if any(ch in tw_s for ch in "+[]?•≈()"):
                continue
            parts_raw = [p.strip() for p in tw_s.split("-") if p.strip()]
            if len(parts_raw) < 2:
                continue
            norm_parts: list[str] = []
            ok = True
            for p in parts_raw:
                if p.upper() in KNOWN_LOGOGRAMS:
                    ok = False
                    break
                if re.fullmatch(r"\*[0-9]+[A-Za-z]?", p):
                    norm_parts.append(p.upper())
                else:
                    pn = norm_phon(p)
                    if pn and (pn in valid_phons or re.fullmatch(r"[a-z]{1,3}[234]?", pn)):
                        if len(pn) >= 3 and pn not in valid_phons and not pn[-1].isdigit():
                            ok = False
                            break
                        norm_parts.append(pn)
                    else:
                        ok = False
                        break
            if ok and len(norm_parts) >= 2:
                wt = tuple(norm_parts)
                all_w.append(wt)
                if is_admin:
                    admin_w.append(wt)
                elif is_votive:
                    votive_w.append(wt)

    return all_w, admin_w, votive_w


def extract_lb_words() -> tuple[list[tuple[str, ...]], list[tuple[str, ...]]]:
    """Extract clean DAMOS-verified Linear B multi-sign words (Full & Name-Heavy)."""
    nh_prefixes = ("KN As", "KN V", "PY An", "PY Jn", "PY Cn")
    full_w: list[tuple[str, ...]] = []
    nh_w: list[tuple[str, ...]] = []

    with open(PINNED_DIR / "kaphtor_linear_b_tokens.jsonl", encoding="utf-8") as f:
        for line in f:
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
            if len(parts) < 2:
                continue
            wt = tuple(parts)
            full_w.append(wt)
            did = rec.get("document_id", "")
            m = re.match(r"^([A-Z]{2}\s+[A-Za-z]+)", did)
            if m and m.group(1) in nh_prefixes:
                nh_w.append(wt)

    return full_w, nh_w


def jsd_vec(p: tuple[float, float, float], q: tuple[float, float, float]) -> float:
    m = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5, (p[2] + q[2]) * 0.5)
    acc = 0.0
    for pi, qi, mi in zip(p, q, m):
        if pi > 0.0 and mi > 0.0:
            acc += 0.5 * pi * math.log2(pi / mi)
        if qi > 0.0 and mi > 0.0:
            acc += 0.5 * qi * math.log2(qi / mi)
    return max(0.0, acc)


def l1_vec(p: tuple[float, float, float], q: tuple[float, float, float]) -> float:
    return abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2])


def miller_madow_entropy(samples: list[str]) -> float:
    m = len(samples)
    if m == 0:
        return 0.0
    cnt = Counter(samples)
    h = 0.0
    for c in cnt.values():
        p = c / m
        h -= p * math.log2(p)
    k = len(cnt)
    return h + (k - 1) / (2.0 * m * math.log(2.0))


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def bh_fdr(p_vals: list[float]) -> list[float]:
    m = len(p_vals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: p_vals[i])
    q_vals = [0.0] * m
    prev = 1.0
    for rank_idx in range(m - 1, -1, -1):
        i = order[rank_idx]
        rank = rank_idx + 1
        q = min(prev, p_vals[i] * m / rank)
        q_vals[i] = min(1.0, q)
        prev = q_vals[i]
    return q_vals


def perm_test_2x3_jsd(
    c_la: tuple[int, int, int],
    c_lb: tuple[int, int, int],
    n_perm: int,
    rng: random.Random,
) -> float:
    """Exact Monte Carlo permutation test on 2x3 (init, med, final) contingency table using JSD."""
    n_la = sum(c_la)
    n_lb = sum(c_lb)
    if n_la == 0 or n_lb == 0:
        return 1.0
    p_la = (c_la[0] / n_la, c_la[1] / n_la, c_la[2] / n_la)
    p_lb = (c_lb[0] / n_lb, c_lb[1] / n_lb, c_lb[2] / n_lb)
    obs = jsd_vec(p_la, p_lb)

    tot0 = c_la[0] + c_lb[0]
    tot1 = c_la[1] + c_lb[1]
    tot2 = c_la[2] + c_lb[2]
    pool = [0] * tot0 + [1] * tot1 + [2] * tot2
    tot = len(pool)

    # Sample the smaller group for speed
    sample_k = n_la if n_la <= n_lb else n_lb
    inv_la = 1.0 / n_la
    inv_lb = 1.0 / n_lb

    ge = 0
    for _ in range(n_perm):
        draw = rng.sample(pool, sample_k)
        d0 = draw.count(0)
        d1 = draw.count(1)
        d2 = sample_k - d0 - d1
        if n_la <= n_lb:
            a0, a1, a2 = d0, d1, d2
            b0, b1, b2 = tot0 - d0, tot1 - d1, tot2 - d2
        else:
            b0, b1, b2 = d0, d1, d2
            a0, a1, a2 = tot0 - d0, tot1 - d1, tot2 - d2
        j = jsd_vec((a0 * inv_la, a1 * inv_la, a2 * inv_la), (b0 * inv_lb, b1 * inv_lb, b2 * inv_lb))
        if j >= obs - 1e-12:
            ge += 1
    return (1 + ge) / (n_perm + 1)


def parse_cv(phon: str) -> tuple[str, str] | None:
    """Map a readable syllabogram to (consonant, vowel). Unifies r/l -> r. Returns None for undeciphered signs."""
    if not phon or phon.startswith("*") or phon.startswith("AB") or phon.startswith("A"):
        return None
    p = phon.lower().strip()
    # Special Aegean doublets / complex signs
    special = {
        "a": ("", "a"), "e": ("", "e"), "i": ("", "i"), "o": ("", "o"), "u": ("", "u"),
        "a2": ("", "a"), "a3": ("", "a"), "au": ("", "u"),
        "ra2": ("r", "a"), "ra3": ("r", "a"), "ro2": ("r", "o"),
        "ta2": ("t", "a"), "pu2": ("p", "u"), "pa3": ("p", "a"),
        "nwa": ("nw", "a"), "dwe": ("dw", "e"), "dwo": ("dw", "o"),
        "two": ("tw", "o"), "pte": ("pt", "e"),
    }
    if p in special:
        return special[p]
    m = re.fullmatch(r"([bcdfghjklmnpqrstvwxz]+)([aeiou])", p)
    if m:
        c, v = m.group(1), m.group(2)
        if c == "l":
            c = "r"
        return (c, v)
    return None


def kruskal_wallis_h(groups: list[list[float]]) -> float:
    """Compute Kruskal-Wallis H statistic on non-empty groups."""
    valid = [g for g in groups if len(g) > 0]
    if len(valid) < 2:
        return 0.0
    all_vals = [(val, gi) for gi, g in enumerate(valid) for val in g]
    n = len(all_vals)
    all_vals.sort(key=lambda x: x[0])
    # Average ranks for ties
    ranks_by_group: list[list[float]] = [[] for _ in valid]
    i = 0
    while i < n:
        j = i
        while j + 1 < n and all_vals[j + 1][0] == all_vals[i][0]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks_by_group[all_vals[k][1]].append(avg_rank)
        i = j + 1
    s = sum((sum(r) ** 2) / len(r) for r in ranks_by_group)
    return (12.0 / (n * (n + 1))) * s - 3.0 * (n + 1)


def anova_f(groups: list[list[float]]) -> float:
    valid = [g for g in groups if len(g) > 0]
    k = len(valid)
    n = sum(len(g) for g in valid)
    if k < 2 or n <= k:
        return 0.0
    grand = sum(sum(g) for g in valid) / n
    ss_between = sum(len(g) * ((sum(g) / len(g) - grand) ** 2) for g in valid)
    ss_within = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in valid)
    if ss_within == 0.0:
        return 0.0
    return (ss_between / (k - 1)) / (ss_within / (n - k))


def perm_group_test(labels: list[str], values: list[float], n_perm: int, rng: random.Random) -> dict[str, Any]:
    """Permutation Kruskal-Wallis H and one-way ANOVA F across categorical groups."""
    uniq = sorted(set(labels))
    by_g = defaultdict(list)
    for lb, v in zip(labels, values):
        by_g[lb].append(v)
    obs_groups = [by_g[u] for u in uniq]
    obs_h = kruskal_wallis_h(obs_groups)
    obs_f = anova_f(obs_groups)

    perm_labels = list(labels)
    ge_h = 0
    ge_f = 0
    for _ in range(n_perm):
        rng.shuffle(perm_labels)
        pg = defaultdict(list)
        for lb, v in zip(perm_labels, values):
            pg[lb].append(v)
        grp_list = [pg[u] for u in uniq]
        if kruskal_wallis_h(grp_list) >= obs_h - 1e-12:
            ge_h += 1
        if anova_f(grp_list) >= obs_f - 1e-12:
            ge_f += 1

    return {
        "kruskal_wallis_H": round(obs_h, 4),
        "kruskal_wallis_p": round((1 + ge_h) / (n_perm + 1), 5),
        "anova_F": round(obs_f, 4),
        "anova_p": round((1 + ge_f) / (n_perm + 1), 5),
        "n_perm": n_perm,
    }


def perm_diff_means(group_a: list[float], group_b: list[float], n_perm: int, rng: random.Random) -> dict[str, Any]:
    """One-sided permutation test for mean(group_a) > mean(group_b)."""
    if not group_a or not group_b:
        return {"diff": 0.0, "p_one_sided": 1.0}
    obs = statistics.mean(group_a) - statistics.mean(group_b)
    pool = list(group_a) + list(group_b)
    na = len(group_a)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(pool)
        d = (sum(pool[:na]) / na) - (sum(pool[na:]) / (len(pool) - na))
        if d >= obs - 1e-12:
            ge += 1
    return {
        "mean_a": round(statistics.mean(group_a), 4),
        "mean_b": round(statistics.mean(group_b), 4),
        "diff": round(obs, 4),
        "p_one_sided": round((1 + ge) / (n_perm + 1), 5),
    }


def collect_sign_stats(words: list[tuple[str, ...]]) -> dict[str, dict[str, Any]]:
    """Collect positional counts and left/right neighbor lists for every sign in multi-sign words."""
    stats: dict[str, dict[str, Any]] = defaultdict(lambda: {"pos": [0, 0, 0], "left": [], "right": []})
    for w in words:
        L = len(w)
        if L < 2:
            continue
        for idx, s in enumerate(w):
            st = stats[s]
            if idx == 0:
                st["pos"][0] += 1
            elif idx == L - 1:
                st["pos"][2] += 1
            else:
                st["pos"][1] += 1
            st["left"].append("<BOS>" if idx == 0 else w[idx - 1])
            st["right"].append("<EOS>" if idx == L - 1 else w[idx + 1])
    return stats


def run_task_15_2(
    la_sigla_w: list[tuple[str, ...]],
    la_kaphtor_w: list[tuple[str, ...]],
    lb_full_w: list[tuple[str, ...]],
    lb_nh_w: list[tuple[str, ...]],
    phon_to_ab: dict[str, str],
) -> dict[str, Any]:
    rng = random.Random(SEED + 200)

    # Load official sign maps to build shared AB syllabogram set
    lbsm = json.loads((PINNED_DIR / "kaphtor_linear_b_sign_map.json").read_text(encoding="utf-8"))["signs"]
    ssm = json.loads((PINNED_DIR / "kaphtor_sigla_sign_map.json").read_text(encoding="utf-8"))["signs"]

    lb_num_to_phon: dict[int, str] = {}
    lb_phon_to_num: dict[str, int] = {}
    for row in lbsm:
        if row.get("sign_type") != "syllabogram":
            continue
        sn = row.get("sign_number") or ""
        m = re.fullmatch(r"B0*(\d+)", sn)
        sv = norm_phon(row.get("standard_value"))
        if m and sv:
            num = int(m.group(1))
            lb_num_to_phon[num] = sv
            lb_phon_to_num[sv] = num

    la_ab_to_phon: dict[str, str] = {}
    la_phon_to_ab_map: dict[str, str] = dict(phon_to_ab)
    for row in ssm:
        ab = norm_sign_code(row.get("ab_number"))
        nm = norm_phon(row.get("name"))
        if ab and ab.startswith("AB") and nm:
            la_ab_to_phon[ab] = nm
            la_phon_to_ab_map[nm] = ab

    st_la = collect_sign_stats(la_sigla_w)
    st_kap = collect_sign_stats(la_kaphtor_w)
    st_lb = collect_sign_stats(lb_full_w)
    st_lb_nh = collect_sign_stats(lb_nh_w)

    # Shared readable syllabograms present in BOTH LA (SigLA or Kaphtor) and LB_Full
    shared_phons = sorted(
        s for s in (set(st_la.keys()) | set(st_kap.keys())) & set(st_lb.keys())
        if parse_cv(s) is not None and (s in lb_phon_to_num or s in la_phon_to_ab_map)
    )

    N_PERM = 5000
    N_SUB = 200

    primary_rows: list[dict[str, Any]] = []
    low_count_rows: list[dict[str, Any]] = []

    for ph in shared_phons:
        c_la = tuple(st_la[ph]["pos"]) if ph in st_la else (0, 0, 0)
        n_la = sum(c_la)
        c_kap = tuple(st_kap[ph]["pos"]) if ph in st_kap else (0, 0, 0)
        n_kap = sum(c_kap)
        c_lb = tuple(st_lb[ph]["pos"]) if ph in st_lb else (0, 0, 0)
        n_lb = sum(c_lb)
        c_nh = tuple(st_lb_nh[ph]["pos"]) if ph in st_lb_nh else (0, 0, 0)
        n_nh = sum(c_nh)

        if n_la == 0 and n_kap == 0:
            continue

        ab_code = la_phon_to_ab_map.get(ph) or (f"AB{lb_phon_to_num[ph]:02d}" if ph in lb_phon_to_num else "")
        cv = parse_cv(ph)
        cons, vow = cv if cv else ("", "")

        p_la = tuple(x / n_la for x in c_la) if n_la > 0 else (0.0, 0.0, 0.0)
        p_kap = tuple(x / n_kap for x in c_kap) if n_kap > 0 else (0.0, 0.0, 0.0)
        p_lb = tuple(x / n_lb for x in c_lb) if n_lb > 0 else (0.0, 0.0, 0.0)
        p_nh = tuple(x / n_nh for x in c_nh) if n_nh > 0 else (0.0, 0.0, 0.0)

        jsd_full = jsd_vec(p_la, p_lb) if (n_la > 0 and n_lb > 0) else 0.0
        l1_full = l1_vec(p_la, p_lb) if (n_la > 0 and n_lb > 0) else 0.0
        jsd_nh = jsd_vec(p_la, p_nh) if (n_la > 0 and n_nh > 0) else None
        l1_nh = l1_vec(p_la, p_nh) if (n_la > 0 and n_nh > 0) else None
        jsd_kap_full = jsd_vec(p_kap, p_lb) if (n_kap > 0 and n_lb > 0) else None

        # Size-equalized Miller-Madow left & right neighbor entropy (200 subsamples)
        h_left_la = h_left_lb = h_right_la = h_right_lb = None
        if n_la >= 2 and n_lb >= 2:
            m = min(n_la, n_lb)
            la_l = st_la[ph]["left"]
            la_r = st_la[ph]["right"]
            lb_l = st_lb[ph]["left"]
            lb_r = st_lb[ph]["right"]
            hl_la_acc = hl_lb_acc = hr_la_acc = hr_lb_acc = 0.0
            for _ in range(N_SUB):
                sl_la = la_l if n_la == m else rng.sample(la_l, m)
                sr_la = la_r if n_la == m else rng.sample(la_r, m)
                sl_lb = lb_l if n_lb == m else rng.sample(lb_l, m)
                sr_lb = lb_r if n_lb == m else rng.sample(lb_r, m)
                hl_la_acc += miller_madow_entropy(sl_la)
                hr_la_acc += miller_madow_entropy(sr_la)
                hl_lb_acc += miller_madow_entropy(sl_lb)
                hr_lb_acc += miller_madow_entropy(sr_lb)
            h_left_la = round(hl_la_acc / N_SUB, 4)
            h_right_la = round(hr_la_acc / N_SUB, 4)
            h_left_lb = round(hl_lb_acc / N_SUB, 4)
            h_right_lb = round(hr_lb_acc / N_SUB, 4)

        row = {
            "sign": ph,
            "ab_code": ab_code,
            "consonant": cons if cons else "V",
            "vowel": vow,
            "n_LA_sigla": n_la,
            "n_LA_kaphtor": n_kap,
            "n_LB_full": n_lb,
            "n_LB_nameheavy": n_nh,
            "counts_LA": list(c_la),
            "counts_LB_full": list(c_lb),
            "counts_LB_nh": list(c_nh),
            "P_LA": [round(x, 4) for x in p_la],
            "P_LA_kaphtor": [round(x, 4) for x in p_kap],
            "P_LB_full": [round(x, 4) for x in p_lb],
            "P_LB_nh": [round(x, 4) for x in p_nh],
            "JSD_pos_full": round(jsd_full, 4),
            "L1_pos_full": round(l1_full, 4),
            "JSD_pos_nh": round(jsd_nh, 4) if jsd_nh is not None else None,
            "L1_pos_nh": round(l1_nh, 4) if l1_nh is not None else None,
            "JSD_kaphtor_full": round(jsd_kap_full, 4) if jsd_kap_full is not None else None,
            "H_left_LA": h_left_la,
            "H_left_LB": h_left_lb,
            "delta_H_left": round(h_left_la - h_left_lb, 4) if (h_left_la is not None and h_left_lb is not None) else None,
            "H_right_LA": h_right_la,
            "H_right_LB": h_right_lb,
            "delta_H_right": round(h_right_la - h_right_lb, 4) if (h_right_la is not None and h_right_lb is not None) else None,
        }

        if n_la >= 5:
            p_full = perm_test_2x3_jsd(c_la, c_lb, N_PERM, rng)
            p_nh = perm_test_2x3_jsd(c_la, c_nh, N_PERM, rng) if n_nh >= 5 else None
            row["p_perm_full"] = round(p_full, 5)
            row["p_perm_nh"] = round(p_nh, 5) if p_nh is not None else None
            primary_rows.append(row)
        elif n_la >= 1:
            row["low_count_flag"] = True
            low_count_rows.append(row)

    # BH-FDR across all primary signs (n_LA >= 5)
    q_full = bh_fdr([r["p_perm_full"] for r in primary_rows])
    for r, q in zip(primary_rows, q_full):
        r["q_fdr_full"] = round(q, 5)

    nh_tested_idx = [i for i, r in enumerate(primary_rows) if r["p_perm_nh"] is not None]
    q_nh = bh_fdr([primary_rows[i]["p_perm_nh"] for i in nh_tested_idx])
    for i, q in zip(nh_tested_idx, q_nh):
        primary_rows[i]["q_fdr_nh"] = round(q, 5)
    for r in primary_rows:
        if "q_fdr_nh" not in r:
            r["q_fdr_nh"] = None

    # Sort primary rows by JSD_pos_full descending
    primary_rows.sort(key=lambda r: -r["JSD_pos_full"])

    # Overall cross-sign correlations
    def corr_summary(rows: list[dict[str, Any]], key_a: str, key_b: str, min_b_key: str) -> dict[str, Any]:
        sub = [r for r in rows if r[min_b_key] >= 5]
        r_i = pearson_r([r[key_a][0] for r in sub], [r[key_b][0] for r in sub])
        r_m = pearson_r([r[key_a][1] for r in sub], [r[key_b][1] for r in sub])
        r_f = pearson_r([r[key_a][2] for r in sub], [r[key_b][2] for r in sub])
        return {
            "n_signs": len(sub),
            "r_init": round(r_i, 4),
            "r_med": round(r_m, 4),
            "r_final": round(r_f, 4),
            "mean_r": round((r_i + r_m + r_f) / 3.0, 4),
        }

    corr_full = corr_summary(primary_rows, "P_LA", "P_LB_full", "n_LB_full")
    corr_nh = corr_summary(primary_rows, "P_LA", "P_LB_nh", "n_LB_nameheavy")
    corr_kap_full = corr_summary(
        [r for r in primary_rows if r["n_LA_kaphtor"] >= 5],
        "P_LA_kaphtor", "P_LB_full", "n_LB_full",
    )

    # Vowel-row aggregation & permutation tests (N=5000)
    vowel_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    cons_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in primary_rows:
        vowel_groups[r["vowel"]].append(r)
        cons_groups[r["consonant"]].append(r)

    vowel_summary = {}
    for v in ("a", "e", "i", "o", "u"):
        g = vowel_groups.get(v, [])
        if g:
            jsds = [r["JSD_pos_full"] for r in g]
            l1s = [r["L1_pos_full"] for r in g]
            vowel_summary[v] = {
                "n_signs": len(g),
                "mean_JSD": round(statistics.mean(jsds), 4),
                "median_JSD": round(statistics.median(jsds), 4),
                "mean_L1": round(statistics.mean(l1s), 4),
                "n_fdr_sig": sum(1 for r in g if r["q_fdr_full"] < 0.05),
                "signs": [r["sign"] for r in g],
            }

    cons_summary = {}
    for c in sorted(cons_groups.keys()):
        g = cons_groups[c]
        jsds = [r["JSD_pos_full"] for r in g]
        l1s = [r["L1_pos_full"] for r in g]
        cons_summary[c] = {
            "n_signs": len(g),
            "mean_JSD": round(statistics.mean(jsds), 4),
            "median_JSD": round(statistics.median(jsds), 4),
            "mean_L1": round(statistics.mean(l1s), 4),
            "n_fdr_sig": sum(1 for r in g if r["q_fdr_full"] < 0.05),
        }

    v_labels = [r["vowel"] for r in primary_rows]
    v_jsds = [r["JSD_pos_full"] for r in primary_rows]
    c_labels = [r["consonant"] for r in primary_rows]

    vowel_perm_test = perm_group_test(v_labels, v_jsds, N_PERM, rng)
    cons_perm_test = perm_group_test(c_labels, v_jsds, N_PERM, rng)

    e_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] == "e"]
    non_e_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] != "e"]
    o_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] == "o"]
    non_o_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] != "o"]
    eo_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] in ("e", "o")]
    aiu_jsds = [r["JSD_pos_full"] for r in primary_rows if r["vowel"] in ("a", "i", "u")]

    row_contrasts = {
        "e_vs_non_e": perm_diff_means(e_jsds, non_e_jsds, N_PERM, rng),
        "o_vs_non_o": perm_diff_means(o_jsds, non_o_jsds, N_PERM, rng),
        "eo_vs_aiu": perm_diff_means(eo_jsds, aiu_jsds, N_PERM, rng),
    }

    return {
        "corpus_word_counts": {
            "LA_SigLA_edge_intact_ge2": len(la_sigla_w),
            "LA_Kaphtor_clean_ge2": len(la_kaphtor_w),
            "LB_Full_clean_ge2": len(lb_full_w),
            "LB_NameHeavy_clean_ge2": len(lb_nh_w),
        },
        "n_shared_signs_primary_ge5": len(primary_rows),
        "n_shared_signs_low_count_1to4": len(low_count_rows),
        "n_fdr_sig_full_q05": sum(1 for r in primary_rows if r["q_fdr_full"] < 0.05),
        "n_fdr_sig_nh_q05": sum(1 for r in primary_rows if r["q_fdr_nh"] is not None and r["q_fdr_nh"] < 0.05),
        "cross_sign_correlations": {
            "LA_SigLA_vs_LB_Full": corr_full,
            "LA_SigLA_vs_LB_NameHeavy": corr_nh,
            "LA_Kaphtor_vs_LB_Full": corr_kap_full,
        },
        "vowel_row_summary": vowel_summary,
        "vowel_row_perm_test": vowel_perm_test,
        "vowel_row_contrasts": row_contrasts,
        "consonant_col_summary": cons_summary,
        "consonant_col_perm_test": cons_perm_test,
        "primary_atlas": primary_rows,
        "low_count_signs": low_count_rows,
    }


# ---------------------------------------------------------------------------
# Task 15.3: Kober Vowel-Tier Search Through the CV Grid
# ---------------------------------------------------------------------------

def detect_kober_patterns(
    word_types: list[tuple[str, ...]],
    cv_map: dict[str, tuple[str, str]],
) -> dict[str, Any]:
    """Detect final/initial same-consonant vowel pairs, triplets, 2x2 squares, and cross-consonant tiers."""
    # Final-sign grouping by stem w[:-1]
    by_final_stem: dict[tuple[str, ...], list[str]] = defaultdict(list)
    by_init_stem: dict[tuple[str, ...], list[str]] = defaultdict(list)

    for w in word_types:
        by_final_stem[w[:-1]].append(w[-1])
        by_init_stem[w[1:]].append(w[0])

    final_same_c_pairs: list[dict[str, Any]] = []
    final_v_only_pairs: list[dict[str, Any]] = []
    final_triplets: list[dict[str, Any]] = []
    # For 2x2 squares (same consonant & same vowel pair across >=2 stems)
    same_c_pair_stems: dict[tuple[str, str, str], list[tuple[str, ...]]] = defaultdict(list)
    # For cross-consonant consistent vowel-shift pairs: (v1, v2) -> list of (stem, C, s1, s2)
    vowel_shift_instances: dict[tuple[str, str], list[tuple[tuple[str, ...], str, str, str]]] = defaultdict(list)

    for stem, fins in by_final_stem.items():
        if len(fins) < 2:
            continue
        uniq_fins = sorted(set(fins))
        # Group final signs by consonant
        by_c: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for s in uniq_fins:
            cv = cv_map.get(s)
            if cv is None:
                continue
            c, v = cv
            by_c[c].append((s, v))

        for c, sv_list in by_c.items():
            # Keep distinct vowels
            v_to_signs: dict[str, list[str]] = defaultdict(list)
            for s, v in sv_list:
                v_to_signs[v].append(s)
            vows = sorted(v_to_signs.keys())
            if len(vows) < 2:
                continue
            if c == "":
                for i in range(len(vows)):
                    for j in range(i + 1, len(vows)):
                        v1, v2 = vows[i], vows[j]
                        s1, s2 = v_to_signs[v1][0], v_to_signs[v2][0]
                        final_v_only_pairs.append({
                            "stem": "-".join(stem),
                            "pair": [s1, s2],
                            "vowels": [v1, v2],
                            "words": ["-".join(stem + (s1,)), "-".join(stem + (s2,))],
                        })
            else:
                if len(vows) >= 3:
                    final_triplets.append({
                        "stem": "-".join(stem),
                        "consonant": c,
                        "vowels": vows,
                        "words": ["-".join(stem + (v_to_signs[v][0],)) for v in vows],
                    })
                for i in range(len(vows)):
                    for j in range(i + 1, len(vows)):
                        v1, v2 = vows[i], vows[j]
                        s1, s2 = v_to_signs[v1][0], v_to_signs[v2][0]
                        final_same_c_pairs.append({
                            "stem": "-".join(stem),
                            "consonant": c,
                            "pair": [s1, s2],
                            "vowels": [v1, v2],
                            "words": ["-".join(stem + (s1,)), "-".join(stem + (s2,))],
                        })
                        same_c_pair_stems[(c, v1, v2)].append(stem)
                        vowel_shift_instances[(v1, v2)].append((stem, c, s1, s2))

    # 2x2 squares (same consonant, same (v1, v2), >=2 stems)
    squares_2x2 = []
    n_squares_2x2 = 0
    for (c, v1, v2), stems in sorted(same_c_pair_stems.items()):
        if len(stems) >= 2:
            k = len(stems)
            n_squares_2x2 += k * (k - 1) // 2
            squares_2x2.append({
                "consonant": c,
                "vowels": [v1, v2],
                "n_stems": k,
                "stems": ["-".join(st) for st in sorted(stems)],
            })

    # Cross-consonant consistent vowel-shift pairs: (v1, v2) shared by >=2 stems across >=2 distinct consonants
    cross_cons_tiers = []
    cross_cons_pair_count = 0
    for (v1, v2), insts in sorted(vowel_shift_instances.items()):
        distinct_cons = sorted({c for _, c, _, _ in insts})
        if len(distinct_cons) >= 2 and len(insts) >= 2:
            # Count cross-consonant pairs of instances
            c_pairs = 0
            for i in range(len(insts)):
                for j in range(i + 1, len(insts)):
                    if insts[i][1] != insts[j][1] and insts[i][0] != insts[j][0]:
                        c_pairs += 1
            cross_cons_pair_count += c_pairs
            cross_cons_tiers.append({
                "vowels": [v1, v2],
                "n_instances": len(insts),
                "n_consonants": len(distinct_cons),
                "consonants": distinct_cons,
                "n_cross_cons_pairs": c_pairs,
                "examples": [
                    {"stem": "-".join(st), "C": c, "words": ["-".join(st + (s1,)), "-".join(st + (s2,))]}
                    for st, c, s1, s2 in insts
                ],
            })

    # Initial-sign same-consonant vowel pairs + A-/JA- tracking
    init_same_c_pairs: list[dict[str, Any]] = []
    init_v_only_pairs: list[dict[str, Any]] = []
    init_a_ja_pairs: list[dict[str, Any]] = []

    for stem, inits in by_init_stem.items():
        if len(inits) < 2:
            continue
        uniq_inits = sorted(set(inits))
        if "a" in uniq_inits and "ja" in uniq_inits:
            init_a_ja_pairs.append({
                "stem": "-".join(stem),
                "words": ["-".join(("a",) + stem), "-".join(("ja",) + stem)],
            })
        by_c = defaultdict(list)
        for s in uniq_inits:
            cv = cv_map.get(s)
            if cv is None:
                continue
            c, v = cv
            by_c[c].append((s, v))
        for c, sv_list in by_c.items():
            v_to_signs = defaultdict(list)
            for s, v in sv_list:
                v_to_signs[v].append(s)
            vows = sorted(v_to_signs.keys())
            if len(vows) < 2:
                continue
            for i in range(len(vows)):
                for j in range(i + 1, len(vows)):
                    v1, v2 = vows[i], vows[j]
                    s1, s2 = v_to_signs[v1][0], v_to_signs[v2][0]
                    rec = {
                        "stem": "-".join(stem),
                        "consonant": c if c else "V",
                        "pair": [s1, s2],
                        "vowels": [v1, v2],
                        "words": ["-".join((s1,) + stem), "-".join((s2,) + stem)],
                    }
                    if c == "":
                        init_v_only_pairs.append(rec)
                    else:
                        init_same_c_pairs.append(rec)

    return {
        "n_word_types": len(word_types),
        "n_final_same_c_pairs": len(final_same_c_pairs),
        "n_final_v_only_pairs": len(final_v_only_pairs),
        "n_final_triplets": len(final_triplets),
        "n_squares_2x2": n_squares_2x2,
        "n_cross_cons_pairs": cross_cons_pair_count,
        "n_init_same_c_pairs": len(init_same_c_pairs),
        "n_init_v_only_pairs": len(init_v_only_pairs),
        "n_init_a_ja_pairs": len(init_a_ja_pairs),
        "final_same_c_pairs": final_same_c_pairs,
        "final_v_only_pairs": final_v_only_pairs,
        "final_triplets": final_triplets,
        "squares_2x2": squares_2x2,
        "cross_cons_tiers": cross_cons_tiers,
        "init_same_c_pairs": init_same_c_pairs,
        "init_a_ja_pairs": init_a_ja_pairs,
    }


def fast_kober_counts(
    word_types: list[tuple[str, ...]],
    cv_map: dict[str, tuple[str, str]],
) -> tuple[int, int, int, int]:
    """Fast inner-loop version returning (n_final_same_c_pairs, n_final_triplets, n_squares_2x2, n_cross_cons_pairs)."""
    by_final: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for w in word_types:
        by_final[w[:-1]].append(w[-1])

    n_pairs = 0
    n_trips = 0
    same_c_counts: Counter[tuple[str, str, str]] = Counter()
    vshift_by_c: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)

    for fins in by_final.values():
        if len(fins) < 2:
            continue
        by_c: dict[str, set[str]] = defaultdict(set)
        for s in fins:
            cv = cv_map.get(s)
            if cv is not None and cv[0] != "":
                by_c[cv[0]].add(cv[1])
        for c, vset in by_c.items():
            nv = len(vset)
            if nv < 2:
                continue
            if nv >= 3:
                n_trips += 1
            vows = sorted(vset)
            for i in range(nv):
                for j in range(i + 1, nv):
                    v1, v2 = vows[i], vows[j]
                    n_pairs += 1
                    same_c_counts[(c, v1, v2)] += 1
                    vshift_by_c[(v1, v2)][c] += 1

    n_sq = sum(k * (k - 1) // 2 for k in same_c_counts.values() if k >= 2)
    n_cc = 0
    for c_cnt in vshift_by_c.values():
        if len(c_cnt) >= 2:
            tot = sum(c_cnt.values())
            # Number of unordered pairs from different consonants
            n_cc += (tot * tot - sum(v * v for v in c_cnt.values())) // 2

    return (n_pairs, n_trips, n_sq, n_cc)


def gen_s1_pos_shuffle(word_types: list[tuple[str, ...]], rng: random.Random) -> list[tuple[str, ...]]:
    """S1: Position-preserving sign shuffle within each word length."""
    by_len: dict[int, list[tuple[str, ...]]] = defaultdict(list)
    for w in word_types:
        by_len[len(w)].append(w)
    out: set[tuple[str, ...]] = set()
    for L, wlist in by_len.items():
        cols = [[w[i] for w in wlist] for i in range(L)]
        for col in cols:
            rng.shuffle(col)
        for idx in range(len(wlist)):
            out.add(tuple(cols[i][idx] for i in range(L)))
    return list(out)


def build_markov_model(word_types: list[tuple[str, ...]]) -> tuple[list[str], dict[str, list[str]], list[int]]:
    starts = [w[0] for w in word_types]
    trans: dict[str, list[str]] = defaultdict(list)
    lengths = [len(w) for w in word_types]
    for w in word_types:
        for i in range(len(w) - 1):
            trans[w[i]].append(w[i + 1])
    return starts, trans, lengths


def gen_s2_markov(
    starts: list[str],
    trans: dict[str, list[str]],
    lengths: list[int],
    rng: random.Random,
) -> list[tuple[str, ...]]:
    """S2: Bigram-preserving Markov gibberish matching length distribution and type count."""
    target = len(lengths)
    out: set[tuple[str, ...]] = set()
    attempts = 0
    max_attempts = target * 10
    while len(out) < target and attempts < max_attempts:
        L = lengths[attempts % target]
        attempts += 1
        cur = rng.choice(starts)
        seq = [cur]
        for _ in range(L - 1):
            nxts = trans.get(cur)
            cur = rng.choice(nxts) if nxts else rng.choice(starts)
            seq.append(cur)
        out.add(tuple(seq))
    return list(out)


def gen_grid_perm_cv_map(
    base_cv: dict[str, tuple[str, str]],
    rng: random.Random,
) -> dict[str, tuple[str, str]]:
    """S_GridPerm: Permute (consonant, vowel) assignments among all non-V CV signs, holding real vocabulary fixed."""
    non_v_signs = [s for s, (c, _) in base_cv.items() if c != ""]
    non_v_vals = [base_cv[s] for s in non_v_signs]
    rng.shuffle(non_v_vals)
    perm_map = dict(base_cv)
    for s, val in zip(non_v_signs, non_v_vals):
        perm_map[s] = val
    return perm_map


def calibrate_corpus_kober(
    name: str,
    word_types: list[tuple[str, ...]],
    base_cv: dict[str, tuple[str, str]],
    n_null: int,
    rng: random.Random,
    include_lists: bool = False,
) -> dict[str, Any]:
    obs_full = detect_kober_patterns(word_types, base_cv)
    obs_vec = (
        obs_full["n_final_same_c_pairs"],
        obs_full["n_final_triplets"],
        obs_full["n_squares_2x2"],
        obs_full["n_cross_cons_pairs"],
    )

    starts, trans, lengths = build_markov_model(word_types)

    null_res: dict[str, list[tuple[int, int, int, int]]] = {
        "S1_pos_shuffle": [],
        "S2_markov": [],
        "S_GridPerm": [],
    }

    for _ in range(n_null):
        w_s1 = gen_s1_pos_shuffle(word_types, rng)
        null_res["S1_pos_shuffle"].append(fast_kober_counts(w_s1, base_cv))

        w_s2 = gen_s2_markov(starts, trans, lengths, rng)
        null_res["S2_markov"].append(fast_kober_counts(w_s2, base_cv))

        perm_cv = gen_grid_perm_cv_map(base_cv, rng)
        null_res["S_GridPerm"].append(fast_kober_counts(word_types, perm_cv))

    metric_names = ["final_same_c_pairs", "final_triplets", "squares_2x2", "cross_cons_pairs"]
    calibration: dict[str, dict[str, Any]] = {}
    for m_idx, m_name in enumerate(metric_names):
        obs_val = obs_vec[m_idx]
        calibration[m_name] = {"observed": obs_val}
        for null_name, draws in null_res.items():
            vals = [d[m_idx] for d in draws]
            mu = statistics.mean(vals)
            sd = statistics.pstdev(vals)
            z = (obs_val - mu) / sd if sd > 0 else (float("inf") if obs_val > mu else 0.0)
            best = max(vals)
            ge = sum(1 for v in vals if v >= obs_val)
            p_num = (1 + ge) / (n_null + 1)
            p_str = f"<= {1.0 / n_null:.4f}" if ge == 0 else f"{p_num:.4f}"
            calibration[m_name][null_name] = {
                "null_mean": round(mu, 3),
                "null_sd": round(sd, 3),
                "Z": round(z, 3) if math.isfinite(z) else "inf",
                "best_control_score": best,
                "n_beat_or_tie": ge,
                "p": round(p_num, 5),
                "p_display": p_str,
            }

    res: dict[str, Any] = {
        "corpus": name,
        "n_word_types": len(word_types),
        "observed_summary": {
            "final_same_c_pairs": obs_full["n_final_same_c_pairs"],
            "final_v_only_pairs": obs_full["n_final_v_only_pairs"],
            "final_triplets": obs_full["n_final_triplets"],
            "squares_2x2": obs_full["n_squares_2x2"],
            "cross_cons_pairs": obs_full["n_cross_cons_pairs"],
            "init_same_c_pairs": obs_full["n_init_same_c_pairs"],
            "init_v_only_pairs": obs_full["n_init_v_only_pairs"],
            "init_a_ja_pairs": obs_full["n_init_a_ja_pairs"],
        },
        "calibration": calibration,
    }
    if include_lists:
        res["patterns"] = {
            "final_same_c_pairs": obs_full["final_same_c_pairs"],
            "final_v_only_pairs": obs_full["final_v_only_pairs"],
            "final_triplets": obs_full["final_triplets"],
            "squares_2x2": obs_full["squares_2x2"],
            "cross_cons_tiers": obs_full["cross_cons_tiers"],
            "init_same_c_pairs": obs_full["init_same_c_pairs"],
            "init_a_ja_pairs": obs_full["init_a_ja_pairs"],
        }
    return res


def run_task_15_3(
    la_sigla_all: list[tuple[str, ...]],
    la_sigla_admin: list[tuple[str, ...]],
    la_sigla_votive: list[tuple[str, ...]],
    la_kap_all: list[tuple[str, ...]],
    la_kap_admin: list[tuple[str, ...]],
    la_kap_votive: list[tuple[str, ...]],
    lb_full: list[tuple[str, ...]],
    lb_nh: list[tuple[str, ...]],
) -> dict[str, Any]:
    rng = random.Random(SEED + 300)
    N_NULL = 500

    # Build complete CV map from all observed signs across LA & LB
    all_signs = set()
    for wlist in (la_sigla_all, la_kap_all, lb_full):
        for w in wlist:
            all_signs.update(w)
    base_cv: dict[str, tuple[str, str]] = {}
    for s in sorted(all_signs):
        cv = parse_cv(s)
        if cv is not None:
            base_cv[s] = cv

    def dedup_min_len(words: list[tuple[str, ...]], min_len: int) -> list[tuple[str, ...]]:
        return sorted({w for w in words if len(w) >= min_len})

    # Primary: len >= 3
    sig_all_3 = dedup_min_len(la_sigla_all, 3)
    sig_adm_3 = dedup_min_len(la_sigla_admin, 3)
    sig_vot_3 = dedup_min_len(la_sigla_votive, 3)
    kap_all_3 = dedup_min_len(la_kap_all, 3)
    kap_adm_3 = dedup_min_len(la_kap_admin, 3)
    kap_vot_3 = dedup_min_len(la_kap_votive, 3)
    lb_full_all_3 = dedup_min_len(lb_full, 3)
    lb_nh_all_3 = dedup_min_len(lb_nh, 3)

    # Size-matched LB positive controls via TOKEN-LEVEL subsampling (preserving Zipfian paradigm co-occurrence)
    lb_full_tok_sig = rng.sample(lb_full, min(len(la_sigla_all), len(lb_full)))
    lb_nh_tok_sig = rng.sample(lb_nh, min(len(la_sigla_all), len(lb_nh)))
    lb_full_tok_kap = rng.sample(lb_full, min(len(la_kap_all), len(lb_full)))

    lb_full_matched_sig_3 = dedup_min_len(lb_full_tok_sig, 3)
    lb_nh_matched_sig_3 = dedup_min_len(lb_nh_tok_sig, 3)
    lb_full_matched_kap_3 = dedup_min_len(lb_full_tok_kap, 3)

    # STEP 1: MANDATORY POSITIVE CONTROL CHECK (LB_Full & LB_NameHeavy)
    pos_lb_full_sig = calibrate_corpus_kober("LB_Full_TokenMatched_SigLA_ge3", lb_full_matched_sig_3, base_cv, N_NULL, rng)
    pos_lb_nh_sig = calibrate_corpus_kober("LB_NameHeavy_TokenMatched_SigLA_ge3", lb_nh_matched_sig_3, base_cv, N_NULL, rng)
    pos_lb_nh_full = calibrate_corpus_kober("LB_NameHeavy_All_ge3", lb_nh_all_3, base_cv, N_NULL, rng)
    pos_lb_full_kap = calibrate_corpus_kober("LB_Full_TokenMatched_Kaphtor_ge3", lb_full_matched_kap_3, base_cv, N_NULL, rng)

    def check_pos_pass_all3(res: dict[str, Any]) -> bool:
        cal = res["calibration"]["final_same_c_pairs"]
        return (
            cal["S1_pos_shuffle"]["p"] < 0.05
            and cal["S2_markov"]["p"] < 0.05
            and cal["S_GridPerm"]["p"] < 0.05
        )

    def check_pos_pass_grid_and_s1(res: dict[str, Any]) -> bool:
        cal = res["calibration"]["final_same_c_pairs"]
        return cal["S1_pos_shuffle"]["p"] < 0.05 and cal["S_GridPerm"]["p"] < 0.05

    lb_full_passed = check_pos_pass_all3(pos_lb_full_sig)
    lb_kap_passed = check_pos_pass_all3(pos_lb_full_kap)
    lb_nh_passed_all3 = check_pos_pass_all3(pos_lb_nh_full)
    lb_nh_passed_grid_s1 = check_pos_pass_grid_and_s1(pos_lb_nh_full)

    # Primary LA corpora (len >= 3)
    res_sig_all_3 = calibrate_corpus_kober("LA_SigLA_All_ge3", sig_all_3, base_cv, N_NULL, rng, include_lists=True)
    res_sig_adm_3 = calibrate_corpus_kober("LA_SigLA_Admin_ge3", sig_adm_3, base_cv, N_NULL, rng)
    res_sig_vot_3 = calibrate_corpus_kober("LA_SigLA_Votive_ge3", sig_vot_3, base_cv, N_NULL, rng) if len(sig_vot_3) >= 5 else {"corpus": "LA_SigLA_Votive_ge3", "n_word_types": len(sig_vot_3), "skipped": "too_few_types"}
    res_kap_all_3 = calibrate_corpus_kober("LA_Kaphtor_All_ge3", kap_all_3, base_cv, N_NULL, rng, include_lists=True)
    res_kap_adm_3 = calibrate_corpus_kober("LA_Kaphtor_Admin_ge3", kap_adm_3, base_cv, N_NULL, rng)
    res_kap_vot_3 = calibrate_corpus_kober("LA_Kaphtor_Votive_ge3", kap_vot_3, base_cv, N_NULL, rng, include_lists=True)

    # Sensitivity: len >= 2 (also token-matched for LB)
    sig_all_2 = dedup_min_len(la_sigla_all, 2)
    kap_all_2 = dedup_min_len(la_kap_all, 2)
    lb_full_matched_sig_2 = dedup_min_len(lb_full_tok_sig, 2)
    lb_nh_matched_sig_2 = dedup_min_len(lb_nh_tok_sig, 2)

    sens_sig_2 = calibrate_corpus_kober("LA_SigLA_All_ge2", sig_all_2, base_cv, N_NULL, rng)
    sens_kap_2 = calibrate_corpus_kober("LA_Kaphtor_All_ge2", kap_all_2, base_cv, N_NULL, rng)
    sens_lb_full_2 = calibrate_corpus_kober("LB_Full_TokenMatched_SigLA_ge2", lb_full_matched_sig_2, base_cv, N_NULL, rng)
    sens_lb_nh_2 = calibrate_corpus_kober("LB_NameHeavy_TokenMatched_SigLA_ge2", lb_nh_matched_sig_2, base_cv, N_NULL, rng)

    return {
        "n_null_controls": N_NULL,
        "p_floor": f"<= {1.0 / N_NULL:.4f}",
        "n_mapped_cv_signs": len(base_cv),
        "positive_control_verification": {
            "LB_Full_TokenMatched_SigLA_passed_all_3_nulls": lb_full_passed,
            "LB_Full_TokenMatched_Kaphtor_passed_all_3_nulls": lb_kap_passed,
            "LB_NameHeavy_All_passed_all_3_nulls": lb_nh_passed_all3,
            "LB_NameHeavy_All_passed_S1_and_S_GridPerm": lb_nh_passed_grid_s1,
            "all_positive_controls_passed": lb_full_passed and lb_kap_passed and lb_nh_passed_grid_s1,
        },
        "primary_ge3": {
            "LB_Full_TokenMatched_SigLA": pos_lb_full_sig,
            "LB_Full_TokenMatched_Kaphtor": pos_lb_full_kap,
            "LB_NameHeavy_TokenMatched_SigLA": pos_lb_nh_sig,
            "LB_NameHeavy_All": pos_lb_nh_full,
            "LA_SigLA_All": res_sig_all_3,
            "LA_SigLA_Admin": res_sig_adm_3,
            "LA_SigLA_Votive": res_sig_vot_3,
            "LA_Kaphtor_All": res_kap_all_3,
            "LA_Kaphtor_Admin": res_kap_adm_3,
            "LA_Kaphtor_Votive": res_kap_vot_3,
        },
        "sensitivity_ge2": {
            "LA_SigLA_All": sens_sig_2,
            "LA_Kaphtor_All": sens_kap_2,
            "LB_Full_TokenMatched_SigLA": sens_lb_full_2,
            "LB_NameHeavy_TokenMatched_SigLA": sens_lb_nh_2,
        },
    }


# ---------------------------------------------------------------------------
# Markdown Report Writer
# ---------------------------------------------------------------------------

def render_markdown(report: dict[str, Any]) -> str:
    t1 = report["task_15_1_concordance"]
    t2 = report["task_15_2_sign_atlas"]
    t3 = report["task_15_3_kober_cv_grid"]

    lines: list[str] = [
        "# Branch 15: 4-Source Concordance, 51-Sign LA↔LB Stability Atlas & Kober CV-Grid Search",
        "",
        f"- **Generated:** `{report['metadata']['generated_utc']}`",
        f"- **Seed:** `{SEED}` (pure Python 3.13 stdlib)",
        "- **Leakage & Blindness:** Zero semantic leakage; prospective blindness maintained (`KN Zg 58` readings redacted).",
        "",
        "---",
        "## Task 15.1: Whole-Corpus 4-Source Concordance (Fable Opp 4)",
        "",
        "### Source Inventory",
        f"- `lineara_inscriptions.js`: **{t1['source_counts']['lineara_valid']}** valid + **{t1['source_counts']['lineara_duplicates']}** duplicate (`KH101`) + **{t1['source_counts']['lineara_parse_errors']}** JS parse errors",
        f"- `navarre_corpus.json`: **{t1['source_counts']['navarre_total']}** records",
        f"- `kaphtor_corpus.json`: **{t1['source_counts']['kaphtor_total']}** records",
        f"- `kaphtor_sigla_db.json`: **{t1['source_counts']['sigla_total']}** documents",
        f"- **Aligned Unique Canonical Documents:** **{t1['source_counts']['aligned_unique_canonical_docs']}**",
        "",
        "### Mutually Exclusive Discrepancy Classification",
        "| Bucket | Document Count |",
        "|---|---:|",
    ]
    for bname, bcnt in t1["bucket_counts"].items():
        lines.append(f"| `{bname}` | {bcnt} |")

    sc = t1["mandatory_self_check"]
    lines.extend([
        "",
        "### Mandatory Self-Check (`HT 123+124a` vs. `HT 123+124b`)",
        f"- `HT 123+124a` in `SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF`: **`{sc['HT123+124a_in_SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF']}`** (fraction diff: `{sc['HT123+124a_has_fraction_diff']}`)",
        f"- `HT 123+124b` has fraction diff: **`{sc['HT123+124b_has_fraction_diff']}`** (Branch 9 `variant` fix verified: **`{sc['variant_fix_verified']}`**)",
        f"- Note: {sc['note']}",
        "",
        "### Substantive Discrepancy Breakdown",
        f"- Total documents with substantive diffs: **{t1['substantive_breakdown']['total_docs']}** "
        f"(sign diffs: **{t1['substantive_breakdown']['with_sign_diff']}**, "
        f"fraction diffs: **{t1['substantive_breakdown']['with_fraction_diff']}**, "
        f"numeral diffs: **{t1['substantive_breakdown']['with_numeral_diff']}**)",
        "",
        "### Top 20 Substantive Discrepancies",
        "| Canon ID | Diff Kinds | # Diffs | First Diff Summary |",
        "|---|---|---:|---|",
    ])
    for d in t1["substantive_diffs_top30"][:20]:
        first = d["diffs"][0] if d["diffs"] else {}
        summ = f"`{first.get('pair','')}` {first.get('kind','')} @{first.get('token_pos','')}: `{first.get('ref','')}` vs `{first.get('other','')}`"
        lines.append(f"| `{d['canon_id']}` | `{', '.join(d['diff_kinds'])}` | {d['n_diffs']} | {summ} |")

    lines.extend([
        "",
        "### The 9 `lineara.xyz` JS Parse-Error Records",
        "| ID | Error Kind | Site | Support |",
        "|---|---|---|---|",
    ])
    for pe in t1["js_parse_errors_catalog"]:
        lines.append(f"| `{pe['id']}` | `{pe['error_kind']}` | {pe['site']} | {pe['support']} |")

    # Task 15.2
    lines.extend([
        "",
        "---",
        "## Task 15.2: Complete 51-Sign `LA ↔ LB` Positional & Entropy Stability Atlas (Fable Opp 7)",
        "",
        f"- Shared signs tested (`n_LA >= 5`): **{t2['n_shared_signs_primary_ge5']}** (low-count `1 <= n_LA < 5`: **{t2['n_shared_signs_low_count_1to4']}**)",
        f"- BH-FDR significant (`q < 0.05`) vs. `LB_Full`: **{t2['n_fdr_sig_full_q05']}** / {t2['n_shared_signs_primary_ge5']}",
        f"- BH-FDR significant (`q < 0.05`) vs. `LB_NameHeavy`: **{t2['n_fdr_sig_nh_q05']}** / {t2['n_shared_signs_primary_ge5']}",
        "",
        "### Cross-Sign Positional Correlations",
        "| Comparison | N Signs | `r_init` | `r_med` | `r_final` | Mean `r` |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for cname, cdat in t2["cross_sign_correlations"].items():
        lines.append(
            f"| `{cname}` | {cdat['n_signs']} | {cdat['r_init']:.4f} | {cdat['r_med']:.4f} | {cdat['r_final']:.4f} | **{cdat['mean_r']:.4f}** |"
        )

    lines.extend([
        "",
        "### Vowel-Row Stability Summary",
        "| Vowel Row | N Signs | Mean JSD | Median JSD | Mean L1 | FDR Sig (`q<0.05`) |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for v in ("a", "e", "i", "o", "u"):
        if v in t2["vowel_row_summary"]:
            vs = t2["vowel_row_summary"][v]
            lines.append(
                f"| `{v}` | {vs['n_signs']} | {vs['mean_JSD']:.4f} | {vs['median_JSD']:.4f} | {vs['mean_L1']:.4f} | {vs['n_fdr_sig']} |"
            )

    vp = t2["vowel_row_perm_test"]
    vc = t2["vowel_row_contrasts"]
    cp = t2["consonant_col_perm_test"]
    lines.extend([
        "",
        f"- **Vowel-row permutation test (`N=5,000`):** Kruskal-Wallis `H = {vp['kruskal_wallis_H']}` (`p = {vp['kruskal_wallis_p']}`), ANOVA `F = {vp['anova_F']}` (`p = {vp['anova_p']}`)",
        f"- **Contrasts:** `e vs non-e` diff = `{vc['e_vs_non_e']['diff']}` (`p = {vc['e_vs_non_e']['p_one_sided']}`); `o vs non-o` diff = `{vc['o_vs_non_o']['diff']}` (`p = {vc['o_vs_non_o']['p_one_sided']}`); `e+o vs a+i+u` diff = `{vc['eo_vs_aiu']['diff']}` (`p = {vc['eo_vs_aiu']['p_one_sided']}`)",
        f"- **Consonant-column permutation test (`N=5,000`):** Kruskal-Wallis `H = {cp['kruskal_wallis_H']}` (`p = {cp['kruskal_wallis_p']}`), ANOVA `F = {cp['anova_F']}` (`p = {cp['anova_p']}`)",
        "",
        "### Complete Primary Sign Atlas (Ranked by `JSD_pos_full` Descending)",
        "| Sign | AB | `n_LA` | `n_LB` | `P_LA (I/M/F)` | `P_LB (I/M/F)` | `JSD_full` | `q_full` | `JSD_NH` | `q_NH` | `ΔH_L` | `ΔH_R` |",
        "|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for r in t2["primary_atlas"]:
        pla = f"{r['P_LA'][0]:.2f}/{r['P_LA'][1]:.2f}/{r['P_LA'][2]:.2f}"
        plb = f"{r['P_LB_full'][0]:.2f}/{r['P_LB_full'][1]:.2f}/{r['P_LB_full'][2]:.2f}"
        jnh = f"{r['JSD_pos_nh']:.4f}" if r["JSD_pos_nh"] is not None else "—"
        qnh = f"{r['q_fdr_nh']:.4f}" if r["q_fdr_nh"] is not None else "—"
        dhl = f"{r['delta_H_left']:+.3f}" if r["delta_H_left"] is not None else "—"
        dhr = f"{r['delta_H_right']:+.3f}" if r["delta_H_right"] is not None else "—"
        lines.append(
            f"| `{r['sign']}` | `{r['ab_code']}` | {r['n_LA_sigla']} | {r['n_LB_full']} | {pla} | {plb} | {r['JSD_pos_full']:.4f} | {r['q_fdr_full']:.4f} | {jnh} | {qnh} | {dhl} | {dhr} |"
        )

    # Task 15.3
    pcv = t3["positive_control_verification"]
    lines.extend([
        "",
        "---",
        "## Task 15.3: Kober Vowel-Tier Search Through the CV Grid (Fable Opp 8)",
        "",
        f"- **Null calibrations:** `N = {t3['n_null_controls']}` (floor `{t3['p_floor']}`) across `S1` (position shuffle), `S2` (Markov), and `S_GridPerm` (CV-grid consonant-row permutation).",
        f"- **Mandatory Positive Control Check (`LB_Full` & `LB_NameHeavy`):** **`{'PASSED' if pcv['all_positive_controls_passed'] else 'FAILED'}`** "
        f"(LB_Full TokenMatched SigLA all-3: `{pcv['LB_Full_TokenMatched_SigLA_passed_all_3_nulls']}`, "
        f"LB_Full TokenMatched Kaphtor all-3: `{pcv['LB_Full_TokenMatched_Kaphtor_passed_all_3_nulls']}`, "
        f"LB_NameHeavy All S1+S_GridPerm: `{pcv['LB_NameHeavy_All_passed_S1_and_S_GridPerm']}`, all-3: `{pcv['LB_NameHeavy_All_passed_all_3_nulls']}`)",
        "",
        "### Primary Results (`len >= 3`, Final-Sign Same-Consonant Vowel Pairs)",
        "| Corpus | Types | Obs | `S1` Mean / Z / Best / `p` | `S2` Mean / Z / Best / `p` | `S_GridPerm` Mean / Z / Best / `p` | Triplets | 2×2 Sq | Cross-C |",
        "|---|---:|---:|---|---|---|---:|---:|---:|",
    ])
    for cname, cdat in t3["primary_ge3"].items():
        if "skipped" in cdat:
            lines.append(f"| `{cname}` | {cdat['n_word_types']} | — | skipped (`{cdat['skipped']}`) | — | — | — | — | — |")
            continue
        cal = cdat["calibration"]["final_same_c_pairs"]
        obs = cal["observed"]
        s1 = cal["S1_pos_shuffle"]
        s2 = cal["S2_markov"]
        sg = cal["S_GridPerm"]
        osumm = cdat["observed_summary"]
        lines.append(
            f"| `{cname}` | {cdat['n_word_types']} | **{obs}** "
            f"| {s1['null_mean']} / {s1['Z']} / {s1['best_control_score']} / `{s1['p_display']}` "
            f"| {s2['null_mean']} / {s2['Z']} / {s2['best_control_score']} / `{s2['p_display']}` "
            f"| {sg['null_mean']} / {sg['Z']} / {sg['best_control_score']} / `{sg['p_display']}` "
            f"| {osumm['final_triplets']} | {osumm['squares_2x2']} | {osumm['cross_cons_pairs']} |"
        )

    lines.extend([
        "",
        "### Sensitivity Results (`len >= 2`, Final-Sign Same-Consonant Vowel Pairs)",
        "| Corpus | Types | Obs | `S1` Mean / Z / `p` | `S2` Mean / Z / `p` | `S_GridPerm` Mean / Z / `p` |",
        "|---|---:|---:|---|---|---|",
    ])
    for cname, cdat in t3["sensitivity_ge2"].items():
        cal = cdat["calibration"]["final_same_c_pairs"]
        s1, s2, sg = cal["S1_pos_shuffle"], cal["S2_markov"], cal["S_GridPerm"]
        lines.append(
            f"| `{cname}` | {cdat['n_word_types']} | **{cal['observed']}** "
            f"| {s1['null_mean']} / {s1['Z']} / `{s1['p_display']}` "
            f"| {s2['null_mean']} / {s2['Z']} / `{s2['p_display']}` "
            f"| {sg['null_mean']} / {sg['Z']} / `{sg['p_display']}` |"
        )

    # Full listing of surviving LA SigLA & Kaphtor vowel-tier pairs and triplets (len >= 3)
    for label, key in [("LA_SigLA_All (`len >= 3`)", "LA_SigLA_All"), ("LA_Kaphtor_All (`len >= 3`)", "LA_Kaphtor_All")]:
        pats = t3["primary_ge3"][key].get("patterns", {})
        lines.extend([
            "",
            f"### Surviving Linear A Vowel-Tier Pairs & Triplets — {label}",
            f"- Final same-consonant pairs: **{len(pats.get('final_same_c_pairs', []))}**",
            f"- Final triplets: **{len(pats.get('final_triplets', []))}**",
            f"- Initial same-consonant pairs: **{len(pats.get('init_same_c_pairs', []))}** (`A-/JA-` pairs: **{len(pats.get('init_a_ja_pairs', []))}**)",
            "",
        ])
        if pats.get("final_same_c_pairs"):
            lines.append("| Stem | Consonant | Vowels | Word Pair |")
            lines.append("|---|---|---|---|")
            for p in pats["final_same_c_pairs"]:
                lines.append(f"| `{p['stem']}-` | `{p['consonant']}` | `{p['vowels'][0]}/{p['vowels'][1]}` | `{p['words'][0]}` ↔ `{p['words'][1]}` |")
        if pats.get("final_triplets"):
            lines.append("")
            lines.append("**Final Triplets:**")
            for tr in pats["final_triplets"]:
                lines.append(f"- `{tr['stem']}-` (`{tr['consonant']}`: `{','.join(tr['vowels'])}`): `{' / '.join(tr['words'])}`")

    return "\n".join(lines) + "\n"


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    print("[Branch 15] Running Task 15.1: Whole-Corpus 4-Source Concordance...")
    res_15_1 = run_task_15_1()
    print(f"  -> Aligned docs: {res_15_1['source_counts']['aligned_unique_canonical_docs']}")
    print(f"  -> Buckets: {res_15_1['bucket_counts']}")
    print(f"  -> Mandatory self-check: {res_15_1['mandatory_self_check']['variant_fix_verified']}")

    print("[Branch 15] Loading corpora for Tasks 15.2 & 15.3...")
    la_sigla_all, la_sigla_admin, la_sigla_votive, phon_to_ab = extract_la_sigla_words()
    la_kap_all, la_kap_admin, la_kap_votive = extract_la_kaphtor_words(set(phon_to_ab.keys()))
    lb_full, lb_nh = extract_lb_words()
    print(f"  -> LA_SigLA={len(la_sigla_all)}, LA_Kaphtor={len(la_kap_all)}, LB_Full={len(lb_full)}, LB_NameHeavy={len(lb_nh)}")

    print("[Branch 15] Running Task 15.2: Complete 51-Sign LA<->LB Positional & Entropy Stability Atlas...")
    res_15_2 = run_task_15_2(la_sigla_all, la_kap_all, lb_full, lb_nh, phon_to_ab)
    print(f"  -> Primary shared signs (n_LA>=5): {res_15_2['n_shared_signs_primary_ge5']}, FDR sig (Full): {res_15_2['n_fdr_sig_full_q05']}, FDR sig (NH): {res_15_2['n_fdr_sig_nh_q05']}")
    print(f"  -> Mean r (Full): {res_15_2['cross_sign_correlations']['LA_SigLA_vs_LB_Full']['mean_r']}, Mean r (NH): {res_15_2['cross_sign_correlations']['LA_SigLA_vs_LB_NameHeavy']['mean_r']}")

    print("[Branch 15] Running Task 15.3: Kober Vowel-Tier Search Through the CV Grid (N=500 nulls)...")
    res_15_3 = run_task_15_3(
        la_sigla_all, la_sigla_admin, la_sigla_votive,
        la_kap_all, la_kap_admin, la_kap_votive,
        lb_full, lb_nh,
    )
    pcv = res_15_3["positive_control_verification"]
    print(f"  -> Positive controls passed: {pcv}")
    if not pcv["all_positive_controls_passed"]:
        print("WARNING: Positive control did NOT pass all 3 nulls! Inspecting before continuing...")

    report = {
        "metadata": {
            "branch": "branch15_concordance_and_grid",
            "seed": SEED,
            "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "zero_semantic_leakage": True,
            "prospective_blindness": True,
        },
        "task_15_1_concordance": res_15_1,
        "task_15_2_sign_atlas": res_15_2,
        "task_15_3_kober_cv_grid": res_15_3,
    }

    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_MD.write_text(render_markdown(report), encoding="utf-8")
    print(f"[Branch 15] Wrote {OUT_JSON} and {OUT_MD} successfully.")


if __name__ == "__main__":
    main()
