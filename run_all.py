#!/usr/bin/env python3
"""One-command reproducibility & verification harness for Linear A Research (Branches 1-16).

Pure Python 3.13 stdlib ONLY (zero third-party dependencies).
Deterministic master seed across all branches: 20261203.

Usage:
  python run_all.py --verify-only          # Verify SHA-256 manifests, firewall, seals & report JSONs
  python run_all.py --branches 14,15,16    # Re-run selected branches
  python run_all.py --run-all              # Re-run full reproducible pipeline (Branches 1-16 + ledger)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent

BRANCH_PIPELINE: list[tuple[str, list[str]]] = [
    ("1", [
        "branch1_morphology/create_splits.py",
        "branch1_morphology/discover_morphology.py",
        "branch1_morphology/discover_onomastics_p2.py",
        "branch1_morphology/eval_heldout.py",
    ]),
    ("2", [
        "branch2_kuro/extract_kuro_v2.py",
        "branch2_kuro/audit_and_solve_v2.py",
    ]),
    ("3", [
        "branch3_kaphtor_audit/audit_tests_djk.py",
        "branch3_kaphtor_audit/audit_test_i.py",
    ]),
    ("4", [
        "branch4_structural/distributional_roles.py",
        "branch4_structural/slot_grammar.py",
        "branch4_structural/cross_script_alignment.py",
    ]),
    ("5", ["branch5_admin_network/admin_network.py"]),
    ("6", ["branch6_ligatures/ligature_acrophony.py"]),
    ("7", ["branch7_test_i_diagnostic/diagnose_test_i.py"]),
    ("8", ["branch8_ch_la_alignment/ch_la_loocv.py"]),
    ("9", ["branch9_gorila_autopsy/fetch_plates.py"]),
    ("10", ["branch10_morph_segmentation/morph_segmentation.py"]),
    ("11", ["branch11_clean_paleography/clean_paleography.py"]),
    ("12", ["branch12_roundels_and_ratios/roundels_and_ratios.py"]),
    ("13", ["branch13_votive_and_archanes/votive_and_archanes.py"]),
    ("14", ["branch14_fable_hardening/fable_hardening.py"]),
    ("15", ["branch15_concordance_and_grid/concordance_and_grid.py"]),
    ("16", [
        "branch16_qualification_and_prospective/qualification_and_prospective.py",
        "branch16_qualification_and_prospective/freeze_prospective_predictions.py",
    ]),
    ("ledger", ["branch14_fable_hardening/build_master_ledger.py"]),
]

CRYPTO_SEALS: list[tuple[str, str]] = [
    ("branch1_morphology/FROZEN_HYPOTHESES.json", "4ada8e72ef5d71da9f69d85374d112beaa24e9c7b75640ca047095916aa742be"),
    ("data/splits/branch1_splits.json", "73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5"),
    ("branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json", "07f0c1ef1b8215b9246856839c8513dad5ef31e66262c12bb91a8f5babe2ffbd"),
]

FORBIDDEN_FILENAMES = {"lexicon.json", "translations.json", "onomasticon.json"}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifests() -> tuple[int, int]:
    passed = 0
    failed = 0
    manifests = [
        (ROOT / "data/pinned/MANIFEST.json", ROOT / "data/pinned"),
        (ROOT / "data/pinned/aegean_scripts/AEGEAN_MANIFEST.json", ROOT / "data/pinned/aegean_scripts"),
    ]
    for mpath, base_dir in manifests:
        data = json.loads(mpath.read_text(encoding="utf-8"))
        for entry in data.get("files", []):
            fpath = base_dir / entry["name"]
            if not fpath.exists():
                print(f"[FAIL] Missing pinned file: {fpath.relative_to(ROOT)}")
                failed += 1
                continue
            got = sha256_file(fpath)
            if got != entry["sha256"]:
                print(f"[FAIL] SHA-256 mismatch on {fpath.relative_to(ROOT)}: got {got[:12]}, expected {entry['sha256'][:12]}")
                failed += 1
            else:
                passed += 1
    return passed, failed


def verify_seals() -> tuple[int, int]:
    passed = 0
    failed = 0
    for rel, expected in CRYPTO_SEALS:
        p = ROOT / rel
        if not p.exists():
            print(f"[FAIL] Missing cryptographic seal file: {rel}")
            failed += 1
            continue
        got = sha256_file(p)
        if got != expected:
            print(f"[FAIL] Seal mismatch on {rel}: got {got[:12]}, expected {expected[:12]}")
            failed += 1
        else:
            passed += 1
    return passed, failed


def verify_firewall() -> tuple[int, int]:
    violations = []
    for p in ROOT.rglob("*"):
        if p.is_file() and p.name.lower() in FORBIDDEN_FILENAMES:
            violations.append(str(p.relative_to(ROOT)))
    if violations:
        print(f"[FAIL] Semantic leakage firewall violated: {violations}")
        return 0, len(violations)
    return 1, 0


def verify_reports() -> tuple[int, int]:
    passed = 0
    failed = 0
    for p in sorted((ROOT / "reports").glob("*.json")):
        try:
            json.loads(p.read_text(encoding="utf-8"))
            passed += 1
        except Exception as e:
            print(f"[FAIL] Invalid JSON in {p.relative_to(ROOT)}: {e}")
            failed += 1
    return passed, failed


def run_verify() -> int:
    print("=== Linear A Research Verification Harness ===")
    mp, mf = verify_manifests()
    print(f"Pinned Data Manifests: {mp} verified, {mf} failed")
    sp, sf = verify_seals()
    print(f"Cryptographic Seals:   {sp} verified, {sf} failed")
    fp, ff = verify_firewall()
    print(f"Zero-Leakage Firewall: {'PASS (0 forbidden files)' if ff == 0 else f'FAIL ({ff} violations)'}")
    rp, rf = verify_reports()
    print(f"Report JSON Integrity: {rp} valid JSON reports, {rf} failed")
    total_fail = mf + sf + ff + rf
    if total_fail == 0:
        print("OVERALL VERIFICATION: PASS")
        return 0
    print(f"OVERALL VERIFICATION: FAIL ({total_fail} errors)")
    return 1


def run_branches(selected: set[str] | None) -> int:
    t0 = time.time()
    for b_id, scripts in BRANCH_PIPELINE:
        if selected is not None and b_id not in selected:
            continue
        print(f"\n--- Running Branch {b_id} ---")
        for rel in scripts:
            script_path = ROOT / rel
            if not script_path.exists():
                print(f"[SKIP] Not found: {rel}")
                continue
            print(f"  -> {rel}")
            res = subprocess.run([sys.executable, str(script_path)], cwd=str(ROOT))
            if res.returncode != 0:
                print(f"[ERROR] {rel} exited with code {res.returncode}")
                return res.returncode
    print(f"\nPipeline complete in {time.time() - t0:.1f}s.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify or re-run Linear A Research (Branches 1-16).")
    parser.add_argument("--verify-only", action="store_true", help="Verify SHA-256 manifests, seals, firewall, and reports.")
    parser.add_argument("--run-all", action="store_true", help="Re-run all branches 1-16 and master ledger.")
    parser.add_argument("--branches", type=str, default="", help="Comma-separated branch IDs to run (e.g. 14,15,16,ledger).")
    args = parser.parse_args()

    if args.run_all:
        rc = run_verify()
        if rc != 0:
            return rc
        return run_branches(None)
    if args.branches:
        sel = {b.strip() for b in args.branches.split(",") if b.strip()}
        return run_branches(sel)
    return run_verify()


if __name__ == "__main__":
    raise SystemExit(main())
