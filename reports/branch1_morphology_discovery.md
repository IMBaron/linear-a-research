# Branch 1B Discovery Report — Edge-Intact Morphological Alternations

- **Created (UTC):** `2026-12-03T08:04:29Z`
- **Split:** `stratified_70_30` — **DISCOVERY ONLY** (`1324` faces, **0 held-out touched**)
- **Edge-intact filter (Trap #1):** SigLA `957` raw → `595` edge-intact tokens (`452` types across `188` objects); `lineara` `335` raw → `156` clean tokens (`136` types across `98` objects).

## Top Candidates — `sigla` Layer (Sorted by Drop-Top Object-Clustered `p_perm`)

| Rule | Outcome | Hits/Rule (Rate vs Base) | Obj-Perm `p` | Drop-Top `p` | Top Word (freq) | Proj 30% Floor | Replicates in `lineara`? |
|---|---|---|---:|---:|---|---:|---|
| `final:-SE` | `site_ZA` | 10/16 (0.62 vs 0.15) | `0.0001` | `0.0002` | `DU-RE-ZA-SE` (2) | `1.2e-06` | `False` |
| `init:I-` | `site_ZA` | 11/29 (0.38 vs 0.15) | `0.0003` | `0.0004` | `I-RA2` (5) | `3.2e-11` | `False` |
| `final:-RA2` | `supp_nodule` | 5/20 (0.25 vs 0.03) | `0.020698` | `0.0006` | `SA-RA2` (10) | `2.3e-14` | `False` |
| `init:DA-` | `site_HT` | 33/37 (0.89 vs 0.63) | `0.0002` | `0.0014` | `DA-KA` (5) | `4.3e-04` | `False` |
| `final:-KA` | `supp_roundel` | 6/20 (0.30 vs 0.04) | `0.010799` | `0.0024` | `DA-KA` (5) | `9.2e-16` | `False` |
| `init:SA-` | `site_HT` | 26/29 (0.90 vs 0.63) | `0.0002` | `0.006999` | `SA-RA2` (10) | `3.2e-03` | `False` |
| `final:-SI` | `site_KH` | 6/17 (0.35 vs 0.08) | `0.017398` | `0.008798` | `U-AB34-SI` (2) | `9.1e-09` | `False` |
| `final:-KA` | `supp_nodule` | 9/20 (0.45 vs 0.03) | `0.0001` | `0.010598` | `DA-KA` (5) | `2.3e-14` | `False` |
| `final:-RO` | `supp_tablet` | 46/46 (1.00 vs 0.90) | `0.0001` | `0.010798` | `KU-RO` (24) | `9.7e-02` | `False` |
| `final:-RA2` | `site_HT` | 19/20 (0.95 vs 0.63) | `0.0003` | `0.025195` | `SA-RA2` (10) | `1.4e-02` | `False` |
| `final:-RO` | `site_HT` | 41/46 (0.89 vs 0.63) | `0.001` | `0.029394` | `KU-RO` (24) | `5.6e-05` | `False` |
| `final:-E` | `site_ZA` | 4/6 (0.67 vs 0.15) | `0.0033` | `0.036193` | `QE-SI-AB79-E` (2) | `3.3e-03` | `False` |
| `init:KU-` | `site_HT` | 46/56 (0.82 vs 0.63) | `0.002` | `0.045991` | `KU-RO` (24) | `6.9e-06` | `False` |
| `init:A-` | `slot_doc_initial` | 30/59 (0.51 vs 0.31) | `0.0021` | `0.04979` | `A-DU` (8) | `1.3e-14` | `False` |
| `final:-NI` | `logo_ag_commodity` | 9/9 (1.00 vs 0.45) | `0.108689` | `0.104379` | `AB56-NI` (2) | `4.0e-02` | `False` |

## Top Candidates — `lineara` Layer

| Rule | Outcome | Hits/Rule (Rate vs Base) | Obj-Perm `p` | Drop-Top `p` | Top Word (freq) | Proj 30% Floor | Replicates in `sigla`? |
|---|---|---|---:|---:|---|---:|---|
| `init:I-` | `supp_stone_vessel` | 8/10 (0.80 vs 0.37) | `0.011299` | `0.030394` | `I-PI-NA-MA` (2) | `1.7e-02` | `False` |

## Edge-Intact Stem-Containment Summary (`sigla` discovery)
- Total pairs: `50` (`prefix=20`, `suffix=30`)
- Top prefixes: `[('A', 5), ('I', 2), ('SI', 2), ('A312', 1), ('AB56', 1), ('DA', 1), ('DI', 1), ('KA', 1), ('KU', 1), ('MA', 1)]`
- Top suffixes: `[('RO', 3), ('RE', 3), ('TI', 3), ('NE', 3), ('JA', 2), ('E', 2), ('QE', 2), ('WI', 1), ('KU', 1), ('U', 1)]`

> **Novelty warning:** Stone-vessel `A-`/`JA-` and libation-formula patterns are already well known in the literature (e.g., Davis 2014). Any candidate shortlisted for freezing must be checked for novelty before unlocking `held_out`.
