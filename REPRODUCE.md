# Reproducibility Guide (`REPRODUCE.md`)

All computational experiments across **Branches 1–16** of this Linear A research repository are implemented in **pure Python 3.13 standard library** (zero third-party packages required: no `numpy`, `scipy`, `pandas`, `sklearn`, or `networkx`), with deterministic master seed `SEED = 20261203`.

---

## 1. Quick Setup & Verification

On a fresh clone, first fetch the SHA-256-pinned upstream corpora and vendored `kaphtor` evaluation suite (which are gitignored to keep the repository lightweight):

```bash
python scripts/pin_data.py
python branch3_kaphtor_audit/pin_kaphtor_suite.py
```

Then verify every pinned data file's SHA-256 checksum, every cryptographic prediction freeze seal, the zero-semantic-leakage firewall, and the structural validity of all `24` machine-readable JSON reports:

```bash
python run_all.py --verify-only
```

Expected output: `OVERALL VERIFICATION: PASS` (exit code `0`).

---

## 2. Re-Running Selected Branches or the Full Pipeline

```bash
# Re-run the Fable hardening, 4-source concordance/CV-grid, qualification curve, and master test ledger:
python run_all.py --branches 14,15,16,ledger

# Re-run the full pipeline (Branches 1-16 + Master Test Ledger):
python run_all.py --run-all
```

> **Note on Gitignored Binary Media:** High-resolution GORILA Vol. 1 plates (Branch 9) and SigLA reference sign PNGs (Branch 11) are excluded from git to keep the repository lightweight. Running `python branch9_gorila_autopsy/fetch_plates.py` and `python branch11_clean_paleography/clean_paleography.py` re-fetches them directly from CEFAEL (`cefael.efa.gr`) and SigLA (`sigla.phis.me`) and verifies them against their committed manifests (`SIGN_MANIFEST.json`, `reports/branch9_gorila_autopsy.json`).

---

## 3. Pinned Upstream Corpora & SHA-256 Manifests

All external data are pinned to exact git commits and verified via `data/pinned/MANIFEST.json` and `data/pinned/aegean_scripts/AEGEAN_MANIFEST.json`:

| Upstream Source | Pinned Commit SHA | Notes |
|---|---|---|
| `Navarre-AI/linear-a` | `f787aebaefc328be5ae04bc4f53a538a5e7530b4` | Dec 1, 2026 `master` HEAD (`1,884` faces; supersedes the 2026-10-15 snapshot). |
| `mwenge/lineara.xyz` | `9c81beba669a4ffec3f5b29d4e7748d02c060eff` | `1,711` valid records + `1` duplicate (`KH101`) + `9` JS syntax errors; `imagemaps.js` (`3,530` plates). |
| `plasma-ai/kaphtor` | `4bab6316c2955a9bab967d970425eaf7aa7e5aa0` | Dec 3, 2026 untagged post-`v1.3.1` commit (`corpus.json`, `sigla_db.json`, `linear_b_tokens.jsonl`, CHIC & CM files, plus vendored `models/language-id-kernel/`). Verified unchanged (0 `.py` diffs in `language-id-kernel/`) through release `v1.4.0` (`2ab2a62e`, Dec 6, 2026). |

---

## 4. Integrity Firewalls & Cryptographic Seals

1. **Zero Semantic Leakage Firewall:** `kaphtor`'s `lexicon.json`, `translations.json`, and `onomasticon.json` are excluded from the repository and never read by any script. `run_all.py --verify-only` asserts zero forbidden files exist anywhere in the tree.
2. **Branch 1B Pre-Registered Held-Out Seals (Spent 30% Split):**
   - `branch1_morphology/FROZEN_HYPOTHESES.json` SHA-256: `4ada8e72ef5d71da9f69d85374d112beaa24e9c7b75640ca047095916aa742be`
   - `data/splits/branch1_splits.json` SHA-256: `73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5`
3. **Branch 16 Prospective Unseen-Text Seal (Blind to `KN Zg 58` / Kanta et al. 2025):**
   - `branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json` SHA-256: `07f0c1ef1b8215b9246856839c8513dad5ef31e66262c12bb91a8f5babe2ffbd`
