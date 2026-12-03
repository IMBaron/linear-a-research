# Branch 3 Audit — Kaphtor Test I (Bound-Affix Morphology)

Generated: `2026-12-03T13:43:34Z` | Runtime: `112.2s`

Every audit reports **Linear B (Mycenaean Greek positive control)** and **Linear A** side-by-side.

## Executive Summary

- **Step B1 (10-seed verbatim baseline, `n_perm=1000`):**
  - **Linear B → Greek:** `omission` 10/10 wins (`p_M <= 0.05`: 9/10, mean `M=+588.44`), `plene` 10/10 wins (`p_M <= 0.05`: 7/10, mean `M=+455.59`).
  - **Linear A → Semitic (`corpus.json`, 505 types):** `omission` 10/10 wins (`p_M <= 0.05`: 10/10, `p_cv <= 0.05`: 10/10, mean `M=+34.45`), `plene` 9/10 wins (`p_M <= 0.05`: 1/10, `p_cv <= 0.05`: 10/10, mean `M=+12.83`).
- **Audit 1 (Issue #373 Trap #1 — Edge-Intact `sigla_db.json`, 5 seeds, `n_perm=2000`):**
  - Edge-intact filtering reduces Linear A from `505` types (`n_pre=62`, `n_suf=86`) and raw `sigla_db` `495` types (`n_pre=79`, `n_suf=84`) down to `447` types (`n_pre=61`, `n_suf=67`).
  - On **edge-intact Linear A**, Semitic wins `5/5` in `omission` (`p_M <= 0.05`: `5/5`, mean `M=+28.94`) and `4/5` in `plene` (`p_M <= 0.05`: `0/5`, mean `M=+15.11`).
- **Audit 2 (Component Decomposition, `omission`, seed `20261123`, `n_perm=3000`):**
  - **Linear B → Greek:** `joint_cv` win=`greek` (`M=+472.95`, `p_M=0.02466`); `cv_only` win=`greek` (`M=+426.47`, `p_M=0.02999`); `cons_only` win=`hattic` (`M=-579.39`, `p_M=0.41753`).
  - **Linear A (raw `corpus.json`) → Semitic:** `joint_cv` win=`semitic` (`M=+40.03`, `p_M=0.00433`); `cv_only` win=`semitic` (`M=+38.67`, `p_M=0.00400`); `cons_only` win=`semitic` (`M=+19.37`, `p_M=0.02966`).
  - **Linear A (edge-intact `sigla_db`) → Semitic:** `joint_cv` win=`semitic` (`M=+29.92`, `p_M=0.00367`); `cv_only` win=`semitic` (`M=+31.71`, `p_M=0.00333`); `cons_only` win=`sumerian` (`M=-5.96`, `p_M=0.27224`).

## 1. Step B1 — 10-Seed Verbatim Baseline (`seeds 20261123..20261132`, `n_perm=1000`)

| Mode | Corpus | Target | Wins (/10) | Mean M | Median M | Mean Z_M | p_M <= 0.05 | p_cv <= 0.05 | Winners |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `omission` | Linear B (control) | `greek` | 10/10 | +588.44 | +588.02 | +2.26 | 9/10 | 8/10 | `{'greek': 10}` |
| `omission` | Linear A (corpus.json, 505) | `semitic` | 10/10 | +34.45 | +37.87 | +2.45 | 10/10 | 10/10 | `{'semitic': 10}` |
| `plene` | Linear B (control) | `greek` | 10/10 | +455.59 | +503.69 | +1.99 | 7/10 | 8/10 | `{'greek': 10}` |
| `plene` | Linear A (corpus.json, 505) | `semitic` | 9/10 | +12.83 | +11.89 | +0.84 | 1/10 | 10/10 | `{'latin': 1, 'semitic': 9}` |

## 2. Audit 1 — Issue #373 Trap #1 (Edge-Intact Filtering on Linear A)

### Corpus Survival Counts

| Linear A Variant | Distinct Types | `n_pre` | `n_suf` | `pre_rate` |
|---|---:|---:|---:|---:|
| Raw `corpus.json` | 505 | 62 | 86 | 0.4189 |
| Raw `sigla_db.json` (unscreened edges) | 495 | 79 | 84 | 0.4847 |
| Strict Edge-Intact `sigla_db.json` | 447 | 61 | 67 | 0.4766 |

SigLA DB filtering breakdown: `686` strict-LB tokens (`495` types) → dropped `0` for unread/uncertain/erased internal sign, dropped `75` for unread/erased immediate neighbor → `611` edge-intact tokens (`447` types).

### 5-Seed Evaluation (`seeds 20261123..20261127`, `n_perm=2000`)

| Mode | Corpus | Target | Wins (/5) | Mean M | Median M | Mean p_M | p_M <= 0.05 | p_cv <= 0.05 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `omission` | Linear B (control) | `greek` | 5/5 | +515.04 | +487.25 | 0.02479 | 5/5 | 3/5 |
| `omission` | Linear A: raw `corpus.json` | `semitic` | 5/5 | +35.02 | +38.46 | 0.00590 | 5/5 | 5/5 |
| `omission` | Linear A: raw `sigla_db.json` | `semitic` | 5/5 | +32.04 | +32.03 | 0.00480 | 5/5 | 5/5 |
| `omission` | Linear A: **edge-intact `sigla_db.json`** | `semitic` | 5/5 | +28.94 | +28.55 | 0.00710 | 5/5 | 5/5 |
| `plene` | Linear B (control) | `greek` | 5/5 | +424.64 | +442.57 | 0.06537 | 2/5 | 3/5 |
| `plene` | Linear A: raw `corpus.json` | `semitic` | 4/5 | +11.42 | +8.32 | 0.31234 | 0/5 | 5/5 |
| `plene` | Linear A: raw `sigla_db.json` | `semitic` | 5/5 | +20.15 | +16.52 | 0.16952 | 1/5 | 5/5 |
| `plene` | Linear A: **edge-intact `sigla_db.json`** | `semitic` | 4/5 | +15.11 | +9.98 | 0.24078 | 0/5 | 5/5 |

## 3. Audit 2 — Component Decomposition (`joint_cv` vs `cv_only` vs `cons_only`, `seed=20261123`, `n_perm=3000`)

| Mode | Corpus | Target | Channel | Winner | Target M | Z_M | p_M | Runner-up |
|---|---|---|---|---|---:|---:|---:|---|
| `omission` | Linear B (control) | `greek` | `pol_only` (static) | `greek` | +2.15 | — | — | `hurrian` |
| `omission` | Linear B (control) | `greek` | `joint_cv` | `greek` | +472.95 | +1.85 | 0.02466 | `semitic` |
| `omission` | Linear B (control) | `greek` | `cv_only` | `greek` | +426.47 | +1.77 | 0.02999 | `sumerian` |
| `omission` | Linear B (control) | `greek` | `cons_only` | `hattic` | -579.39 | +0.28 | 0.41753 | `anatolian` |
| `omission` | Linear A (raw `corpus.json`) | `semitic` | `pol_only` (static) | `semitic` | +0.05 | — | — | `anatolian` |
| `omission` | Linear A (raw `corpus.json`) | `semitic` | `joint_cv` | `semitic` | +40.03 | +2.63 | 0.00433 | `sumerian` |
| `omission` | Linear A (raw `corpus.json`) | `semitic` | `cv_only` | `semitic` | +38.67 | +2.62 | 0.00400 | `sumerian` |
| `omission` | Linear A (raw `corpus.json`) | `semitic` | `cons_only` | `semitic` | +19.37 | +1.69 | 0.02966 | `sumerian` |
| `omission` | Linear A (edge-intact `sigla_db`) | `semitic` | `pol_only` (static) | `sumerian` | -1.78 | — | — | `semitic` |
| `omission` | Linear A (edge-intact `sigla_db`) | `semitic` | `joint_cv` | `semitic` | +29.92 | +2.53 | 0.00367 | `sumerian` |
| `omission` | Linear A (edge-intact `sigla_db`) | `semitic` | `cv_only` | `semitic` | +31.71 | +2.55 | 0.00333 | `sumerian` |
| `omission` | Linear A (edge-intact `sigla_db`) | `semitic` | `cons_only` | `sumerian` | -5.96 | +0.62 | 0.27224 | `semitic` |
| `plene` | Linear B (control) | `greek` | `pol_only` (static) | `greek` | +0.72 | — | — | `hurrian` |
| `plene` | Linear B (control) | `greek` | `joint_cv` | `greek` | +175.36 | +1.19 | 0.13262 | `latin` |
| `plene` | Linear B (control) | `greek` | `cv_only` | `greek` | +167.44 | +1.20 | 0.12829 | `latin` |
| `plene` | Linear B (control) | `greek` | `cons_only` | `hattic` | -506.97 | +0.16 | 0.44452 | `semitic` |
| `plene` | Linear A (raw `corpus.json`) | `semitic` | `pol_only` (static) | `hattic` | -2.41 | — | — | `anatolian` |
| `plene` | Linear A (raw `corpus.json`) | `semitic` | `joint_cv` | `latin` | -1.68 | -0.24 | 0.60447 | `semitic` |
| `plene` | Linear A (raw `corpus.json`) | `semitic` | `cv_only` | `semitic` | +0.65 | -0.05 | 0.53016 | `latin` |
| `plene` | Linear A (raw `corpus.json`) | `semitic` | `cons_only` | `semitic` | +2.34 | -0.08 | 0.52416 | `latin` |
| `plene` | Linear A (edge-intact `sigla_db`) | `semitic` | `pol_only` (static) | `semitic` | +0.39 | — | — | `anatolian` |
| `plene` | Linear A (edge-intact `sigla_db`) | `semitic` | `joint_cv` | `latin` | -0.12 | -0.04 | 0.51883 | `semitic` |
| `plene` | Linear A (edge-intact `sigla_db`) | `semitic` | `cv_only` | `latin` | -1.28 | +0.04 | 0.48517 | `semitic` |
| `plene` | Linear A (edge-intact `sigla_db`) | `semitic` | `cons_only` | `latin` | -3.45 | -0.69 | 0.75342 | `semitic` |

## 4. Audit 3 — Register, Site & Exact Pair Autopsy (`seed=20261123`, `n_perm=2000`)

### Register, Site & Libation-Formula Ablations

| Mode | Dataset | Subset | Types | `n_pre` | `n_suf` | `pre_rate` | `joint_cv` Win | Semitic M | Semitic p_M | `cv_only` Win | `cons_only` Win |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---|---|
| `omission` | raw `corpus.json` | `all` | 505 | 62 | 86 | 0.419 | `semitic` | +40.03 | 0.00500 | `semitic` | `semitic` |
| `omission` | raw `corpus.json` | `votive` | 110 | 7 | 15 | 0.318 | `semitic` | +6.95 | 0.14643 | `semitic` | `semitic` |
| `omission` | raw `corpus.json` | `admin` | 404 | 50 | 53 | 0.485 | `semitic` | +21.38 | 0.00500 | `semitic` | `semitic` |
| `omission` | raw `corpus.json` | `ht_only` | 259 | 29 | 22 | 0.569 | `semitic` | +5.54 | 0.02749 | `semitic` | `latin` |
| `omission` | raw `corpus.json` | `non_ht` | 264 | 17 | 42 | 0.288 | `semitic` | +17.01 | 0.02649 | `semitic` | `semitic` |
| `omission` | raw `corpus.json` | `drop_libation` | 499 | 59 | 82 | 0.418 | `semitic` | +37.50 | 0.00350 | `semitic` | `semitic` |
| `omission` | edge-intact `sigla_db` | `all` | 447 | 61 | 67 | 0.477 | `semitic` | +29.92 | 0.00400 | `semitic` | `sumerian` |
| `omission` | edge-intact `sigla_db` | `votive` | 20 | 0 | 2 | 0.000 | `semitic` | +0.12 | 0.42729 | `sumerian` | `anatolian` |
| `omission` | edge-intact `sigla_db` | `admin` | 429 | 61 | 62 | 0.496 | `semitic` | +28.07 | 0.00650 | `semitic` | `sumerian` |
| `omission` | edge-intact `sigla_db` | `ht_only` | 250 | 27 | 20 | 0.575 | `semitic` | +8.29 | 0.04548 | `semitic` | `sumerian` |
| `omission` | edge-intact `sigla_db` | `non_ht` | 212 | 17 | 23 | 0.425 | `semitic` | +9.41 | 0.03348 | `semitic` | `latin` |
| `omission` | edge-intact `sigla_db` | `drop_libation` | 446 | 61 | 66 | 0.480 | `semitic` | +30.10 | 0.00450 | `semitic` | `sumerian` |
| `plene` | raw `corpus.json` | `all` | 505 | 62 | 86 | 0.419 | `latin` | -1.68 | 0.60370 | `semitic` | `semitic` |
| `plene` | raw `corpus.json` | `votive` | 110 | 7 | 15 | 0.318 | `latin` | -5.04 | 0.70965 | `latin` | `semitic` |
| `plene` | raw `corpus.json` | `admin` | 404 | 50 | 53 | 0.485 | `latin` | -0.65 | 0.52524 | `latin` | `latin` |
| `plene` | raw `corpus.json` | `ht_only` | 259 | 29 | 22 | 0.569 | `latin` | -5.65 | 0.50225 | `latin` | `latin` |
| `plene` | raw `corpus.json` | `non_ht` | 264 | 17 | 42 | 0.288 | `latin` | -1.14 | 0.59220 | `semitic` | `latin` |
| `plene` | raw `corpus.json` | `drop_libation` | 499 | 59 | 82 | 0.418 | `latin` | -1.92 | 0.56922 | `semitic` | `latin` |
| `plene` | edge-intact `sigla_db` | `all` | 447 | 61 | 67 | 0.477 | `latin` | -0.12 | 0.52274 | `latin` | `latin` |
| `plene` | edge-intact `sigla_db` | `votive` | 20 | 0 | 2 | 0.000 | `latin` | -3.77 | 0.59420 | `latin` | `semitic` |
| `plene` | edge-intact `sigla_db` | `admin` | 429 | 61 | 62 | 0.496 | `semitic` | +3.35 | 0.46427 | `semitic` | `latin` |
| `plene` | edge-intact `sigla_db` | `ht_only` | 250 | 27 | 20 | 0.575 | `latin` | -5.59 | 0.67616 | `latin` | `semitic` |
| `plene` | edge-intact `sigla_db` | `non_ht` | 212 | 17 | 23 | 0.425 | `semitic` | +2.82 | 0.48826 | `semitic` | `latin` |
| `plene` | edge-intact `sigla_db` | `drop_libation` | 446 | 61 | 66 | 0.480 | `semitic` | +0.15 | 0.50925 | `latin` | `latin` |

### Exact Sign & Pair Autopsy (Semitic vs Runner-up, `omission`, seed `20261123`)

#### Raw `corpus.json` (Semitic vs `sumerian`)

- Polarity `ll_pol` advantage vs `sumerian`: `+1.361`
- Prefix CV total `ΔLL`: `+21.158` (of which pure vowels `A/E/I/O/U`: `+16.858`)
- Suffix CV total `ΔLL`: `+17.513` (of which pure vowels `A/E/I/O/U`: `+7.929`)

**Top Prefix CV Signs:**

| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |
|---|---|---:|---:|---:|---:|---|
| `I` | True | 5 | 0.0368 | 0.0058 | +9.26 | DA-MA-TE ~ I-DA-MA-TE (containment_1); KI-RA ~ I-KI-RA (containment_1); JA-PA-QA ~ I-NA-JA-PA-QA (containment_2) |
| `WA` | False | 2 | 0.1542 | 0.0058 | +6.57 | NI-MI ~ WA-DU-NI-MI (containment_2); MA-RE ~ WA-TU-MA-RE (containment_2) |
| `PI` | False | 3 | 0.0478 | 0.0058 | +6.33 | TA-JA ~ PI-TA-JA (containment_1); TA-RA ~ PI-TA-RA (containment_1); TE-RI ~ PI-TE-RI (containment_1) |
| `A` | True | 14 | 0.1132 | 0.0751 | +5.74 | KU-MI-NA ~ A-DU-KU-MI-NA (containment_2); KA-RU ~ A-KA-RU (containment_1); KI-RO ~ A-KI-RO (containment_1) |
| `JA` | False | 5 | 0.0123 | 0.0058 | +3.77 | U-TI ~ JA-MA-U-TI (containment_2); DA-RE ~ JA-MI-DA-RE (containment_2); SA-SA-RA-ME ~ JA-SA-SA-RA-ME (containment_1) |
| `SI` | False | 4 | 0.0123 | 0.0058 | +3.01 | DA-RE ~ SI-DA-RE (containment_1); KI-RA ~ SI-KI-RA (containment_1); MI-TA ~ SI-MI-TA (containment_1) |
| `RI` | False | 1 | 0.0669 | 0.0058 | +2.45 | RU-MA ~ RI-RU-MA (containment_1) |
| `TU` | False | 3 | 0.0123 | 0.0058 | +2.26 | PA-JA ~ TU-ME-PA-JA (containment_2); RU-SA ~ TU-RU-SA (containment_1); SU-PU ~ TU-SU-PU (containment_1) |

**Top Suffix CV Signs:**

| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |
|---|---|---:|---:|---:|---:|---|
| `SE` | False | 4 | 0.0309 | 0.0056 | +6.79 | RU-MA-TA ~ RU-MA-TA-SE (containment_1); RU-MA ~ RU-MA-TA-SE (containment_2); U-TA-I-SE ~ U-TA-I-SI (alternation_head3) |
| `TE` | False | 6 | 0.0175 | 0.0056 | +6.79 | I-DA ~ I-DA-MA-TE (containment_2); I-JA ~ I-JA-TE (containment_1); KA-KU ~ KA-KU-NE-TE (containment_2) |
| `RE` | False | 3 | 0.0275 | 0.0056 | +4.75 | DU-RA ~ DU-RA-RE (containment_1); PA-JA ~ PA-JA-RE (containment_1); TE-JA ~ TE-JA-RE (containment_1) |
| `A` | True | 2 | 0.0492 | 0.0056 | +4.33 | I-DA ~ I-DA-A (containment_1); MA-RU ~ MA-RU-A (containment_1) |
| `TA` | False | 8 | 0.0459 | 0.0283 | +3.88 | A-MI ~ A-MI-TA (containment_1); A-RI ~ A-RI-NI-TA (containment_2); DA-I ~ DA-I-PI-TA (containment_2) |
| `TI` | False | 5 | 0.0359 | 0.0169 | +3.75 | DA-KU-SE-NE ~ DA-KU-SE-NE-TI (containment_1); JA-KU ~ JA-KU-TI (containment_1); KA-NA ~ KA-NA-NI-TI (containment_2) |
| `RO` | False | 3 | 0.0192 | 0.0056 | +3.67 | A-DA ~ A-DA-RO (containment_1); KI-DA ~ KI-DA-RO (containment_1); SA-MA ~ SA-MA-RO (containment_1) |
| `I` | True | 2 | 0.0192 | 0.0056 | +2.44 | A-RE ~ A-RE-DA-I (containment_2); MA-RI ~ MA-RI-RE-I (containment_2) |

#### Edge-Intact `sigla_db.json` (Semitic vs `sumerian`)

- Polarity `ll_pol` advantage vs `sumerian`: `-1.784`
- Prefix CV total `ΔLL`: `+14.352` (of which pure vowels `A/E/I/O/U`: `+18.390`)
- Suffix CV total `ΔLL`: `+17.356` (of which pure vowels `A/E/I/O/U`: `+2.311`)

**Top Prefix CV Signs:**

| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |
|---|---|---:|---:|---:|---:|---|
| `I` | True | 6 | 0.0368 | 0.0058 | +11.11 | KI-RA ~ I-KI-RA (containment_1); KU-PI ~ I-KU-PI (containment_1); KU-TA ~ I-KU-TA (containment_1) |
| `WA` | False | 3 | 0.1542 | 0.0058 | +9.85 | O-MI ~ WA-O-MI (containment_1); NI-MI ~ WA-DU-NI-MI (containment_2); MA-RE ~ WA-TU-MA-RE (containment_2) |
| `A` | True | 15 | 0.1132 | 0.0751 | +6.15 | KU-MI-NA ~ A-DU-KU-MI-NA (containment_2); KA-RU ~ A-KA-RU (containment_1); KI-RO ~ A-KI-RO (containment_1) |
| `SI` | False | 4 | 0.0123 | 0.0058 | +3.01 | I-SI ~ SI-I-SI (containment_1); DA-RE ~ SI-DA-RE (containment_1); KI-RA ~ SI-KI-RA (containment_1) |
| `RA` | False | 2 | 0.0259 | 0.0058 | +3.00 | DI-KI ~ RA-O-DI-KI (containment_2); TU-SU ~ RA-NA-TU-SU (containment_2) |
| `RI` | False | 1 | 0.0669 | 0.0058 | +2.45 | RU-MA ~ RI-RU-MA (containment_1) |
| `PI` | False | 1 | 0.0478 | 0.0058 | +2.11 | TA-JA ~ PI-TA-JA (containment_1) |
| `PA` | False | 1 | 0.0341 | 0.0058 | +1.77 | JA-RE ~ PA-JA-RE (containment_1) |

**Top Suffix CV Signs:**

| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |
|---|---|---:|---:|---:|---:|---|
| `SE` | False | 6 | 0.0309 | 0.0056 | +10.19 | DI-KI ~ DI-KI-SE (containment_1); DU-RE-ZA ~ DU-RE-ZA-SE (containment_1); RU-MA-TA ~ RU-MA-TA-SE (containment_1) |
| `RE` | False | 4 | 0.0275 | 0.0056 | +6.33 | A-DU ~ A-DU-RE (containment_1); A-RA ~ A-RA-NA-RE (containment_2); DU-RA ~ DU-RA-RE (containment_1) |
| `RO` | False | 4 | 0.0192 | 0.0056 | +4.89 | A-DA ~ A-DA-RO (containment_1); DI-NA ~ DI-NA-RO (containment_1); KI-DA ~ KI-DA-RO (containment_1) |
| `TI` | False | 5 | 0.0359 | 0.0169 | +3.75 | DA-KU-SE-NE ~ DA-KU-SE-NE-TI (containment_1); JA-KU ~ JA-KU-TI (containment_1); KA-NA ~ KA-NA-NI-TI (containment_2) |
| `TA` | False | 6 | 0.0459 | 0.0283 | +2.91 | A-MI ~ A-MI-TA (containment_1); A-RI ~ A-RI-NI-TA (containment_2); DA-I ~ DA-I-PI-TA (containment_2) |
| `DI` | False | 2 | 0.0242 | 0.0056 | +2.91 | RU-JA ~ RU-JA-TA-DI (containment_2); TA-PI ~ TA-PI-SI-DI (containment_2) |
| `U` | True | 2 | 0.0158 | 0.0056 | +2.06 | A-MI ~ A-MI-DA-U (containment_2); DI-NA ~ DI-NA-U (containment_1) |
| `NE` | False | 5 | 0.0075 | 0.0056 | +1.42 | PA-RA ~ PA-RA-NE (containment_1); PA-TA ~ PA-TA-NE (containment_1); QE-TU ~ QE-TU-NE (containment_1) |

## 5. Audit 4 — Training Cap Sensitivity (`omission`, `seed=20261123`, `n_perm=2000`)

| Train Cap | Corpus | Target | `joint_cv` Win | Target M | Z_M | p_M | `cv_only` Win | `cons_only` Win |
|---|---|---|---|---:|---:|---:|---|---|
| `500` | Linear B (control) | `greek` | `greek` | +371.10 | +2.80 | 0.00200 | `greek` | `anatolian` |
| `500` | Linear A (raw `corpus.json`) | `semitic` | `semitic` | +4.19 | +1.44 | 0.07646 | `semitic` | `semitic` |
| `500` | Linear A (edge-intact `sigla_db`) | `semitic` | `greek` | -8.02 | +0.80 | 0.20940 | `greek` | `latin` |
| `1000` | Linear B (control) | `greek` | `greek` | +630.54 | +2.12 | 0.00950 | `greek` | `anatolian` |
| `1000` | Linear A (raw `corpus.json`) | `semitic` | `semitic` | +27.74 | +1.77 | 0.03548 | `semitic` | `semitic` |
| `1000` | Linear A (edge-intact `sigla_db`) | `semitic` | `semitic` | +8.33 | +1.12 | 0.12994 | `semitic` | `semitic` |
| `2500` | Linear B (control) | `greek` | `greek` | +472.95 | +1.84 | 0.02499 | `greek` | `hattic` |
| `2500` | Linear A (raw `corpus.json`) | `semitic` | `semitic` | +40.03 | +2.64 | 0.00500 | `semitic` | `semitic` |
| `2500` | Linear A (edge-intact `sigla_db`) | `semitic` | `semitic` | +29.92 | +2.53 | 0.00400 | `semitic` | `sumerian` |
| `uncapped` | Linear B (control) | `greek` | `greek` | +353.44 | +2.06 | 0.00500 | `greek` | `hattic` |
| `uncapped` | Linear A (raw `corpus.json`) | `semitic` | `semitic` | +18.36 | +2.39 | 0.00350 | `semitic` | `sumerian` |
| `uncapped` | Linear A (edge-intact `sigla_db`) | `semitic` | `semitic` | +17.33 | +2.50 | 0.00100 | `semitic` | `sumerian` |

### Trained Family Prefix Rates (`p_pre`) Across Caps

| Cap | `anatolian` | `greek` | `hattic` | `hurrian` | `latin` | `semitic` | `sumerian` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `500` | 0.403 (500) | 0.429 (500) | 0.368 (500) | 0.316 (500) | 0.438 (500) | 0.357 (500) | 0.491 (295) |
| `1000` | 0.360 (1000) | 0.421 (1000) | 0.384 (810) | 0.332 (1000) | 0.319 (1000) | 0.315 (1000) | 0.491 (295) |
| `2500` | 0.390 (2500) | 0.355 (2500) | 0.384 (810) | 0.321 (2500) | 0.293 (2500) | 0.393 (2500) | 0.491 (295) |
| `uncapped` | 0.369 (9586) | 0.365 (9953) | 0.384 (810) | 0.318 (2874) | 0.332 (108517) | 0.445 (22416) | 0.491 (295) |
