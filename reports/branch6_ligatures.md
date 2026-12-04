# Branch 6 — Minoan Ligature Anatomy, Acrophony & Metrology

**Seed:** `20261203` | **Engine:** Pure Python 3.13 stdlib | **Semantic Leakage:** Zero (structural corpora only)

> **Calibration & Control Transparency:** `data/pinned/kaphtor_linear_b_tokens.jsonl` contains `13,254` syllabic-only rows (`0` ideograms/ligatures). Accordingly, acrophony testing is calibrated via (a) a `200`-trial synthetic planted-acrophony Monte Carlo FPR/power benchmark on the exact Linear A tablet/word geometry, and (b) internal `initial` vs. `medial`/`final` sign-position negative controls.

## Executive Summary

- **Corpus Ligature Inventory:** `464` `+`-ligature occurrences across `229` documents (`162` distinct raw tokens; `130` distinct canonical forms) out of `1719` Kaphtor documents.
- **SigLA `A5xx/A6xx` Crosswalk:** `124/162` attested `A5xx/A6xx` codes decoded to exact `+`-ligatures (`12` directly linked to CMS seal impressions).
- **Acrophony Test (`same_tablet`, `initial` syllable):** Observed hit rate `0.1429` (`19/133` eligible Class 1 occurrences); Null 1 (modifier permutation) lift `1.651x`, `p = 0.10439`; Null 2 (stratified document shuffle) lift `1.176x`, `p = 0.30807`.
- **Metrology & Fraction Attachment:** Quantity parse rate `100.00%` (`501/501`). Fraction attachment: Class 1 `27.0%` vs. Class 2 `39.7%` (Fisher `p = 0.07635`) vs. Bare Commodities `41.8%` (Class 1 vs. Bare `p = 0.00708`, Class 2 vs. Bare `p = 0.88053`).
- **Spatial Localization:** `NMI(ligature; site) = 0.438` (`p = 0.0005`); within Haghia Triada, `NMI(ligature; HT room) = 0.3414` (`p = 0.0005`).

## Task 6.1 — 4-Class Ligature Taxonomy & SigLA `A5xx/A6xx` ↔ CMS Seal Crosswalk

### 6.1.1 Mutually Exclusive Ligature Taxonomy

| Class | Occurrences | Share (%) | Distinct Canonical Forms | Top Forms (Count) |
|---|---:|---:|---:|---|
| Class 1 (Phonetic/Syllabogram-Modified Commodity) | 202 | 43.53% | 46 | `OLE+U` (22), `GRA+PA` (22), `OLE+KI` (21), `OLE+MI` (20), `OLE+DI` (12), `VIR+KA` (10) |
| Class 2 (Fraction/Metrological-Modified Commodity) | 77 | 16.59% | 24 | `CYP+D` (23), `CYP+E` (14), `GRA+F` (4), `OLE+E` (4), `GRA+K+L` (3), `*418+L2` (3) |
| Class 3 (Composite Sign+Sign Monogram/Compound) | 105 | 22.63% | 44 | `*86+*188` (11), `*301+*311` (10), `MA+RU` (8), `MI+JA+RU` (8), `SI+SE` (4), `VIR+*313b` (4) |
| Class 4 (Damaged/Uncertain) | 80 | 17.24% | 16 | `VIR+[?]` (37), `HIDE+[?]` (10), `QA2+[?]+PU` (9), `QA2+[?]+RE` (6), `QA2+[?]+RE+PU` (3), `*304+[ ]` (3) |

- **Dual-Role `A`/`E` Sensitivity Flag:** `27` commodity-ligature occurrences carry `A` or `E` (`CYP+E` (14), `OLE+E` (4), `*412+E` (3), `OLE+A` (2), `GRA+E` (2), `*407+A` (1), `*404+A` (1)). In the primary taxonomy, `E`-modified commodities (`CYP+E`, `OLE+E`, `GRA+E`, `*412+E`) are assigned to Class 2 (metrological fraction `E = 1/4`) while `A`/`E` are jointly tracked in acrophony sensitivity runs.
- **`navarre_signs.json` Cross-Check:** `70` entries (`64` `ligature` + `6` `compound_logogram`); `51` directly cross-linked to Kaphtor `+`-decompositions via Unicode codepoints or compound readings.

### 6.1.2 Automated `SigLA A5xx/A6xx ↔ Decomposed Ligature ↔ CMS Seal` Crosswalk

#### Top Decoded `A5xx/A6xx` Ligatures Linked to CMS Seals

| SigLA Code | Decoded Ligature | Decode Method | SigLA Occs | Seal Links | CMS IDs | Top Seal Motifs |
|---|---|---|---:|---:|---|---|
| `A624` | `CYP+D` | unicode_glyph_exact | 18 | 1 | CMS II,6 no. 21 | archer (1) |
| `A516` | *(undecoded)* | — | 10 | 2 | CMS V Supp. 1A no. 158 | 2 facing goat heads (2) |
| `A606` | `*301+*311` | unicode_glyph_exact | 10 | 10 | CMS V Supp. 1A no. 156, CMS V Supp. 1A no. 160, CMS V Supp. 1A no. 169 | cow licking suckling calf (8), butterfly (1), dog standing up (1) |
| `A568` | `VIR+KA` | unicode_glyph_exact | 9 | 5 | CMS V Supp. 1A no. 158, CMS V Supp. 1A no. 170 | two facing goat heads (3), butterfly (1), 2 facing goat heads (1) |
| `A629` | `*304+PA` | unicode_glyph_exact | 6 | 2 | CMS II,6 no. 21, CMS II,6 no. 80 | dog (1), archer (1) |
| `A566` | `*86+*188` | unicode_glyph_exact | 5 | 4 | CMS V Supp. 1A no. 143, CMS V Supp. 1A no. 157, CMS V Supp. 1A no. 174... | cow licking suckling calf (1), woman at shrine (1), man restraining collared dog (1) |
| `A529` | `SI+SE` | unicode_glyph_exact | 4 | 1 | CMS II,6 no. 98 |  |
| `A605` | *(undecoded)* | — | 3 | 2 | CMS V Supp. 1A no. 176, CMS V Supp. 1A no. 182 | papyrus/lion mask (1), woman at shrine (1) |
| `A640` | `*316+KI` | unicode_glyph_exact | 2 | 1 | CMS V, Supp. 1A no. 153 | bull (1) |
| `A501` | `DA+RO` | unicode_glyph_exact | 2 | 1 | CMS V, Supp. 1A no. 153 | bull (1) |
| `A645` | `*337+*188` | unicode_glyph_exact | 2 | 2 | CMS V Supp. 1A no. 162 | lion scratching (2) |
| `A553` | `MI+*301` | unicode_glyph_exact | 2 | 2 | CMS V Supp. 1A no. 156 | cow licking suckling calf (2) |
| `A581` | `GRA+E` | unicode_glyph_exact | 2 | 1 | CMS II,6 | two birds (1) |
| `A541` | *(undecoded)* | — | 1 | 1 | CMS II,6 no. 98 |  |
| `A520` | `I+*301` | unicode_glyph_exact | 1 | 1 | CMS II,6 no. 11 | man in kilt and man in robe walking left (1) |
| `A631` | *(undecoded)* | — | 1 | 1 | CMS II,6 no. 21 | archer (1) |
| `A625` | *(undecoded)* | — | 1 | 1 | CMS II,6 no. 21 | archer (1) |
| `A630` | *(undecoded)* | — | 1 | 1 | CMS II,6 no. 115 | alerion (1) |
| `A607` | *(undecoded)* | — | 1 | 1 | CMS V Supp. 1A no. 159 | monkey sitting left (1) |

#### Top High-Frequency `A5xx/A6xx` Codes (Overall)

| SigLA Code | Decoded Ligature | Taxonomy Class | SigLA Occs | SigLA Docs | Seal Links |
|---|---|---|---:|---:|---:|
| `A610` | `OLE+U` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 22 | 12 | 0 |
| `A618` | `OLE+KI` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 20 | 15 | 0 |
| `A622` | `OLE+MI` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 19 | 13 | 0 |
| `A574` | `GRA+PA` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 19 | 12 | 0 |
| `A624` | `CYP+D` | Class 2 (Fraction/Metrological-Modified Commodity) | 18 | 9 | 1 |
| `A626` | `CYP+E` | Class 2 (Fraction/Metrological-Modified Commodity) | 15 | 12 | 0 |
| `A608` | `OLE+DI` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 12 | 8 | 0 |
| `A516` | *(undecoded)* | — | 10 | 10 | 2 |
| `A606` | `*301+*311` | Class 3 (Composite Sign+Sign Monogram/Compound) | 10 | 10 | 10 |
| `A568` | `VIR+KA` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 9 | 9 | 5 |
| `A550` | `MI+JA+RU` | Class 3 (Composite Sign+Sign Monogram/Compound) | 9 | 9 | 0 |
| `A615` | `OLE+TA` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 9 | 8 | 0 |
| `A510` | `QA2+[?]+PU` | Class 4 (Damaged/Uncertain) | 8 | 8 | 0 |
| `A579` | `GRA+KU` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 7 | 3 | 0 |
| `A651` | `*401+RU` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 7 | 6 | 0 |
| `A629` | `*304+PA` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 6 | 6 | 2 |
| `A508` | `QA2+[?]+RE` | Class 4 (Damaged/Uncertain) | 6 | 6 | 0 |
| `A612` | `OLE+NE` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 5 | 4 | 0 |
| `A578` | `GRA+QE` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 5 | 5 | 0 |
| `A614` | `OLE+RI` | Class 1 (Phonetic/Syllabogram-Modified Commodity) | 5 | 5 | 0 |

## Task 6.2 — Permutation-Validated Test of Minoan Acrophony

### 6.2.1 Synthetic Planted-Acrophony Monte Carlo Calibration (`200` trials)

| Planted Acrophony Rate | Trials | Inner Perms | Rejection Rate (Hit, α=0.05) | Rejection Rate (Pair, α=0.05) | Mean Observed Hit Lift |
|---:|---:|---:|---:|---:|---:|
| 0% | 200 | 400 | 0.0550 | 0.0450 | 0.973x |
| 15% | 200 | 400 | 0.8750 | 0.8250 | 2.385x |
| 30% | 200 | 400 | 1.0000 | 1.0000 | 3.736x |
| 50% | 200 | 400 | 1.0000 | 1.0000 | 5.225x |

### 6.2.2 Primary Acrophony Tests (`10,000` Permutations) & Positional Controls

| Test / Control | Scope | Position | Eligible Occs | Obs Hit Rate | Null 1 Mean | Null 1 Lift | Null 1 `p` (Hit) | Null 1 `p` (Pair) | Null 2 Lift | Null 2 `p` (Hit) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Primary: Immediate Window | `window_pm3` | `initial` | 74 | 0.0541 | 0.0289 | 1.869x | 0.18388 | 0.18388 | — | — |
| Primary: Same Tablet | `same_tablet` | `initial` | 133 | 0.1429 | 0.0866 | 1.651x | 0.10439 | 0.09209 | 1.176x | 0.30807 |
| Primary: Same HT Room (excl. tablet) | `same_ht_room` | `initial` | 111 | 0.9279 | 0.8262 | 1.123x | 0.05899 | 0.46015 | — | — |
| Control: Same Tablet (Medial) | `same_tablet` | `medial` | 91 | 0.1209 | 0.1139 | 1.061x | 0.45005 | 0.48175 | 1.578x | 0.14079 |
| Control: Same Tablet (Final) | `same_tablet` | `final` | 133 | 0.0977 | 0.0859 | 1.138x | 0.37716 | 0.18618 | 1.212x | 0.28947 |
| Control: Window ±3 (Medial) | `window_pm3` | `medial` | 33 | 0.0606 | 0.0531 | 1.142x | 0.51955 | 0.51955 | — | — |
| Control: Window ±3 (Final) | `window_pm3` | `final` | 74 | 0.0541 | 0.0269 | 2.013x | 0.15978 | 0.15978 | — | — |
| Sensitivity: Edge-Intact SigLA Words | `same_tablet` | `initial` | 119 | 0.0924 | 0.0802 | 1.153x | 0.38036 | 0.42236 | 0.750x | 0.70843 |
| Sensitivity: Including `A`/`E` Modifiers (Tablet) | `same_tablet` | `initial` | 147 | 0.1497 | 0.0867 | 1.726x | 0.06719 | 0.09439 | 1.306x | 0.19758 |
| Sensitivity: Including `A`/`E` Modifiers (Window ±3) | `window_pm3` | `initial` | 84 | 0.0714 | 0.0341 | 2.093x | 0.07759 | 0.08479 | — | — |

### 6.2.3 Acrophony Candidate Atlas (Recurring Phonetic Ligatures, `freq >= 4`)

| Ligature | Mod | Dual `A`/`E` | Total Occs | Tablets w/ Words | Top Co-occurring `SYL-` Words (Count, Lift, Fisher `p`) |
|---|---|---|---:|---:|---|
| `OLE+U` | `U` | No | 22 | 12 | `U-KI` (n=1/1, 30.33x, p=0.03297); `U-MI-NA-SI` (n=1/2, 15.17x, p=0.06494) |
| `GRA+PA` | `PA` | No | 22 | 10 | `PA-I-TO` (n=1/2, 18.2x, p=0.05426); `PA-RA` (n=1/2, 18.2x, p=0.05426); `PA-SE-JA` (n=1/3, 12.13x, p=0.08039) |
| `OLE+KI` | `KI` | No | 21 | 12 | `KI-RI-SI` (n=1/1, 30.33x, p=0.03297); `KI-RE-TA2` (n=1/2, 15.17x, p=0.06494); `KI-RE-TA-NA` (n=1/4, 7.58x, p=0.12598) |
| `OLE+MI` | `MI` | No | 20 | 11 | *(none)* |
| `CYP+E` | `E` | Yes | 14 | 5 | `E-NA-SI` (n=1/1, 72.8x, p=0.01374) |
| `OLE+DI` | `DI` | No | 12 | 6 | *(none)* |
| `VIR+KA` | `KA` | No | 10 | 4 | `KA-JU` (n=1/1, 91.0x, p=0.01099); `KA-NU-TI` (n=1/1, 91.0x, p=0.01099); `KA-RU` (n=1/2, 45.5x, p=0.02189) |
| `*304+PA` | `PA` | No | 9 | 6 | `PA-NA-TU` (n=1/1, 60.67x, p=0.01648) |
| `OLE+TA` | `TA` | No | 8 | 2 | *(none)* |
| `*401+RU` | `RU` | No | 8 | 1 | *(none)* |
| `GRA+KU` | `KU` | No | 7 | 2 | *(none)* |
| `OLE+NE` | `NE` | No | 5 | 4 | `NE-KI` (n=1/1, 91.0x, p=0.01099) |
| `OLE+RI` | `RI` | No | 5 | 2 | *(none)* |
| `VIN+RA` | `RA` | No | 4 | 2 | *(none)* |
| `GRA+QE` | `QE` | No | 4 | 4 | *(none)* |
| `OLE+E` | `E` | Yes | 4 | 3 | *(none)* |

## Task 6.3 — Metrology, Fraction Attachment, Commodity Bundles & Localization

### 6.3.1 Quantity Magnitude & Fraction-Attachment Rates by Class

| Class | Total Occs | Quantified | Quantified Rate | Fraction-Attached | Fraction Rate | Median Qty | IQR (Q25–Q75) | Mean Qty |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Class 1 (Phonetic Ligature) | 202 | 159 | 78.7% | 43 | 27.0% | 3.00 | 1.00–10.00 | 14.07 |
| Class 2 (Fraction Ligature) | 77 | 63 | 81.8% | 25 | 39.7% | 3.00 | 0.50–7.00 | 23.86 |
| Bare Core Commodity | 215 | 165 | 76.7% | 69 | 41.8% | 3.17 | 0.50–15.00 | 27.36 |
| Class 3 (Composite) | 105 | 57 | 54.3% | 20 | 35.1% | 4.00 | 0.50–13.00 | 31.48 |
| Class 4 (Damaged) | 80 | 57 | 71.2% | 19 | 33.3% | 5.00 | 1.00–60.00 | 61.77 |

#### Pairwise Statistical Comparisons

| Comparison | Frac Rate G1 vs G2 | Fisher `p` (2-sided) | Mann-Whitney `U` | Rank-Biserial `r` | MWU Perm `p` (2-sided) |
|---|---|---|---|---:|---:|
| Class 1 (Phonetic Ligature) vs. Class 2 (Fraction Ligature) | 27.0% vs. 39.7% | `0.07635` | 5268.0 | 0.0518 | `0.54215` |
| Class 1 (Phonetic Ligature) vs. Bare Core Commodity | 27.0% vs. 41.8% | `0.00708` | 12789.0 | -0.025 | `0.70103` |
| Class 2 (Fraction Ligature) vs. Bare Core Commodity | 39.7% vs. 41.8% | `0.88053` | 4939.0 | -0.0497 | `0.55394` |

### 6.3.2 Within-Tablet Ligature Bundles & Systematic Quantity Ratios (`OLE+*`, `GRA+*`, `CYP+*`)

| Pair | Co-occ Tablets | PMI | Fisher `p` | Quantified Shared | Median Ratio (`q1/q2`) | `q1 > q2` vs `q2 > q1` (Ties) | Sign Test `p` |
|---|---:|---:|---:|---:|---:|---|---:|
| `OLE+MI` : `OLE+U` | 8 | 6.246 | `1.537e-15` | 6 | 1.092 | 3 vs 3 (0) | `1.0` |
| `OLE+KI` : `OLE+MI` | 8 | 6.039 | `7.643e-15` | 8 | 0.500 | 1 vs 7 (0) | `0.07031` |
| `OLE+KI` : `OLE+U` | 8 | 6.039 | `7.643e-15` | 7 | 0.600 | 2 vs 4 (1) | `0.6875` |
| `OLE+DI` : `OLE+MI` | 5 | 6.461 | `3.058e-10` | 5 | 2.000 | 3 vs 2 (0) | `1.0` |
| `OLE+DI` : `OLE+KI` | 4 | 5.932 | `1.714e-07` | 4 | 4.500 | 3 vs 1 (0) | `0.625` |
| `OLE+E` : `OLE+U` | 3 | 6.531 | `1.662e-06` | 3 | 0.158 | 0 vs 3 (0) | `0.25` |
| `GRA+QE` : `OLE+KI` | 3 | 6.325 | `2.641e-06` | 3 | 10.000 | 3 vs 0 (0) | `0.25` |
| `GRA+B` : `GRA+K+L` | 2 | 9.647 | `7.788e-07` | 2 | 0.655 | 0 vs 2 (0) | `0.5` |
| `OLE+NE` : `OLE+TU` | 2 | 8.062 | `1.401e-05` | 2 | 1.500 | 1 vs 0 (1) | `1.0` |
| `OLE+MI` : `OLE+TU` | 2 | 6.361 | `0.000181` | 2 | 129.500 | 2 vs 0 (0) | `0.5` |
| `OLE+TU` : `OLE+U` | 2 | 6.361 | `0.000181` | 2 | 0.022 | 0 vs 2 (0) | `0.5` |
| `OLE+KI` : `OLE+TU` | 2 | 6.155 | `0.000244` | 2 | 40.125 | 2 vs 0 (0) | `0.5` |
| `GRA+F` : `OLE+U` | 2 | 5.946 | `0.000361` | 1 | 1.000 | 0 vs 0 (1) | `1.0` |
| `GRA+QE` : `OLE+MI` | 2 | 5.946 | `0.000361` | 2 | 5.000 | 2 vs 0 (0) | `0.5` |
| `GRA+QE` : `OLE+U` | 2 | 5.946 | `0.000361` | 2 | 3.250 | 2 vs 0 (0) | `0.5` |
| `OLE+E` : `OLE+MI` | 2 | 5.946 | `0.000361` | 1 | 1.000 | 0 vs 0 (1) | `1.0` |
| `OLE+MI` : `OLE+NE` | 2 | 5.946 | `0.000361` | 2 | 61.750 | 2 vs 0 (0) | `0.5` |
| `OLE+NE` : `OLE+U` | 2 | 5.946 | `0.000361` | 2 | 0.193 | 0 vs 2 (0) | `0.5` |
| `GRA+F` : `OLE+KI` | 2 | 5.740 | `0.000485` | 2 | 4.048 | 2 vs 0 (0) | `0.5` |
| `GRA+PA` : `OLE+KI` | 2 | 4.155 | `0.005112` | 1 | 17.143 | 1 vs 0 (0) | `1.0` |

### 6.3.3 Site & Haghia Triada Room Localization

- **Site Localization:** `NMI(ligature; site) = 0.438` (`p = 0.0005`, `n = 384` clean ligature occurrences).
- **HT Room Localization:** `NMI(ligature; HT room) = 0.3414` (`p = 0.0005`, `n = 193` clean HT ligatures with recorded findspot).

#### Significant Site Enrichments (`p <= 0.05`)

| Ligature | Site | Count / Total | Site Share | Fisher `p` |
|---|---|---:|---:|---:|
| `GRA+PA` | Zakros | 9/22 | 40.9% | `2.058e-08` |
| `CYP+D` | Khania | 17/23 | 73.9% | `9.361e-07` |
| `CYP+E` | Khania | 12/14 | 85.7% | `3.237e-06` |
| `*86+*188` | Khania | 10/11 | 90.9% | `8.715e-06` |
| `*301+*311` | Khania | 9/10 | 90.0% | `3.266e-05` |
| `*412+E` | Malia | 3/3 | 100.0% | `7.262e-05` |
| `HIDE+B` | Malia | 3/3 | 100.0% | `7.262e-05` |
| `QI+SI` | Zakros | 3/3 | 100.0% | `7.262e-05` |
| `OLE+DI` | Haghia Triada | 12/12 | 100.0% | `0.00036` |
| `*401+RU` | Khania | 7/8 | 87.5% | `0.000434` |
| `OLE+U` | Haghia Triada | 19/22 | 86.4% | `0.000668` |
| `OLE+MI` | Tylissos | 5/20 | 25.0% | `0.000944` |
| `GRA+PA` | Petras | 2/22 | 9.1% | `0.003141` |
| `OLE+KI` | Haghia Triada | 17/21 | 81.0% | `0.005475` |
| `GRA+KU` | Haghia Triada | 7/7 | 100.0% | `0.010235` |

#### Significant Haghia Triada Room Enrichments (`p <= 0.05`)

| Ligature | HT Findspot / Room | Count / HT Total | Room Share | Fisher `p` |
|---|---|---:|---:|---:|
| `MA+RU` | Corridor 9 and Vestibule 26 | 5/6 | 83.3% | `1.692e-08` |
| `GRA+KU` | Casa del Lebete | 6/7 | 85.7% | `1.303e-05` |
| `*304+PA` | Portico 11 and Room 13 | 2/4 | 50.0% | `0.01377` |
| `MI+JA+RU` | Villa Magazine | 5/5 | 100.0% | `0.023219` |
| `VIR+KA` | Casa Room 7 | 3/4 | 75.0% | `0.037641` |
| `KI+MU` | Casa del Lebete | 2/3 | 66.7% | `0.041257` |
| `GRA+PA` | Casa Room 9 | 3/10 | 30.0% | `0.04646` |
| `OLE+DI` | Villa Magazine | 9/12 | 75.0% | `0.047534` |
