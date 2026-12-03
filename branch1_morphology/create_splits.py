"""Create and SHA-256 seal object-grouped discovery / held-out splits for Branch 1.

Anti-leakage rules:
  - Groups all faces by parent_object so multi-face tablets never split across discovery & held-out.
  - Prints ONLY high-level object/face counts (never inspects held-out words or contexts).
  - Writes data/splits/branch1_splits.json and data/splits/branch1_splits.sha256.

Usage:
  python branch1_morphology/create_splits.py
  python branch1_morphology/create_splits.py --verify
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
SPLIT_PATH = ROOT / "data" / "splits" / "branch1_splits.json"
SEAL_PATH = ROOT / "data" / "splits" / "branch1_splits.sha256"

SPLIT_SALT = "v3r1t4s_la_split_20261203"


def norm_site(site: str | None) -> str:
    if not site:
        return "UNKNOWN"
    return " ".join(str(site).strip().split()).upper()


def is_kh_or_za(site: str, doc_ids: list[str]) -> bool:
    s = site.upper()
    if "KHANIA" in s or "CHANIA" in s or "ZAKRO" in s:
        return True
    for d in doc_ids:
        if d.startswith("KH ") or d.startswith("ZA "):
            return True
    return False


def build_splits() -> dict:
    corpus = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    # Group face IDs by parent_object
    objects: dict[str, dict] = {}
    for fid, rec in sorted(corpus.items()):
        pobj = rec.get("parent_object") or fid
        site = norm_site(rec.get("site"))
        entry = objects.setdefault(
            pobj,
            {
                "parent_object": pobj,
                "site": site,
                "face_ids": [],
                "has_words": False,
                "word_sources": set(),
            },
        )
        entry["face_ids"].append(fid)
        if rec.get("words"):
            entry["has_words"] = True
            ws = rec.get("word_source")
            if ws:
                entry["word_sources"].add(ws)

    # 1. Stratified 70/30 split by site (separately stratifying word-bearing vs non-word-bearing
    #    within each site so both word-bearing and total objects hit ~30% held-out cleanly).
    by_stratum: dict[tuple[str, bool], list[str]] = collections.defaultdict(list)
    for pobj, info in objects.items():
        by_stratum[(info["site"], info["has_words"])].append(pobj)

    s70_disc_objs: list[str] = []
    s70_held_objs: list[str] = []

    # Accumulate fractional remainder deterministically so total held-out hits 30% cleanly
    rem_words = 0.0
    rem_nowords = 0.0
    for (site, has_words) in sorted(by_stratum.keys()):
        plist = by_stratum[(site, has_words)]
        plist.sort(key=lambda po: hashlib.sha256(f"{SPLIT_SALT}|{po}".encode("utf-8")).hexdigest())
        exact = 0.30 * len(plist)
        if has_words:
            rem_words += exact
            n_held = int(rem_words + 1e-9)
            rem_words -= n_held
        else:
            rem_nowords += exact
            n_held = int(rem_nowords + 1e-9)
            rem_nowords -= n_held
        n_held = min(len(plist), max(0, n_held))
        s70_held_objs.extend(plist[:n_held])
        s70_disc_objs.extend(plist[n_held:])

    # 2. Whole-site holdout: all Khania + Zakros objects
    khza_disc_objs: list[str] = []
    khza_held_objs: list[str] = []
    for pobj, info in sorted(objects.items()):
        if is_kh_or_za(info["site"], info["face_ids"]):
            khza_held_objs.append(pobj)
        else:
            khza_disc_objs.append(pobj)

    def expand_faces(obj_list: list[str]) -> list[str]:
        out = []
        for po in sorted(obj_list):
            out.extend(sorted(objects[po]["face_ids"]))
        return out

    def summarize(disc_objs: list[str], held_objs: list[str]) -> dict:
        def side_stats(olist: list[str]) -> dict:
            faces = expand_faces(olist)
            wb_objs = sum(1 for po in olist if objects[po]["has_words"])
            wb_sigla = sum(1 for f in faces if corpus[f].get("words") and corpus[f].get("word_source") == "sigla")
            wb_lineara = sum(1 for f in faces if corpus[f].get("words") and corpus[f].get("word_source") == "lineara")
            return {
                "objects": len(olist),
                "word_bearing_objects": wb_objs,
                "faces": len(faces),
                "word_bearing_faces_sigla": wb_sigla,
                "word_bearing_faces_lineara": wb_lineara,
            }
        return {"discovery": side_stats(disc_objs), "held_out": side_stats(held_objs)}

    payload = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_corpus": "data/pinned/navarre_corpus.json",
        "split_salt": SPLIT_SALT,
        "splits": {
            "stratified_70_30": {
                "discovery_objects": sorted(s70_disc_objs),
                "held_out_objects": sorted(s70_held_objs),
                "discovery_faces": expand_faces(s70_disc_objs),
                "held_out_faces": expand_faces(s70_held_objs),
                "summary": summarize(s70_disc_objs, s70_held_objs),
            },
            "site_holdout_kh_za": {
                "discovery_objects": sorted(khza_disc_objs),
                "held_out_objects": sorted(khza_held_objs),
                "discovery_faces": expand_faces(khza_disc_objs),
                "held_out_faces": expand_faces(khza_held_objs),
                "summary": summarize(khza_disc_objs, khza_held_objs),
            },
        },
    }
    return payload


def verify_splits() -> None:
    assert SPLIT_PATH.is_file(), f"Missing {SPLIT_PATH}"
    assert SEAL_PATH.is_file(), f"Missing {SEAL_PATH}"
    raw = SPLIT_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    sealed = SEAL_PATH.read_text(encoding="utf-8").strip().split()[0]
    assert digest == sealed, f"Seal mismatch: {digest} != {sealed}"

    corpus = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    all_faces = set(corpus.keys())
    data = json.loads(raw.decode("utf-8"))

    for name, sp in data["splits"].items():
        do, ho = set(sp["discovery_objects"]), set(sp["held_out_objects"])
        df, hf = set(sp["discovery_faces"]), set(sp["held_out_faces"])
        assert len(do & ho) == 0, f"{name}: parent_object overlap!"
        assert len(df & hf) == 0, f"{name}: face overlap!"
        assert (df | hf) == all_faces, f"{name}: missing faces ({len(all_faces) - len(df | hf)})"
        # Verify every face's parent_object matches its assigned side
        for f in df:
            po = corpus[f].get("parent_object") or f
            assert po in do, f"{name}: face {f} parent {po} not in discovery_objects"
        for f in hf:
            po = corpus[f].get("parent_object") or f
            assert po in ho, f"{name}: face {f} parent {po} not in held_out_objects"
        print(f"[OK] {name}: {json.dumps(sp['summary'])}")

    print(f"SEAL_VERIFIED sha256={digest}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        verify_splits()
        return

    SPLIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = build_splits()
    raw = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    SPLIT_PATH.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    SEAL_PATH.write_text(f"{digest}  branch1_splits.json\n", encoding="utf-8")
    verify_splits()


if __name__ == "__main__":
    main()
