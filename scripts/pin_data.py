"""Download and SHA-256 verify all 14 pinned upstream datasets.

Usage:
  python scripts/pin_data.py           # download missing/unmatched files and write MANIFEST.json
  python scripts/pin_data.py --verify  # verify all files against MANIFEST.json and sanity counts
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_DIR = ROOT / "data" / "pinned"
MANIFEST_PATH = PINNED_DIR / "MANIFEST.json"

NAVARRE_SHA = "f787aebaefc328be5ae04bc4f53a538a5e7530b4"
MWENGE_SHA = "9c81beba669a4ffec3f5b29d4e7748d02c060eff"
KAPHTOR_SHA = "4bab6316c2955a9bab967d970425eaf7aa7e5aa0"

TARGETS = [
    # Navarre-AI/linear-a (master, 2026-12-01)
    {
        "name": "navarre_corpus.json",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/linear_a/data/corpus.json",
        "lfs": False,
        "min_bytes": 500_000,
    },
    {
        "name": "navarre_corrections.json",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/linear_a/data/corrections.json",
        "lfs": False,
        "min_bytes": 10_000,
    },
    {
        "name": "navarre_ERRATA.md",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/ERRATA.md",
        "lfs": False,
        "min_bytes": 1_000,
    },
    {
        "name": "navarre_physical_objects.json",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/linear_a/data/sources/intermediate/physical_objects.json",
        "lfs": False,
        "min_bytes": 100_000,
    },
    {
        "name": "navarre_signs.json",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/linear_a/data/signs.json",
        "lfs": False,
        "min_bytes": 100_000,
    },
    {
        "name": "navarre_contested.json",
        "repo": "Navarre-AI/linear-a",
        "branch": "master",
        "sha": NAVARRE_SHA,
        "url": f"https://raw.githubusercontent.com/Navarre-AI/linear-a/{NAVARRE_SHA}/contested.json",
        "lfs": False,
        "min_bytes": 500_000,
    },
    # mwenge/lineara.xyz (master, 2026-09-28)
    {
        "name": "lineara_inscriptions.js",
        "repo": "mwenge/lineara.xyz",
        "branch": "master",
        "sha": MWENGE_SHA,
        "url": f"https://raw.githubusercontent.com/mwenge/lineara.xyz/{MWENGE_SHA}/LinearAInscriptions.js",
        "lfs": False,
        "min_bytes": 1_000_000,
    },
    {
        "name": "lineara_imagemaps.js",
        "repo": "mwenge/lineara.xyz",
        "branch": "master",
        "sha": MWENGE_SHA,
        "url": f"https://raw.githubusercontent.com/mwenge/lineara.xyz/{MWENGE_SHA}/imagemaps.js",
        "lfs": False,
        "min_bytes": 500_000,
    },
    {
        "name": "lineara_words_in_linearb.js",
        "repo": "mwenge/lineara.xyz",
        "branch": "master",
        "sha": MWENGE_SHA,
        "url": f"https://raw.githubusercontent.com/mwenge/lineara.xyz/{MWENGE_SHA}/words_in_linearb.js",
        "lfs": False,
        "min_bytes": 20_000,
    },
    # plasma-ai/kaphtor (main, 2026-12-02) - LFS media URLs for corpus, sigla_db, linear_b_tokens
    {
        "name": "kaphtor_corpus.json",
        "repo": "plasma-ai/kaphtor",
        "branch": "main",
        "sha": KAPHTOR_SHA,
        "url": f"https://media.githubusercontent.com/media/plasma-ai/kaphtor/{KAPHTOR_SHA}/data/linear-a/corpus.json",
        "lfs": True,
        "min_bytes": 1_000_000,
    },
    {
        "name": "kaphtor_sigla_db.json",
        "repo": "plasma-ai/kaphtor",
        "branch": "main",
        "sha": KAPHTOR_SHA,
        "url": f"https://media.githubusercontent.com/media/plasma-ai/kaphtor/{KAPHTOR_SHA}/data/linear-a/sigla_db.json",
        "lfs": True,
        "min_bytes": 100_000,
    },
    {
        "name": "kaphtor_linear_b_tokens.jsonl",
        "repo": "plasma-ai/kaphtor",
        "branch": "main",
        "sha": KAPHTOR_SHA,
        "url": f"https://media.githubusercontent.com/media/plasma-ai/kaphtor/{KAPHTOR_SHA}/data/share-alike/linear-b/linear_b_tokens.jsonl",
        "lfs": True,
        "min_bytes": 500_000,
    },
    {
        "name": "kaphtor_linear_b_sign_map.json",
        "repo": "plasma-ai/kaphtor",
        "branch": "main",
        "sha": KAPHTOR_SHA,
        "url": f"https://raw.githubusercontent.com/plasma-ai/kaphtor/{KAPHTOR_SHA}/data/linear-a/linear-b-sign-map.json",
        "lfs": False,
        "min_bytes": 100_000,
    },
    {
        "name": "kaphtor_sigla_sign_map.json",
        "repo": "plasma-ai/kaphtor",
        "branch": "main",
        "sha": KAPHTOR_SHA,
        "url": f"https://raw.githubusercontent.com/plasma-ai/kaphtor/{KAPHTOR_SHA}/data/linear-a/sigla-sign-map.json",
        "lfs": False,
        "min_bytes": 100_000,
    },
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "linear-a-research/1.0"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def check_not_lfs_stub(name: str, data: bytes, min_bytes: int) -> None:
    if data.startswith(b"version https://git-lfs.github.com"):
        raise RuntimeError(f"LFS pointer stub returned for {name}!")
    if len(data) < min_bytes:
        raise RuntimeError(f"File {name} too small ({len(data)} < {min_bytes} bytes)")


def run_download() -> None:
    PINNED_DIR.mkdir(parents=True, exist_ok=True)
    existing = {}
    if MANIFEST_PATH.is_file():
        m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        existing = {f["name"]: f for f in m.get("files", [])}

    entries = []
    for t in TARGETS:
        dest = PINNED_DIR / t["name"]
        prev = existing.get(t["name"])
        if dest.is_file() and prev and prev.get("url") == t["url"] and sha256_file(dest) == prev.get("sha256"):
            data = dest.read_bytes()
            check_not_lfs_stub(t["name"], data, t["min_bytes"])
            print(f"[SKIP] {t['name']} ({len(data):,} bytes, verified)")
            entries.append(prev)
            continue

        print(f"[GET ] {t['name']} <- {t['url']}")
        data = download(t["url"])
        check_not_lfs_stub(t["name"], data, t["min_bytes"])
        dest.write_bytes(data)
        digest = sha256_bytes(data)
        print(f"[ OK ] {t['name']} ({len(data):,} bytes, sha256={digest[:16]}...)")
        entries.append(
            {
                "name": t["name"],
                "repo": t["repo"],
                "branch": t["branch"],
                "commit_sha": t["sha"],
                "url": t["url"],
                "lfs": t["lfs"],
                "bytes": len(data),
                "sha256": digest,
            }
        )

    manifest = {
        "schema_version": "1.0.0",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "firewall_note": "kaphtor lexicon.json, translations.json, and onomasticon.json are intentionally excluded.",
        "files": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH} ({len(entries)} files)")


def run_verify() -> None:
    if not MANIFEST_PATH.is_file():
        raise SystemExit(f"Missing {MANIFEST_PATH}")
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_name = {f["name"]: f for f in manifest["files"]}
    assert len(by_name) == len(TARGETS), f"Expected {len(TARGETS)} files, found {len(by_name)}"

    for t in TARGETS:
        dest = PINNED_DIR / t["name"]
        assert dest.is_file(), f"Missing {dest}"
        data = dest.read_bytes()
        check_not_lfs_stub(t["name"], data, t["min_bytes"])
        digest = sha256_bytes(data)
        exp = by_name[t["name"]]["sha256"]
        assert digest == exp, f"SHA-256 mismatch for {t['name']}: {digest} != {exp}"

    # Sanity-check record counts
    nav = json.loads((PINNED_DIR / "navarre_corpus.json").read_text(encoding="utf-8"))
    kap = json.loads((PINNED_DIR / "kaphtor_corpus.json").read_text(encoding="utf-8"))
    sig = json.loads((PINNED_DIR / "kaphtor_sigla_db.json").read_text(encoding="utf-8"))
    lbt_lines = (PINNED_DIR / "kaphtor_linear_b_tokens.jsonl").read_text(encoding="utf-8").splitlines()
    kn_lines = sum(1 for l in lbt_lines if '"KN ' in l)

    sig_docs = sig.get("documents", sig)
    sig_pos = sum(len(d.get("positions", [])) for d in sig_docs.values())

    print(f"navarre_corpus.json        : {len(nav)} records")
    print(f"kaphtor_corpus.json        : {len(kap)} records")
    print(f"kaphtor_sigla_db.json      : {len(sig_docs)} docs, {sig_pos} positions")
    print(f"kaphtor_linear_b_tokens    : {len(lbt_lines)} lines ({kn_lines} KN lines)")

    assert len(nav) == 1884, f"Unexpected navarre count: {len(nav)}"
    assert len(kap) == 1719, f"Unexpected kaphtor count: {len(kap)}"
    assert len(sig_docs) == 802, f"Unexpected sigla_db doc count: {len(sig_docs)}"
    assert sig_pos == 5144, f"Unexpected sigla_db position count: {sig_pos}"
    assert len(lbt_lines) == 13254 and kn_lines == 6147, f"Unexpected LB counts: {len(lbt_lines)}, {kn_lines}"
    print("ALL_VERIFIED")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        run_verify()
    else:
        run_download()
        run_verify()


if __name__ == "__main__":
    main()
