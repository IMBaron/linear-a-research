"""Pin minimal plasma-ai/kaphtor kernel suite + shipped open inputs at SHA 4bab6316...

Reuses already-pinned corpus.json, sigla_db.json, and linear_b_tokens.jsonl from data/pinned/.
Intentionally excludes lexicon.json, translations.json, and onomasticon.json.

Usage:
  python branch3_kaphtor_audit/pin_kaphtor_suite.py
  python branch3_kaphtor_audit/pin_kaphtor_suite.py --verify
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT_DIR = ROOT / "branch3_kaphtor_audit"
VENDOR = AUDIT_DIR / "vendor_kaphtor"
MANIFEST_PATH = AUDIT_DIR / "VENDOR_MANIFEST.json"

KAPHTOR_SHA = "4bab6316c2955a9bab967d970425eaf7aa7e5aa0"
RAW_BASE = f"https://raw.githubusercontent.com/plasma-ai/kaphtor/{KAPHTOR_SHA}"
MEDIA_BASE = f"https://media.githubusercontent.com/media/plasma-ai/kaphtor/{KAPHTOR_SHA}"

RAW_FILES = [
    "models/language-id-kernel/SIGNATURE.txt",
    "models/language-id-kernel/lid.py",
    "models/language-id-kernel/pilot.py",
    "models/language-id-kernel/pilot_fix1.py",
    "models/language-id-kernel/kaphtor_kernel.py",
    "models/language-id-kernel/anchors_d.py",
    "models/language-id-kernel/auto_anchors_j.py",
    "models/language-id-kernel/fractions_k.py",
    "models/language-id-kernel/morphology_i.py",
    "models/language-id-kernel/kober_b.py",
    "models/language-id-kernel/liturgy_c.py",
    "models/language-id-kernel/homomorph_l.py",
    "models/language-id-kernel/render/c_align.py",
    "models/language-id-kernel/render/c_render.py",
    "models/language-id-kernel/render/c_texts.py",
    "models/language-id-kernel/render/c_pseudo.py",
    "models/language-id-kernel/render/null_r.py",
    "models/language-id-kernel/render/pointed.py",
    "models/language-id-kernel/render/series.json",
    "models/language-id-kernel/render/series-a5-proposed.json",
    "models/language-id-kernel/render/signs-a5-proposed.json",
    "tools/core/greek_spelling.py",
]

REUSE_FILES = [
    (ROOT / "data/pinned/kaphtor_corpus.json", "data/linear-a/corpus.json"),
    (ROOT / "data/pinned/kaphtor_sigla_db.json", "data/linear-a/sigla_db.json"),
    (ROOT / "data/pinned/kaphtor_linear_b_tokens.jsonl", "data/share-alike/linear-b/linear_b_tokens.jsonl"),
]

LFS_FILES = [
    ("data/contact/akkadian_lexicon.jsonl", 2_000_000),
    ("data/contact/hebrew_lexicon.jsonl", 3_000_000),
    ("data/share-alike/greek/lsj_glosses.jsonl", 10_000_000),
    ("data/share-alike/greek/lsj_lb_keys.jsonl", 8_000_000),
    ("data/share-alike/greek/diodorus_1_5.jsonl", 1_000_000),
    ("data/share-alike/cuneiform/sumerian_epsd2_lexicon.jsonl", 100_000),
    ("data/share-alike/cuneiform/oracc_akkadian.jsonl", 2_500_000),
    ("data/share-alike/cuneiform/oracc_sumerian.jsonl", 700_000),
    ("data/share-alike/hebrew/oshb_words.jsonl", 20_000_000),
    ("data/share-alike/ugaritic/eupt_tokens.jsonl", 100_000),
    ("data/share-alike/anatolian/tlhdig_docs.jsonl", 5_000_000),
    ("data/share-alike/latin/latinf_forms.jsonl", 30_000_000),
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "linear-a-research/1.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def check_not_stub(rel: str, data: bytes, min_bytes: int) -> None:
    if data.startswith(b"version https://git-lfs.github.com"):
        raise RuntimeError(f"LFS pointer stub returned for {rel}!")
    if len(data) < min_bytes:
        raise RuntimeError(f"{rel} too small: {len(data)} < {min_bytes}")


def run_pin() -> None:
    existing = {}
    if MANIFEST_PATH.is_file():
        m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        existing = {f["rel_path"]: f for f in m.get("files", [])}

    entries = []

    for rel in RAW_FILES:
        dest = VENDOR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        url = f"{RAW_BASE}/{rel}"
        prev = existing.get(rel)
        if dest.is_file() and prev and prev.get("url") == url and sha256_file(dest) == prev.get("sha256"):
            entries.append(prev)
            continue
        data = download(url)
        dest.write_bytes(data)
        entries.append(
            {"rel_path": rel, "kind": "raw", "url": url, "bytes": len(data), "sha256": sha256_bytes(data)}
        )
        print(f"[RAW ] {rel} ({len(data):,} B)")

    for src, rel in REUSE_FILES:
        dest = VENDOR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        assert src.is_file(), f"Missing pinned source {src}"
        if not dest.is_file() or sha256_file(dest) != sha256_file(src):
            shutil.copy2(src, dest)
            print(f"[COPY] {rel} <- {src.name}")
        entries.append(
            {
                "rel_path": rel,
                "kind": "reused_pinned",
                "source": str(src.relative_to(ROOT)).replace("\\", "/"),
                "bytes": dest.stat().st_size,
                "sha256": sha256_file(dest),
            }
        )

    for rel, min_b in LFS_FILES:
        dest = VENDOR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        url = f"{MEDIA_BASE}/{rel}"
        prev = existing.get(rel)
        if dest.is_file() and prev and prev.get("url") == url and sha256_file(dest) == prev.get("sha256"):
            assert dest.stat().st_size >= min_b
            entries.append(prev)
            print(f"[SKIP] {rel} ({dest.stat().st_size:,} B)")
            continue
        print(f"[LFS ] {rel} ...")
        data = download(url)
        check_not_stub(rel, data, min_b)
        dest.write_bytes(data)
        entries.append(
            {"rel_path": rel, "kind": "lfs", "url": url, "bytes": len(data), "sha256": sha256_bytes(data)}
        )
        print(f"[ OK ] {rel} ({len(data):,} B)")

    manifest = {
        "schema_version": "1.0.0",
        "kaphtor_commit_sha": KAPHTOR_SHA,
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "firewall_note": "lexicon.json, translations.json, and onomasticon.json intentionally excluded.",
        "file_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
        "files": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH} ({len(entries)} files, {manifest['total_bytes']/1e6:.2f} MB)")


def run_verify() -> None:
    assert MANIFEST_PATH.is_file(), f"Missing {MANIFEST_PATH}"
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for e in manifest["files"]:
        p = VENDOR / e["rel_path"]
        assert p.is_file(), f"Missing {p}"
        assert p.stat().st_size == e["bytes"], f"Size mismatch {e['rel_path']}"
        assert sha256_file(p) == e["sha256"], f"SHA-256 mismatch {e['rel_path']}"
        if e["kind"] == "lfs":
            head = p.read_bytes()[:64]
            assert not head.startswith(b"version https://git-lfs.github.com"), f"LFS stub: {e['rel_path']}"
    print(f"VENDOR_VERIFIED ({len(manifest['files'])} files, {manifest['total_bytes']/1e6:.2f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        run_verify()
    else:
        run_pin()
        run_verify()


if __name__ == "__main__":
    main()
