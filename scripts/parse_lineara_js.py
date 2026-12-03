"""Strict pure-Python parsers for mwenge/lineara.xyz JS files (no JS execution)."""
from __future__ import annotations

import ast
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_DIR = ROOT / "data" / "pinned"


def parse_lineara_inscriptions(path: Path | None = None) -> dict:
    """Strictly parse LinearAInscriptions.js record-by-record without JS eval.

    Returns dict with:
      - records: dict[str, dict] of unique, valid JSON records
      - duplicates: dict[str, list[dict]] of duplicate IDs (e.g. KH101)
      - parse_errors: list[dict] of malformed JSON records
    """
    p = path or (PINNED_DIR / "lineara_inscriptions.js")
    text = p.read_text(encoding="utf-8")
    marker = "var inscriptions = new Map(["
    if text.count(marker) != 1:
        raise ValueError(f"Expected exactly 1 map marker in {p}")
    start = text.index(marker) + len(marker)
    end = text.index("\n]);", start)
    body = text[start:end]

    heads = list(re.finditer(r'^\[("[^"\n]+"),\{', body, re.M))
    if not heads:
        raise ValueError("No record headers found")

    groups: dict[str, list[dict]] = collections.defaultdict(list)
    for idx, m in enumerate(heads):
        stop = heads[idx + 1].start() if idx + 1 < len(heads) else len(body)
        literal = body[m.start() : stop].strip().removesuffix(",").rstrip()
        fid = json.loads(m.group(1))
        try:
            pair = json.loads(literal)
            if pair[0] != fid or not isinstance(pair[1], dict):
                raise ValueError(f"Mismatched key/value for {fid}")
            groups[fid].append(pair[1])
        except Exception as exc:
            groups[fid].append({"_parse_error": str(exc), "_raw_head": literal[:120]})

    records: dict[str, dict] = {}
    duplicates: dict[str, list[dict]] = {}
    parse_errors: list[dict] = []

    for fid, vals in groups.items():
        if len(vals) > 1:
            duplicates[fid] = vals
        elif "_parse_error" in vals[0]:
            parse_errors.append({"id": fid, "error": vals[0]["_parse_error"]})
        else:
            records[fid] = vals[0]

    return {
        "records": records,
        "duplicates": duplicates,
        "parse_errors": parse_errors,
    }


def parse_words_in_linearb(path: Path | None = None) -> dict[str, list[str]]:
    """Strictly parse mwenge words_in_linearb.js (var identicalWords = new Map([...]))."""
    p = path or (PINNED_DIR / "lineara_words_in_linearb.js")
    text = p.read_text(encoding="utf-8")
    marker = "var identicalWords = new Map(["
    if text.count(marker) != 1:
        raise ValueError(f"Expected exactly 1 identicalWords marker in {p}")
    start = text.index(marker) + len(marker)
    end = text.index("]);", start)
    body = text[start:end]

    out: dict[str, list[str]] = {}
    for line in body.splitlines():
        s = line.strip()
        if not s or not s.startswith("["):
            continue
        if s.endswith(","):
            s = s[:-1].rstrip()
        pair = ast.literal_eval(s)
        if isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str) and isinstance(pair[1], list):
            out[pair[0]] = [str(x) for x in pair[1]]
    return out


if __name__ == "__main__":
    res = parse_lineara_inscriptions()
    lb = parse_words_in_linearb()
    print(
        json.dumps(
            {
                "valid_records": len(res["records"]),
                "duplicates": sorted(res["duplicates"].keys()),
                "parse_error_count": len(res["parse_errors"]),
                "words_in_linearb_count": len(lb),
            },
            indent=2,
        )
    )
