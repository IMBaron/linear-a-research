"""Branch 9 — Fetch & SHA-256 Verify 6 GORILA Plates + Build 4-Edition Alignment Dump.

Pure Python 3.13 stdlib only. Zero semantic leakage.
Downloads pinned images from mwenge/lineara.xyz@9c81beba669a4ffec3f5b29d4e7748d02c060eff
and optionally attempts SigLA per-sign PNG fetches for HT 123a pos 15-16.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re
import struct
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "branch9_gorila_autopsy"
PLATES_DIR = OUT_DIR / "plates"
PLATES_DIR.mkdir(parents=True, exist_ok=True)

COMMIT = "9c81beba669a4ffec3f5b29d4e7748d02c060eff"
BASE_URL = f"https://raw.githubusercontent.com/mwenge/lineara.xyz/{COMMIT}/images/"

PLATES = [
    ("HT9a-Facsimile.jpg", "HT 9a", "facsimile", "GORILA Vol. 1, p. 18 (CEFAEL sp=54)"),
    ("HT9a-Inscription.jpg", "HT 9a", "inscription_photo", "GORILA Vol. 1, p. 18 (CEFAEL sp=54)"),
    ("HT123+124a-Facsimile.jpg", "HT 123+124a", "facsimile", "GORILA Vol. 1 (CEFAEL sp=246)"),
    ("HT123+124a-Inscription.jpg", "HT 123+124a", "inscription_photo", "GORILA Vol. 1 (CEFAEL sp=246)"),
    ("HT123+124b-Facsimile.jpg", "HT 123+124b", "facsimile", "GORILA Vol. 1 (CEFAEL sp=248)"),
    ("HT123+124b-Inscription.jpg", "HT 123+124b", "inscription_photo", "GORILA Vol. 1 (CEFAEL sp=248)"),
]


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """Parse JPEG width/height from SOF markers using stdlib only."""
    if not data.startswith(b"\xff\xd8"):
        return None
    i = 2
    n = len(data)
    while i + 9 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return (w, h)
        i += seg_len
    return None


def download_plate(filename: str) -> tuple[bytes, str]:
    candidates = [
        BASE_URL + urllib.parse.quote(filename, safe=".-_"),
        BASE_URL + filename,
    ]
    last_err = None
    for url in candidates:
        req = urllib.request.Request(url, headers={"User-Agent": "V3R1T4S-LinearA-Research/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                if data.startswith(b"\xff\xd8\xff"):
                    return data, url
                last_err = ValueError(f"Non-JPEG payload ({len(data)} bytes) from {url}")
        except Exception as e:
            last_err = e
    raise RuntimeError(f"Failed to download {filename}: {last_err}")


def fetch_optional_sigla_pngs() -> list[dict]:
    urls = [
        ("sigla_HT123a_full.png", "https://sigla.phis.me/document/HT%20123a/HT%20123a.png"),
        ("sigla_HT123a_pos15.png", "https://sigla.phis.me/document/HT%20123a/HT%20123a_15.png"),
        ("sigla_HT123a_pos16.png", "https://sigla.phis.me/document/HT%20123a/HT%20123a_16.png"),
    ]
    out = []
    for fname, url in urls:
        req = urllib.request.Request(url, headers={"User-Agent": "V3R1T4S-LinearA-Research/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                if data.startswith(b"\x89PNG"):
                    p = PLATES_DIR / fname
                    p.write_bytes(data)
                    out.append({
                        "file": fname,
                        "url": url,
                        "status": "OK",
                        "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(),
                    })
                else:
                    out.append({"file": fname, "url": url, "status": f"NON_PNG ({len(data)} B)"})
        except Exception as e:
            out.append({"file": fname, "url": url, "status": f"SKIPPED ({type(e).__name__}: {e})"})
    return out


def format_sigla_sign(s: dict) -> str:
    """Fix Branch 2 parser omission: preserve sign['variant'] (e.g. L + variant '2' -> L2)."""
    name = s.get("name") or s.get("phon") or s.get("code") or "?"
    var = s.get("variant")
    if var and not str(name).endswith(str(var)):
        return f"{name}{var}"
    return str(name)


def build_editions_alignment() -> dict:
    with open(ROOT / "data/pinned/kaphtor_sigla_db.json", "r", encoding="utf-8") as f:
        sigla_docs = json.load(f)["documents"]
    with open(ROOT / "data/pinned/navarre_corpus.json", "r", encoding="utf-8") as f:
        nav = json.load(f)
    with open(ROOT / "data/pinned/kaphtor_corpus.json", "r", encoding="utf-8") as f:
        kap_list = json.load(f)
    kap_by_norm = {}
    for r in kap_list:
        if isinstance(r, dict):
            for nm in [r.get("name")] + list(r.get("names") or []):
                if nm:
                    kap_by_norm[str(nm).replace(" ", "").upper()] = r

    # Parse lineara_inscriptions.js entries via scripts/parse_lineara_js.py helper or regex
    la_txt = (ROOT / "data/pinned/lineara_inscriptions.js").read_text(encoding="utf-8")

    def extract_lineara_block(key: str) -> dict:
        m = re.search(rf'"{re.escape(key)}"\s*:\s*\{{(.*?)\n\s*\}}\s*,', la_txt, re.S)
        if not m:
            return {}
        blk = m.group(1)
        tw = re.search(r'"transliteratedWords"\s*:\s*\[(.*?)\]', blk, re.S)
        ws = re.search(r'"words"\s*:\s*\[(.*?)\]', blk, re.S)
        return {
            "transliteratedWords": re.findall(r'"([^"]*)"', tw.group(1)) if tw else [],
            "words": re.findall(r'"([^"]*)"', ws.group(1)) if ws else [],
        }

    targets = [
        ("HT 9a", "HT9a", "HT 9a"),
        ("HT 123+124a", "HT123+124a", "HT 123a"),
        ("HT 123+124b", "HT123+124b", "HT 123b"),
    ]
    alignment = {}
    for nav_id, la_id, sigla_id in targets:
        nrec = nav.get(nav_id) or nav.get(la_id) or {}
        krec = kap_by_norm.get(la_id.upper()) or kap_by_norm.get(sigla_id.replace(" ", "").upper()) or {}
        srec = sigla_docs.get(sigla_id, {})
        lrec = extract_lineara_block(la_id)

        sigla_positions = []
        sigla_fracs_fixed = []
        for p in srec.get("positions", []):
            rendered = [format_sigla_sign(s) for s in p.get("signs", [])]
            entry = {
                "pos": p["position"],
                "role": p.get("role"),
                "read": p.get("read"),
                "certain": p.get("certain"),
                "erased": p.get("erased"),
                "rendered": rendered,
                "raw_signs": p.get("signs", []),
            }
            sigla_positions.append(entry)
            if p.get("role") == "fraction" or any(str(s.get("code", "")).startswith("A7") for s in p.get("signs", [])):
                sigla_fracs_fixed.extend(rendered)

        alignment[nav_id] = {
            "navarre_id": nav_id,
            "lineara_id": la_id,
            "sigla_id": sigla_id,
            "sigla_edition_url": srec.get("edition_url"),
            "navarre_gorila_ref": nrec.get("gorila_ref"),
            "navarre_unicode_text": nrec.get("unicode_text"),
            "lineara_transliteratedWords": lrec.get("transliteratedWords", []),
            "kaphtor_name": krec.get("name"),
            "kaphtor_transliteratedWords": krec.get("transliteratedWords", []),
            "sigla_fractions_with_variant": sigla_fracs_fixed,
            "sigla_positions_count": len(sigla_positions),
            "sigla_positions": sigla_positions,
        }
    return alignment


def main() -> None:
    manifest_entries = []
    for fname, tablet, kind, ref in PLATES:
        data, url = download_plate(fname)
        out_path = PLATES_DIR / fname
        out_path.write_bytes(data)
        dims = jpeg_dimensions(data)
        sha = hashlib.sha256(data).hexdigest()
        manifest_entries.append({
            "file": fname,
            "tablet": tablet,
            "kind": kind,
            "gorila_ref": ref,
            "commit_sha": COMMIT,
            "url": url,
            "bytes": len(data),
            "width_px": dims[0] if dims else None,
            "height_px": dims[1] if dims else None,
            "sha256": sha,
        })
        print(f"OK {fname}: {len(data):,} B, {dims}, sha256={sha[:12]}...")

    opt_sigla = fetch_optional_sigla_pngs()
    for item in opt_sigla:
        print(f"SIGLA {item['file']}: {item['status']}")

    manifest = {
        "schema_version": "1.0.0",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_repo": "mwenge/lineara.xyz",
        "commit_sha": COMMIT,
        "plates": manifest_entries,
        "optional_sigla_pngs": opt_sigla,
    }
    (OUT_DIR / "PLATE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    alignment = build_editions_alignment()
    (OUT_DIR / "editions_alignment.json").write_text(
        json.dumps(alignment, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("\n=== 4-EDITION FRACTION ALIGNMENT (WITH VARIANT FIX) ===")
    for k, v in alignment.items():
        print(f"{k}: kaphtor={v['kaphtor_name']}, sigla_pos={v['sigla_positions_count']}, sigla_fracs={v['sigla_fractions_with_variant']}")
        if k == "HT 123+124a":
            print("  HT 123a positions 12..20:")
            for p in v["sigla_positions"]:
                if 12 <= p["pos"] <= 20:
                    print(f"    pos {p['pos']}: role={p['role']} certain={p['certain']} rendered={p['rendered']}")


if __name__ == "__main__":
    main()
