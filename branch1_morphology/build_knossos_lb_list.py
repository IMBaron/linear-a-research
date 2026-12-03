"""Build pre-registered Knossos Linear B personal-name / toponym candidate lists.

Uses ONLY Linear B data (kaphtor_linear_b_tokens.jsonl + mwenge words_in_linearb.js).
ZERO inspection of Linear A contexts or logogram adjacencies.
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from parse_lineara_js import parse_words_in_linearb  # noqa: E402

LBT_PATH = ROOT / "data" / "pinned" / "kaphtor_linear_b_tokens.jsonl"
OUT_PATH = ROOT / "branch1_morphology" / "knossos_lb_candidates.json"

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

# Classic Knossos personnel, shepherd, anthroponym, and toponym tablet series
ONOMASTIC_SERIES = {
    "AS", "AM", "AK", "AP", "AI", "B", "C",
    "DA", "DB", "DC", "DD", "DE", "DF", "DG", "DK", "DL", "DM", "DN", "DO", "DV",
    "V",
}

# Transparent exclusion list of high-frequency Greek common vocabulary / appellatives in KN
GREEK_APPELLATIVES = {
    "TO-SO", "TO-SA", "TO-SO-DE", "TO-SA-DE",
    "KO-WO", "KO-WA", "KO-WO-I",
    "PO-ME", "PO-ME-NE", "DO-E-RO", "DO-E-RA", "DO-E-RO-I",
    "TE-O", "TE-O-JO", "TE-O-I",
    "PA-SI", "PA-TE", "PA-TA", "PA-SA",
    "ME-ZO", "ME-ZO-E", "ME-ZO-A2", "ME-WI-JO", "ME-WI-JO-E", "ME-U-JO",
    "NE-WO", "NE-WA", "PA-RA-JO", "PA-RA-JA",
    "PE-RU-SI-NU-WO", "PE-RU-SI-NU-WA",
    "O-PE-RO", "A-PU-DO-SI", "A-PU-DO-KE",
    "TA-RA-SI-JA", "O-NO", "E-KE", "E-KO-SI",
    "WE-KA-TA", "KI-RI-TA", "SI-TO", "WO-NO", "E-RA-WO",
    "KU-RO", "KI-RO", "PO-TO-KU-RO",
    "DI-DA-KA-RE", "DA-MA-TE", "WA-NA-KA", "WA-NA-KA-TE-RO", "RA-WA-KE-SI-JO",
    "KO-RE-TE", "PO-RO-KO-RE-TE", "QA-SI-RE-U",
    "PE-KO-TO", "TU-NA-NO", "TE-PA", "PA-WE-A", "PA-WE-A2",
    "A-RO-U-RA", "KO-TO-NA", "KE-KE-ME-NA", "KI-TI-ME-NA",
    "A-KO-RA", "A-KO-RA-JA", "A-KO-RA-JO", "WE-WE-SI-JO",
    "O-PA", "KI-RI-JO-TE", "ZA-WE-TE", "KA-TA-MI-JO",
}


def norm_sign_group(raw: str) -> str | None:
    s = str(raw or "").strip().translate(SUBSCRIPT_MAP)
    s = s.strip("'\"`.,; ")
    if not s:
        return None
    if any(ch in s for ch in "[]?…"):
        return None
    parts = [p.strip().upper() for p in s.split("-") if p.strip()]
    if len(parts) < 2:
        return None
    # Keep only valid syllabic sign tokens (letters + optional digits, or *NNN)
    for p in parts:
        if not re.match(r"^(?:[A-Z]+[0-9]*|\*[0-9]+[A-Z]?)$", p):
            return None
    return "-".join(parts)


def extract_series(doc_id: str) -> str:
    # e.g. "KN As(1) 603" -> "AS", "KN Db 1168" -> "DB", "KN B(1) 988" -> "B"
    m = re.match(r"^KN\s+([A-Za-z]+)", doc_id.strip())
    return m.group(1).upper() if m else ""


def main() -> None:
    kn_all: dict[str, set[str]] = collections.defaultdict(set)
    kn_onom: dict[str, set[str]] = collections.defaultdict(set)
    series_counts: collections.Counter = collections.Counter()
    total_kn_rows = 0
    clean_damos_kn_rows = 0

    with LBT_PATH.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            doc_id = str(rec.get("document_id") or "")
            if not doc_id.startswith("KN "):
                continue
            total_kn_rows += 1
            if rec.get("editorial_status") != "clean":
                continue
            if rec.get("source_status") not in ("DAMOS_VERIFIED_EXACT", "DAMOS_VERIFIED_VARIANTS"):
                continue
            clean_damos_kn_rows += 1
            tok = norm_sign_group(rec.get("token_normalized") or "")
            if not tok:
                continue
            ser = extract_series(doc_id)
            series_counts[ser] += 1
            kn_all[tok].add(doc_id)
            if ser in ONOMASTIC_SERIES and tok not in GREEK_APPELLATIVES:
                kn_onom[tok].add(doc_id)

    # Cross-check mwenge words_in_linearb.js filtered strictly to KN tablets
    mw_lb = parse_words_in_linearb()
    mw_kn: dict[str, list[str]] = {}
    for word, refs in mw_lb.items():
        kn_refs = [r for r in refs if r.strip().startswith("KN ")]
        if kn_refs:
            nw = norm_sign_group(word)
            if nw:
                mw_kn[nw] = sorted(kn_refs)

    payload = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "provenance": {
            "linear_b_source": "data/pinned/kaphtor_linear_b_tokens.jsonl (DAMOS_VERIFIED_EXACT/VARIANTS, clean, KN only)",
            "mwenge_cross_check": "data/pinned/lineara_words_in_linearb.js (KN refs only)",
            "linear_a_context_used": False,
        },
        "stats": {
            "total_kn_rows": total_kn_rows,
            "clean_damos_kn_rows": clean_damos_kn_rows,
            "kn_all_clean_types": len(kn_all),
            "kn_onomastic_series_types": len(kn_onom),
            "mwenge_kn_types": len(mw_kn),
            "top_kn_series": series_counts.most_common(15),
        },
        "onomastic_series_included": sorted(ONOMASTIC_SERIES),
        "greek_appellatives_excluded": sorted(GREEK_APPELLATIVES),
        "kn_onomastic_series": {k: sorted(v) for k, v in sorted(kn_onom.items())},
        "kn_all_clean": {k: sorted(v) for k, v in sorted(kn_all.items())},
        "mwenge_kn_identical": mw_kn,
    }
    raw = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    OUT_PATH.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    print(f"Wrote {OUT_PATH} sha256={digest}")
    print(json.dumps(payload["stats"], indent=2))


if __name__ == "__main__":
    main()
