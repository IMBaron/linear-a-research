# Linear A Research — V3R1T4S Branches 1 & 2

Self-contained, reproducible, checkpoint-resumable research workspace for two active V3R1T4S Linear A tracks:

- **Branch 1 (`branch1_morphology/`):** [`linear-a-morphology-heldout`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-morphology-heldout.md)
  - **1A (`p2`):** Onomastic cross-prediction (Linear A sign-groups shared with Knossos Linear B personal names/toponyms vs. personnel logograms `VIR`/`MUL`).
  - **1B (`p1` / Full Win):** Edge-intact morphological alternation discovery on sealed discovery/held-out splits.
- **Branch 2 (`branch2_kuro/`):** [`linear-a-kuro-arithmetic`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-kuro-arithmetic.md)
  - **2A:** Multi-source `KU-RO` / `PO-TO-KU-RO` pre-registration & Corazza et al. (2021) baseline.
  - **2B (`p1`):** Cross-edition transcription discrepancy audit (`lineara.xyz` vs. `Navarre-AI` vs. `SigLA` vs. `Kaphtor`).
  - **2C (`p2` / `p3` / Full Win):** `H/A` arithmetic discriminant & exact-rational LOTO solver.

## Strict Anti-Leakage Rules
1. **No semantic leakage:** Kaphtor's `lexicon.json`, `translations.json`, and `onomasticon.json` are **never** downloaded or read.
2. **Sealed held-out split:** `data/splits/branch1_splits.json` groups all faces by `parent_object` and seals `held_out` before any Branch 1 analysis. Discovery scripts enforce `assert doc_id in discovery_ids` and never read, print, or score `held_out`.
3. **Edge-intactness & p-value floors:** All Branch 1 candidates check physical edges against `unicode_text` lacunae (`U+1076B..U+1076F`) and `sigla_db.json` neighbor flags, and compute minimum attainable p-value floors before freezing hypotheses.

## Directory Map
- `STATUS.md` — Human-readable live progress dashboard (check this first after any pause!)
- `CHECKPOINT.json` — Machine-readable checkpoint state
- `data/pinned/` — Immutable upstream snapshots + `MANIFEST.json` (commit SHAs, URLs, SHA-256)
- `data/splits/` — Sealed Branch 1 object-grouped splits + SHA-256 seal
- `scripts/` — `pin_data.py`, `parse_lineara_js.py`, `update_checkpoint.py`
- `branch1_morphology/` — Branch 1 split, Knossos LB extraction, and discovery scripts
- `branch2_kuro/` — Branch 2 KU-RO extraction, `p1` audit, and `p2`/`p3` solver scripts
- `reports/` — Markdown and JSON reports for every completed stage

## Resuming After a Pause
1. Open `STATUS.md` (or inspect `CHECKPOINT.json`) to see completed milestones, verified hashes, and `next_command`.
2. Run `python scripts/pin_data.py --verify` to confirm pinned data integrity.
3. Continue from `next_command`.
