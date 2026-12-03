"""Pin strictly epigraphic Cretan Hieroglyphic & Cypro-Minoan files from kaphtor (4bab6316).

Intentionally excludes all speculative lexicons and translations.

Usage:
  python branch4_structural/pin_aegean_scripts.py
  python branch4_structural/pin_aegean_scripts.py --verify
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "pinned" / "aegean_scripts"
MANIFEST_PATH = OUT_DIR / "AEGEAN_MANIFEST.json"

KAPHTOR_SHA = "4bab6316c2955a9bab967d970425eaf7aa7e5aa0"
RAW_BASE = f"https://raw.githubusercontent.com/plasma-ai/kaphtor/{KAPHTOR_SHA}"

TARGETS = [
    ("cretan_hieroglyphic_inscriptions.json", "data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_inscriptions.json", 400_000),
    ("ch_la_correspondences.json", "data/linear-a/cretan-hieroglyphic/cretan_hieroglyphic_ch_la_correspondences.json", 20_000),
    ("fmv2021_signlist.json", "data/linear-a/cretan-hieroglyphic/fmv2021_signlist.json", 10_000),
    ("cypro_minoan_catalogue.json", "data/ane/cypro-minoan/catalogue.json", 500_000),
    ("cypro_minoan_grid.json", "data/ane/cypro-minoan/grid.json", 5_000),
    ("cypro_minoan_MANIFEST.json", "data/ane/cypro-minoan/MANIFEST.json", 5_000),
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "linear-a-research/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def run_pin() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    existing = {}
    if MANIFEST_PATH.is_file():
        m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        existing = {f["name"]: f for f in m.get("files", [])}

    entries = []
    for local_name, repo_path, min_b in TARGETS:
        dest = OUT_DIR / local_name
        url = f"{RAW_BASE}/{repo_path}"
        prev = existing.get(local_name)
        if dest.is_file() and prev and prev.get("url") == url and sha256_file(dest) == prev.get("sha256"):
            entries.append(prev)
            print(f"[SKIP] {local_name} ({dest.stat().st_size:,} B)")
            continue
        data = download(url)
        if len(data) < min_b or data.startswith(b"version https://git-lfs.github.com"):
            raise RuntimeError(f"Bad download for {local_name}: {len(data)} B")
        dest.write_bytes(data)
        entries.append(
            {
                "name": local_name,
                "repo_path": repo_path,
                "commit_sha": KAPHTOR_SHA,
                "url": url,
                "bytes": len(data),
                "sha256": sha256_bytes(data),
            }
        )
        print(f"[ OK ] {local_name} ({len(data):,} B)")

    manifest = {
        "schema_version": "1.0.0",
        "kaphtor_commit_sha": KAPHTOR_SHA,
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "firewall_note": "Strictly epigraphic corpora & paleographic correspondence tables only; zero lexicons or translations.",
        "files": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH} ({len(entries)} files)")


def run_verify_and_inspect() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for e in manifest["files"]:
        p = OUT_DIR / e["name"]
        assert p.is_file() and p.stat().st_size == e["bytes"] and sha256_file(p) == e["sha256"]

    ch = json.loads((OUT_DIR / "cretan_hieroglyphic_inscriptions.json").read_text(encoding="utf-8"))
    ch_recs = ch["records"]
    chla = json.loads((OUT_DIR / "ch_la_correspondences.json").read_text(encoding="utf-8"))
    cm = json.loads((OUT_DIR / "cypro_minoan_catalogue.json").read_text(encoding="utf-8"))
    cmg = json.loads((OUT_DIR / "cypro_minoan_grid.json").read_text(encoding="utf-8"))

    # Inspect CH sample
    ch_seq_rec = next((r for r in ch_recs if r.get("sign_sequences")), ch_recs[0])
    # Inspect CM classes & sample
    cm_classes = collections.Counter()
    cm_sample = None
    for k, v in cm.items():
        if isinstance(v, dict):
            cls = v.get("cm_class") or v.get("script") or v.get("sub_script") or v.get("classification") or "UNK"
            cm_classes[str(cls)] += 1
            if cm_sample is None and any(fk in v for fk in ("signs", "sign_groups", "sequences", "words", "transcription", "text")):
                cm_sample = (k, list(v.keys()), {fk: v[fk] for fk in list(v.keys())[:12]})

    print("AEGEAN_VERIFIED")
    print(f"  CH records: {len(ch_recs)} | sample keys: {list(ch_seq_rec.keys())}")
    print(f"  CH sample sign_sequences[0]: {json.dumps(ch_seq_rec.get('sign_sequences', [])[:1], ensure_ascii=False)[:300]}")
    print(f"  CH-LA correspondences: {len(chla.get('records', []))} | sample[0]: {json.dumps(chla.get('records', [])[:1], ensure_ascii=False)[:300]}")
    print(f"  CM catalogue entries: {len(cm)} | classes: {dict(cm_classes)}")
    if cm_sample:
        print(f"  CM sample doc {cm_sample[0]} keys: {cm_sample[1]}")
        # Print whichever field holds sequences
        doc0 = cm[cm_sample[0]]
        for fk in ("cm_class", "script", "classification", "site", "support", "object_type", "sign_groups", "words", "sequences", "signs", "lines", "transcription", "tokens"):
            if fk in doc0:
                print(f"    CM[{fk}]: {json.dumps(doc0[fk], ensure_ascii=False)[:250]}")
    print(f"  CM grid keys: {list(cmg.keys())}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        run_verify_and_inspect()
    else:
        run_pin()
        run_verify_and_inspect()


if __name__ == "__main__":
    main()
