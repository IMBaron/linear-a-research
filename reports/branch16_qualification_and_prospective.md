# Branch 16 — Language-ID Qualification Curve, Prospective Freeze Baseline & Structural Micro-Checks

- **Generated:** `2026-12-06T21:34:47Z` | **Runtime:** `83.15s` | **Seed:** `20261203` | **Pure Python 3.13 stdlib** | **Zero semantic leakage** | **Strict Prospective Blindness Firewall**

## 1. Task 16.1 — General Language-ID Qualification Curve (Test I `omission` & `plene`)

- **Benchmark:** `1` replicate at `N=447` (`n_perm=250` consonant-series permutations) = `3.89 ms`; full sweep (`7` sample sizes × `R=20` replicates × `14` language/null conditions + broken-edge stress test) completed in **`16.43s`**.
- **Linear A Position on Curve (`N = 447` strict edge-intact types):** `omission` → winner `semitic` (`M_sem=+29.92`, `p_M=0.00797`); `plene` → winner `latin` (`M_sem=-0.12`, `p_M=0.47012`).
- **Empirical Linear A Damage Rate (`kaphtor_sigla_db.json`):** `686` valid CV words; `0` internally uncertain/erased + `75` edge-broken (`10.9%` overall non-intact; `10.9%` edge-broken among internally clean words).

### Qualification Curve (`omission` mode)

```text
Qualification Curve (omission mode): True Family Recall vs. Gibberish FP Rate
N_types | LB-Full | LB-Name | Cl.Grk  | Hebrew  | Latin   | Gibb-FP | Net(LB-F) | Net(Heb)
--------+---------+---------+---------+---------+---------+---------+-----------+---------
    100 |  10.0%  |   5.0%  |  20.0%  |   5.0%  |  15.0%  |  50.0%  |   -40.0%  |  -45.0%
    200 |  15.0%  |  10.0%  |  75.0%  |  65.0%  |  55.0%  |  55.0%  |   -40.0%  |  +10.0%
    300 |  40.0%  |   5.0%  |  95.0%  |  85.0%  |  95.0%  |  55.0%  |   -15.0%  |  +30.0%
    447 |  45.0%  |  10.0%  | 100.0%  |  90.0%  | 100.0%  |  70.0%  |   -25.0%  |  +20.0% <-- LA (447)
    800 |  65.0%  |    NA   | 100.0%  | 100.0%  | 100.0%  |  75.0%  |   -10.0%  |  +25.0%
   1200 |  60.0%  |    NA   | 100.0%  | 100.0%  | 100.0%  |  85.0%  |   -25.0%  |  +15.0%
   2000 |  90.0%  |    NA   | 100.0%  | 100.0%  | 100.0%  |  75.0%  |   +15.0%  |  +25.0%
```

| `N_types` | LB Full Recall | LB Name-Heavy Recall | Classical Greek Recall | Hebrew Recall | Latin Recall | `S1` FP (Any / Sem) | `S2` FP (Any / Sem) | Net Margin (LB Full) | Net Margin (Hebrew) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 10.0% | 5.0% | 20.0% | 5.0% | 15.0% | 25% / 5% | 50% / 15% | **-40.0%** | **-45.0%** |
| 200 | 15.0% | 10.0% | 75.0% | 65.0% | 55.0% | 45% / 25% | 55% / 45% | **-40.0%** | **+10.0%** |
| 300 | 40.0% | 5.0% | 95.0% | 85.0% | 95.0% | 55% / 50% | 50% / 45% | **-15.0%** | **+30.0%** |
| **447 (LA)** | 45.0% | 10.0% | 100.0% | 90.0% | 100.0% | 70% / 60% | 60% / 60% | **-25.0%** | **+20.0%** |
| 800 | 65.0% | NA | 100.0% | 100.0% | 100.0% | 70% / 65% | 75% / 75% | **-10.0%** | **+25.0%** |
| 1200 | 60.0% | NA | 100.0% | 100.0% | 100.0% | 85% / 85% | 55% / 55% | **-25.0%** | **+15.0%** |
| 2000 | 90.0% | NA | 100.0% | 100.0% | 100.0% | 75% / 75% | 70% / 70% | **+15.0%** | **+25.0%** |

### Qualification Curve (`plene` mode)

```text
Qualification Curve (plene mode): True Family Recall vs. Gibberish FP Rate
N_types | LB-Full | LB-Name | Cl.Grk  | Hebrew  | Latin   | Gibb-FP | Net(LB-F) | Net(Heb)
--------+---------+---------+---------+---------+---------+---------+-----------+---------
    100 |  10.0%  |  10.0%  |  15.0%  |  25.0%  |   0.0%  |  30.0%  |   -20.0%  |   -5.0%
    200 |  15.0%  |  15.0%  |  45.0%  |  10.0%  |   0.0%  |  30.0%  |   -15.0%  |  -20.0%
    300 |  10.0%  |  10.0%  | 100.0%  |  60.0%  |   5.0%  |  25.0%  |   -15.0%  |  +35.0%
    447 |  25.0%  |   0.0%  | 100.0%  |  80.0%  |   0.0%  |  20.0%  |    +5.0%  |  +60.0% <-- LA (447)
    800 |  25.0%  |    NA   | 100.0%  | 100.0%  |  30.0%  |  50.0%  |   -25.0%  |  +50.0%
   1200 |  10.0%  |    NA   | 100.0%  | 100.0%  |  40.0%  |  65.0%  |   -55.0%  |  +35.0%
   2000 |   0.0%  |    NA   | 100.0%  | 100.0%  |  70.0%  |  70.0%  |   -70.0%  |  +30.0%
```

| `N_types` | LB Full Recall | LB Name-Heavy Recall | Classical Greek Recall | Hebrew Recall | Latin Recall | `S1` FP (Any / Sem) | `S2` FP (Any / Sem) | Net Margin (LB Full) | Net Margin (Hebrew) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 10.0% | 10.0% | 15.0% | 25.0% | 0.0% | 25% / 5% | 30% / 10% | **-20.0%** | **-5.0%** |
| 200 | 15.0% | 15.0% | 45.0% | 10.0% | 0.0% | 10% / 5% | 30% / 25% | **-15.0%** | **-20.0%** |
| 300 | 10.0% | 10.0% | 100.0% | 60.0% | 5.0% | 25% / 10% | 20% / 15% | **-15.0%** | **+35.0%** |
| **447 (LA)** | 25.0% | 0.0% | 100.0% | 80.0% | 0.0% | 20% / 15% | 20% / 20% | **+5.0%** | **+60.0%** |
| 800 | 25.0% | NA | 100.0% | 100.0% | 30.0% | 35% / 35% | 50% / 50% | **-25.0%** | **+50.0%** |
| 1200 | 10.0% | NA | 100.0% | 100.0% | 40.0% | 30% / 30% | 65% / 65% | **-55.0%** | **+35.0%** |
| 2000 | 0.0% | NA | 100.0% | 100.0% | 70.0% | 5% / 5% | 70% / 70% | **-70.0%** | **+30.0%** |

### Broken-Edge Realism Stress Test (`N = 447`, `30%` 1-Sign Edge Truncation, `R = 20`)

| Corpus | Mode | True Family | Clean Recall (`447`) | Broken-Edge Recall (`30%` trunc) | `Δ Recall` | Broken Win Rate | Mean Margin |
|---|---|---|---:|---:|---:|---:|---:|
| Linear B (Full) | `omission` | `greek` | 45.0% | **40.0%** | -5.0% | 75.0% | +7.02 |
| Linear B (Full) | `plene` | `greek` | 25.0% | **35.0%** | +10.0% | 60.0% | +2.99 |
| Linear B (Name-Heavy) | `omission` | `greek` | 10.0% | **15.0%** | +5.0% | 85.0% | +11.34 |
| Linear B (Name-Heavy) | `plene` | `greek` | 0.0% | **10.0%** | +10.0% | 30.0% | -4.65 |
| Hebrew (Semitic) | `omission` | `semitic` | 90.0% | **100.0%** | +10.0% | 100.0% | +41.91 |
| Hebrew (Semitic) | `plene` | `semitic` | 80.0% | **90.0%** | +10.0% | 100.0% | +31.04 |

## 2. Task 16.2 — Unseen / Unpublished Inscriptions Inventory & Prospective Baseline Parameters

- **Local Pinned Scan Only:** `navarre_corpus.json` (`4` unpublished, `3` unread), `lineara_inscriptions.js` (`9` parse-error blocks, `9` valid empty-word records), `kaphtor_corpus.json` (`13` empty-word records), `kaphtor_sigla_db.json` (`314` docs with 0 words).

### Spotlight Unseen / Empty-Layer Records

| ID | Site | Support | Navarre Unpub? | Navarre Glyph Layer | JS Parse Err? | In Kaphtor? | Glyph Empty/Placeholder? | Word Layer Empty? | Image Empty? |
|---|---|---|---|---|---|---|---|---|---|
| `KNZg57a` | Knossos | ivory_object | True | `lineara-raw` | True | True | False | False | False |
| `KNZg57b` | Knossos | ivory_object | True | `lineara-raw` | True | True | False | False | False |
| `KNZg58` | Knossos | ivory_object | True | `none` | True | True | True | True | False |
| `THEZg16` | Thera | other | True | `lineara-raw+corrections` | True | True | False | False | False |
| `HTWc3023` | Haghia Triada | roundel | False | `none` | False | True | True | True | False |
| `ZAZb39` | Zakros | stone_vessel | False | `none` | False | True | True | True | True |
| `ZOZa1` | Zominthos | stone_vessel | False | `none` | False | True | True | True | False |

### Sign-Position LLR Power-Floor Simulations (`LA` vs. `LB`, `1,000` Draws per Length)

| Unseen Text Length (words) | True LA `LLR(LA/LB)` Mean ± SD | True LB `LLR(LA/LB)` Mean ± SD | Power (`α=0.05` vs LB) | Power (`α=0.01` vs LB) | `LLR>0` Sensitivity (LA) | `LLR<0` Specificity (LB) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | +22.77 ± 5.42 | -32.55 ± 10.12 | **100.0%** | **100.0%** | 100.0% | 99.9% |
| 20 | +46.18 ± 7.83 | -65.86 ± 13.34 | **100.0%** | **100.0%** | 100.0% | 100.0% |
| 30 | +69.55 ± 9.35 | -98.14 ± 16.75 | **100.0%** | **100.0%** | 100.0% | 100.0% |
| 50 | +115.58 ± 11.71 | -163.60 ± 21.27 | **100.0%** | **100.0%** | 100.0% | 100.0% |

### Branch 13.1 Structural Register Log2-Odds Weights (`Admin` vs. `Core Libation 45`)

| Feature | Admin Rate (smoothed) | Votive Rate (smoothed) | `log2(pA/pV)` (Present) | `log2((1-pA)/(1-pV))` (Absent) |
|---|---:|---:|---:|---:|
| `has_numeral` | 21.84% (331) | 5.43% (2) | **+2.0065** | -0.2748 |
| `has_fraction` | 9.65% (146) | 1.09% (0) | **+3.1504** | -0.1306 |
| `has_logogram` | 16.17% (245) | 9.78% (4) | **+0.7253** | -0.1060 |

## 3. Task 16.3 — High-ROI Structural Micro-Checks

### 16.3a Syllabic Reduplication Census (`N = 500` `S1`, `S2`, and Size-Matched `Linear B` Nulls)

| Subcorpus | Types (`N`) | Obs `X-X` Words (`%`) | `S1` Mean (`Z`, `p`) | `S2` Mean (`Z`, `p`) | Best Control `p` | Size-Matched `LB` Mean (`Z`, `p`) | Obs `X-Y-X-Y` |
|---|---:|---:|---|---|---|---|---:|
| `All` | 447 | **17** (3.80%) | 23.76 (`Z=-1.45`, `p=0.9561`) | 16.51 (`Z=+0.12`, `p=0.4970`) | **0.9561** | 11.75 (`Z=+1.69`, `p=0.0719`) | 0 |
| `Admin` | 426 | **15** (3.52%) | 22.14 (`Z=-1.58`, `p=0.9721`) | 15.32 (`Z=-0.09`, `p=0.6048`) | **0.9721** | 11.05 (`Z=+1.33`, `p=0.1258`) | 0 |
| `Votive` | 23 | **2** (8.70%) | 2.26 (`Z=-0.18`, `p=0.6786`) | 0.98 (`Z=+1.07`, `p=0.2575`) | **0.6786** | 0.61 (`Z=+1.77`, `p=0.1297`) | 0 |

**All Attested Edge-Intact Reduplicated (`X-X`) LA Words:**

- `I-TI-TI-KU-NI` (len 5, regs `['Admin']`, docs: `HT 96a`)
- `U-NA-NA` (len 3, regs `['Admin']`, docs: `MA 2c`)
- `DI-DI` (len 2, regs `['Admin']`, docs: `ZA 26a`)
- `DI-DI-ZA-KE` (len 4, regs `['Admin']`, docs: `HT 1`)
- `JA-SA-SA-RA-MA` (len 5, regs `['Votive_Z']`, docs: `KN Za 10a`)
- `JA-SA-SA-RA-ME` (len 5, regs `['Votive_Z']`, docs: `PS Za 2`)
- `KI-KI-NA` (len 3, regs `['Admin']`, docs: `HT 88`)
- `KI-KI-RA-JA` (len 4, regs `['Admin']`, docs: `HT 85b`)
- `KU-KU-DA-RA` (len 4, regs `['Admin']`, docs: `HT 117a`)
- `QA-QA-DA` (len 3, regs `['Admin']`, docs: `PE 2`)
- `QA-QA-RU` (len 3, regs `['Admin']`, docs: `HT 118, HT 122b, HT 93a`)
- `SA-RA-RA` (len 3, regs `['Admin']`, docs: `HT 30`)
- `SA-SA-ME` (len 3, regs `['Admin']`, docs: `HT 23a`)
- `TA-TA` (len 2, regs `['Admin']`, docs: `KH 7a`)
- `TE-TE` (len 2, regs `['Admin']`, docs: `ZA 23`)
- `TI-TI-KU` (len 3, regs `['Admin']`, docs: `HT 35`)
- `WI-SA-SA-NE` (len 4, regs `['Admin']`, docs: `KH 5`)

### 16.3b Cross-Line Word-Break Audit (`kaphtor_corpus.json`)

- **Aligned Docs with Physical Line Breaks:** `300/434` (`876` physical line breaks audited).
- **Overall Split Rates:** Word-boundary = **`805` (91.9%)** | Mid-word = **`58` (6.6%)** | Mid-numeral = `8` | Mid-other = `5`.

| Site (Top 10 by Breaks) | Total Breaks | Word Boundary | Mid-Word | Mid-Word Rate | Mid-Numeral |
|---|---:|---:|---:|---:|---:|
| Haghia Triada | 462 | 408 | 43 | **9.3%** | 6 |
| Khania | 202 | 198 | 4 | **2.0%** | 0 |
| Zakros | 71 | 65 | 6 | **8.5%** | 0 |
| Phaistos | 53 | 53 | 0 | **0.0%** | 0 |
| Knossos | 30 | 29 | 0 | **0.0%** | 1 |
| Arkhanes | 8 | 8 | 0 | **0.0%** | 0 |
| Petras | 8 | 6 | 1 | **12.5%** | 1 |
| Gournia | 7 | 5 | 2 | **28.6%** | 0 |
| Milos | 6 | 6 | 0 | **0.0%** | 0 |
| Iouktas | 4 | 4 | 0 | **0.0%** | 0 |

| Support Type | Total Breaks | Word Boundary | Mid-Word | Mid-Word Rate | Mid-Numeral |
|---|---:|---:|---:|---:|---:|
| Tablet | 825 | 759 | 53 | **6.4%** | 8 |
| Stone vessel | 19 | 17 | 2 | **10.5%** | 0 |
| Roundel | 9 | 6 | 3 | **33.3%** | 0 |
| Nodule | 5 | 5 | 0 | **0.0%** | 0 |
| Lames (short thin tablet) | 5 | 5 | 0 | **0.0%** | 0 |
| Inked inscription | 3 | 3 | 0 | **0.0%** | 0 |
| Stone ladle (HM 1545) | 2 | 2 | 0 | **0.0%** | 0 |
| Serpentine cylindrical jar; HM 2479 + HM 2480 | 1 | 1 | 0 | **0.0%** | 0 |
| Stone object | 1 | 1 | 0 | **0.0%** | 0 |
| Metal object | 1 | 1 | 0 | **0.0%** | 0 |

### 16.3c Shared `LA ↔ LB` Candidate Toponyms & Identical Words Header Test (`5,000` Within-Tablet Permutations)

- **Canonical Crete Toponyms Attested in LA (All Docs, incl. Z-series & damaged):** `['PA-I-TO', 'SE-TO-I-JA', 'SU-KI-RI-TA']`
  - `PA-I-TO`: `HT120` (Admin, Tablet, line 7, clean=True), `HT97a` (Admin, Tablet, line 4, clean=True)
  - `SE-TO-I-JA`: `PRZa1` (Votive_Z, Stone vessel, line 2, clean=True)
  - `SU-KI-RI-TA`: `PHWa32` (Admin, Nodule, line 1, clean=True)

| Test Class & Position | Target Header / Total | Other Header / Total | Fisher `p` (2-sided / greater) | `OR` | Within-Tablet Perm Mean (`Z`, `p`) |
|---|---:|---:|---|---:|---|
| Canonical Toponyms (All Admin, Line 1) | 1/3 (33.3%) | 274/905 (30.3%) | `1.00000` / `0.66168` | 1.15 | 1.37 (`Z=-0.68`, `p=1.00000`) |
| Canonical Toponyms (All Admin, First Word) | 1/3 (33.3%) | 342/905 (37.8%) | `1.00000` / `0.75956` | 0.82 | 1.36 (`Z=-0.66`, `p=1.00000`) |
| Canonical Toponyms (Multi-Word Tablets, First Word) | 0/2 (0.0%) | 166/729 (22.8%) | `1.00000` / `1.00000` | 0.00 | 0.37 (`Z=-0.67`, `p=1.00000`) |
| Canonical Toponyms (Drop `PA-I-TO`, First Word) | 1/1 (100.0%) | 342/907 (37.7%) | `0.37775` / `0.37775` | 999.00 | 1.00 (`Z=+0.00`, `p=1.00000`) |
| All 40 Shared `LA↔LB` Words (Multi-Word, Line 1) | 6/33 (18.2%) | 136/698 (19.5%) | `1.00000` / `0.64531` | 0.92 | 4.35 (`Z=+0.92`, `p=0.26115`) |
| All 40 Shared `LA↔LB` Words (Multi-Word, First Word) | 9/33 (27.3%) | 157/698 (22.5%) | `0.52540` / `0.32418` | 1.29 | 6.50 (`Z=+1.14`, `p=0.18216`) |
| All 40 Shared `LA↔LB` (Drop `KA-PA`, First Word) | 5/27 (18.5%) | 161/704 (22.9%) | `0.81498` / `0.77198` | 0.77 | 5.16 (`Z=-0.08`, `p=0.61728`) |
| KN Clean LB Overlap (Multi-Word, First Word) | 8/28 (28.6%) | 158/703 (22.5%) | `0.48975` / `0.29032` | 1.38 | 5.24 (`Z=+1.39`, `p=0.12617`) |

