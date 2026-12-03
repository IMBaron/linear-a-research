# Branch 4A: Linear A Distributional Role Induction & CMS Seal Motif Atlas

**Methodological Guardrails:** 100% language-free distributional & structural analysis (pure Python 3.13 stdlib, deterministic seed `20261203`). Sources strictly limited to `data/pinned/kaphtor_corpus.json`, `data/pinned/kaphtor_sigla_db.json`, and `data/pinned/navarre_corpus.json`.

## Task 4A.1 — Unsupervised Functional Role Induction & Masked-Slot Prediction

- **Corpus:** 1719 inscriptions across 1616 unique physical objects (`parent_object`).
- **Vocabulary:** 55 recurring clean multi-sign Linear A word types (`freq >= 3`, 294 total occurrences).
- **Feature Space:** 32 language-free distributional features (6 support buckets, 4 positional buckets, 9 left-neighbor classes, 9 right-neighbor classes weighted by PPMI + 4 normalized site/scribe dispersion features, L2-normalized onto the unit sphere).

### 1. Model Selection (Cosine Spherical k-Means, 100 Restarts)

| k | Avg Cosine Silhouette | Total Cosine Objective | Cluster Sizes |
|---:|---:|---:|---|
| 4 | 0.2505 | 37.13 | `{0: 15, 1: 10, 2: 21, 3: 9}` |
| 5 | 0.2982 | 39.29 | `{0: 4, 1: 16, 2: 20, 3: 7, 4: 8}` |
| 6 **(selected)** | 0.3177 | 41.08 | `{0: 13, 1: 16, 2: 4, 3: 7, 4: 7, 5: 8}` |

### 2. Induced Functional Roles (k = 6)

- **Cluster 0 — Numeral-Framed Tablet Entries & Totals** (13 types, 87 occs)
  - Distinguishing features: `L:numeral` (+0.51), `R:numeral` (+0.47), `L:word` (+0.22), `disp:scribe_entropy_norm` (+0.18)
  - Representative words: `KU-RO` (36), `KU-PA3-NU` (8), `DA-RE` (7), `MA-DI` (6), `MI-NU-TE` (4), `QA-*310-I` (4), `TA-NA-TI` (4), `DI-DE-RU` (3)
- **Cluster 1 — Stone-Vessel & Divider-Framed Formulaic Sign-Groups** (16 types, 73 occs)
  - Distinguishing features: `R:word` (+1.22), `R:divider` (+0.69), `pos:doc_initial` (+0.61), `sup:stone_vessel` (+0.58)
  - Representative words: `A-TA-I-*301-WA-JA` (10), `A-DU` (7), `KA-PA` (6), `SI-RU-TE` (6), `DI-NA-U` (6), `JA-SA-SA-RA-ME` (5), `I-PI-NA-MA` (4), `JE-DI` (4)
- **Cluster 2 — Nodule Standalone & Sealed Sign-Groups** (4 types, 23 occs)
  - Distinguishing features: `pos:standalone` (+3.96), `sup:nodule` (+3.94), `disp:scribe_entropy_norm` (+0.01), `sup:metal` (+0.00)
  - Representative words: `I-RA2` (8), `SI-KA` (6), `DA-KA` (5), `*86-RO` (4)
- **Cluster 3 — Roundel & Initial Transaction-Sign Headers** (7 types, 22 occs)
  - Distinguishing features: `R:transaction_sign` (+2.67), `sup:roundel` (+1.43), `pos:doc_initial` (+0.84), `R:divider` (+0.44)
  - Representative words: `I-DA` (4), `A-MA` (3), `DU-RE-ZA-SE` (3), `DA-QE-RA` (3), `*188-DU` (3), `KA-KU-PA` (3), `TE-RI` (3)
- **Cluster 4 — Commodity-Linked & Transaction-Framed Headers** (7 types, 48 occs)
  - Distinguishing features: `L:transaction_sign` (+1.47), `R:ag_commodity_logo` (+0.84), `L:ag_commodity_logo` (+0.75), `disp:scribe_entropy_norm` (+0.20)
  - Representative words: `SA-RA2` (20), `SA-RU` (6), `KU-PA` (5), `KU-NI-SU` (5), `SA-RO` (4), `DA-SI-*118` (4), `DA-ME` (4)
- **Cluster 5 — Fraction-Preceded Accounting & Roster Entries** (8 types, 41 occs)
  - Distinguishing features: `L:fraction` (+1.60), `R:vessel_logo` (+0.51), `R:numeral` (+0.36), `R:personnel_logo` (+0.34)
  - Representative words: `KI-RO` (15), `*306-TU` (4), `PA-JA-RE` (4), `SA-MA` (4), `DA-RI-DA` (4), `KI-RE-TA-NA` (4), `U-*325-ZA` (3), `TA-I-AROM` (3)

### 3. Quantitative Validation: Structural Anchors & 5-Fold Object-Grouped CV

- **Anchor Group Recovery (`n = 13` recurring anchor words):** **Purity = 0.6154**, **NMI = 0.4652**.
  - Present anchor sets: `accounting_ops`: ['KI-RO', 'KU-RO']; `transaction_headers`: ['A-DU', 'KA-PA', 'SA-RA2']; `libation_formula`: ['A-TA-I-*301-WA-JA', 'I-PI-NA-MA', 'JA-SA-SA-RA-ME', 'SI-RU-TE']; `vir_roster` (`>=2` VIR docs & `>=30%`): ['DA-RE', 'DA-RI-DA', 'PA3-NI-NA', 'QA-QA-RU'].
  - *Transparency note on `vessels`:* All 5 vessel anchor words (SU-PU, PA-TA-QE, QA-PA3, KA-RO-PA3, SU-PA3-RA) appear as hapax vessel-ligature labels on HT31 (freq=1), so 0/5 reach freq>=3.
  - Broad `vir_roster` sensitivity (`>=1` VIR doc, `n = 23`): Purity = 0.6522, NMI = 0.3163.

- **5-Fold Object-Grouped CV Masked-Slot Prediction (`NUMERAL_OR_FRAC, LOGOGRAM, WORD, END_OR_OTHER`):**
  - **All test clean-word occurrences (`n = 1060`):** Induced cluster accuracy = **0.4557** vs. majority-class baseline **0.4349** (**+2.08 pp**) and word-length baseline **0.4123** (**+4.34 pp**). 5,000-draw label-permutation `p` = **0.000200** (null mean = 0.4113).
  - **Recurring/seen-in-train test occurrences (`n = 252`):** Induced cluster accuracy = **0.5278** vs. majority-class **0.4405** (**+8.73 pp**) and word-length **0.4484**. 5,000-draw label-permutation `p` = **0.000200**.

### 4. Top 25 Unclassified High-Centrality Sign-Groups

| Rank | Sign-Group | Induced Functional Role | Freq | Sites | Site Entropy | Centroid Cos | Top 3 Distinguishing Features |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | `KU-PA3-NU` | Numeral-Framed Tablet Entries & Totals | 8 | 2 | 0.544 | 0.821 | L:word (1.73); L:numeral (0.89); R:numeral (0.88) |
| 2 | `I-RA2` | Nodule Standalone & Sealed Sign-Groups | 8 | 1 | 0.000 | 0.998 | sup:nodule (4.35); pos:standalone (4.35); disp:scribe_entropy_norm (0.98) |
| 3 | `MA-DI` | Numeral-Framed Tablet Entries & Totals | 6 | 2 | 0.650 | 0.731 | R:transaction_sign (1.76); disp:scribe_entropy_norm (1.00); L:numeral (0.82) |
| 4 | `PA-JA-RE` | Fraction-Preceded Accounting & Roster Entries | 4 | 2 | 0.811 | 0.900 | L:fraction (1.73); R:numeral (1.07); disp:scribe_entropy_norm (1.00) |
| 5 | `SA-MA` | Fraction-Preceded Accounting & Roster Entries | 4 | 2 | 0.811 | 0.884 | L:fraction (1.82); disp:scribe_entropy_norm (1.00); L:divider (0.82) |
| 6 | `KU-PA` | Commodity-Linked & Transaction-Framed Headers | 5 | 3 | 0.960 | 0.651 | R:fraction (2.56); L:transaction_sign (2.14); sup:nodule (1.03) |
| 7 | `I-DA` | Roundel & Initial Transaction-Sign Headers | 4 | 3 | 0.946 | 0.780 | R:transaction_sign (2.76); sup:stone_vessel (2.61); pos:standalone (1.76) |
| 8 | `SI-KA` | Nodule Standalone & Sealed Sign-Groups | 6 | 1 | 0.000 | 1.000 | sup:nodule (4.35); pos:standalone (4.35); disp:scribe_entropy_norm (0.81) |
| 9 | `SA-RU` | Commodity-Linked & Transaction-Framed Headers | 6 | 1 | 0.000 | 0.915 | L:transaction_sign (1.88); disp:scribe_entropy_norm (0.92); R:numeral (0.81) |
| 10 | `A-SE` | Stone-Vessel & Divider-Framed Formulaic Sign-Groups | 4 | 2 | 0.811 | 0.709 | L:word (2.92); R:word (2.92); L:transaction_sign (2.66) |
| 11 | `DA-KA` | Nodule Standalone & Sealed Sign-Groups | 5 | 1 | 0.000 | 1.000 | sup:nodule (4.35); pos:standalone (4.35); disp:scribe_entropy_norm (0.72) |
| 12 | `A-MA` | Roundel & Initial Transaction-Sign Headers | 3 | 3 | 1.000 | 0.829 | R:transaction_sign (3.35); pos:standalone (2.35); sup:stone_vessel (2.19) |
| 13 | `*86-RO` | Nodule Standalone & Sealed Sign-Groups | 4 | 1 | 0.000 | 0.995 | sup:nodule (4.35); pos:standalone (4.35); disp:site_count_log (0.39) |
| 14 | `*21F-*118` | Stone-Vessel & Divider-Framed Formulaic Sign-Groups | 3 | 2 | 0.918 | 0.673 | R:divider (1.46); L:divider (1.27); disp:scribe_entropy_norm (1.00) |
| 15 | `*306-TU` | Fraction-Preceded Accounting & Roster Entries | 4 | 1 | 0.000 | 0.906 | L:fraction (1.73); R:numeral (1.07); L:numeral (0.67) |
| 16 | `TE-RI` | Roundel & Initial Transaction-Sign Headers | 3 | 3 | 1.000 | 0.598 | pos:doc_final (3.46); L:transaction_sign (2.88); R:transaction_sign (2.76) |
| 17 | `SA-RO` | Commodity-Linked & Transaction-Framed Headers | 4 | 1 | 0.000 | 0.871 | L:transaction_sign (2.56); R:ag_commodity_logo (1.19); disp:site_count_log (0.39) |
| 18 | `DI-NA-U` | Stone-Vessel & Divider-Framed Formulaic Sign-Groups | 6 | 2 | 0.650 | 0.342 | sup:clay_vessel (5.53); R:fraction (2.36); R:word (2.20) |
| 19 | `DA-SI-*118` | Commodity-Linked & Transaction-Framed Headers | 4 | 1 | 0.000 | 0.826 | L:transaction_sign (2.46); R:numeral (1.07); disp:scribe_entropy_norm (0.95) |
| 20 | `JE-DI` | Stone-Vessel & Divider-Framed Formulaic Sign-Groups | 4 | 1 | 0.000 | 0.821 | R:word (3.03); pos:doc_initial (1.91); R:ag_commodity_logo (1.40) |
| 21 | `MI-NU-TE` | Numeral-Framed Tablet Entries & Totals | 4 | 1 | 0.000 | 0.795 | R:ag_commodity_logo (1.19); disp:scribe_entropy_norm (0.95); L:numeral (0.76) |
| 22 | `KU-NI-SU` | Commodity-Linked & Transaction-Framed Headers | 5 | 1 | 0.000 | 0.593 | R:ag_commodity_logo (1.85); L:divider (1.48); disp:scribe_entropy_norm (1.00) |
| 23 | `DI-DE-RU` | Numeral-Framed Tablet Entries & Totals | 3 | 1 | 0.000 | 0.942 | L:numeral (1.08); R:numeral (1.07); disp:scribe_entropy_norm (0.92) |
| 24 | `SI-PI-KI` | Numeral-Framed Tablet Entries & Totals | 3 | 1 | 0.000 | 0.942 | L:numeral (1.08); R:numeral (1.07); disp:scribe_entropy_norm (0.92) |
| 25 | `U-*325-ZA` | Fraction-Preceded Accounting & Roster Entries | 3 | 1 | 0.000 | 0.925 | L:fraction (2.14); R:numeral (1.07); L:numeral (0.50) |

## Task 4A.2 — First Systematic Linear A Word/Sign ↔ CMS Seal Motif Atlas

- **Sealed Corpus:** 305 sealed documents in `kaphtor_sigla_db.json` (296 with readable incised Linear A words or standalone signs; 9 unreadable/unincised).
- **CMS Seals:** 78 canonical CMS seal IDs (after normalizing 4 `CMS V Supp. 1A` comma variants from 82 raw strings); **45 multi-impression seals** (`n_docs >= 2` with readable incised text/signs, covering 266 documents).

### 1. Within-CMS vs. Between-CMS Inscription Exact-Match & Stratified Permutation Test

- **Within-CMS-seal exact-match rate:** **18.14%** (1962 pairs)
- **Between-CMS-seal exact-match rate (global):** **2.75%** (33283 pairs; **6.61×** enrichment)
- **Between-CMS-seal exact-match rate (same `(site, support)` stratum):** **7.91%** (**2.29×** enrichment)
- **5,000-draw `(site, support)`-stratified permutation test:** null mean = 8.60% ± 0.98%, **`z` = 9.72**, **`p` = 0.000200**.
- **Exact NMI(`cms_id`; `primary_incised_token`):** **0.7055** (multi-impression seals; null mean = 0.5833 ± 0.0078, **`z` = 15.59**, **`p` = 0.000200**); **0.7308** across all 296 readable sealed docs.

### 2. Top High-Lift `(CMS Seal / Motif, Linear A Word or Sign)` Associations

| CMS Seal | Motif | Site | Linear A Token | Co-oc / Seal Docs | P(Tok\|CMS) | Lift | Fisher `p` |
|---|---|---|---|---:|---:|---:|---:|
| `CMS V Supp. 1A no. 156` | cow licking suckling calf | Khania | `A606` | 8/12 | 0.67 | 19.73× | 1.635e-11 |
| `CMS II,6 no. 110` | bird flying right | Haghia Triada | `*301` | 14/22 | 0.64 | 6.28× | 9.000e-11 |
| `CMS II,6 no. 117` | waterbird | Haghia Triada | `KU` | 9/9 | 1.00 | 9.25× | 6.598e-10 |
| `CMS V Supp. 1A no. 158` | two goat heads | Khania | `A411B` | 6/19 | 0.32 | 11.68× | 7.912e-07 |
| `CMS V 236; V Supp. 1A no. 144, 163` | 2 lions lying down | Khania | `O` | 5/8 | 0.62 | 13.21× | 5.663e-06 |
| `CMS II,6 no. 101` | two griffins | Haghia Triada | `KU` | 6/7 | 0.86 | 7.93× | 6.597e-06 |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `I-RA2` | 7/44 | 0.16 | 5.89× | 7.402e-06 |
| `CMS V Supp. 1A no. 168` | waterbird and nautilus | Khania | `AB86` | 3/6 | 0.50 | 37.00× | 1.855e-05 |
| `CMS V Supp. 1A no. 164` | griffin lying down | Khania | `A338` | 2/2 | 1.00 | 148.00× | 2.290e-05 |
| `CMS V Supp. 1A no. 169` | butterfly | Khania | `AB164D` | 4/16 | 0.25 | 14.80× | 2.808e-05 |
| `CMS V Supp. 1A no. 158` | two goat heads | Khania | `A568` | 4/19 | 0.21 | 12.46× | 5.929e-05 |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `DA-KA` | 5/44 | 0.11 | 6.73× | 5.933e-05 |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `SI-KA` | 5/44 | 0.11 | 6.73× | 5.933e-05 |
| `CMS V Supp. 1A no. 165` | bird flying right | Khania | `AB164A` | 2/2 | 1.00 | 98.67× | 6.871e-05 |
| `CMS V Supp. 1A no. 162` | lion scratching | Khania | `A645` | 2/3 | 0.67 | 98.67× | 6.871e-05 |

### 3. Coarse Iconographic Motif Category × Top Incised Linear A Signs/Words

| Motif Category | Readable Docs | `KU` | `*301` | `ZE` | `O` | `SI` | `A606` | `I-RA2` | `A411B` | `A707` | `RO` | `DA-KA` | `SI-KA` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `bull` | 25 | 1 | 1 | 0 | 0 | 0 | 8 | 0 | 0 | 2 | 0 | 0 | 0 |
| `lion` | 34 | 0 | 2 | 2 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `griffin` | 12 | 6 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `human` | 98 | 13 | 8 | 4 | 0 | 8 | 0 | 8 | 0 | 1 | 0 | 5 | 5 |
| `goat_agrimi` | 21 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 |
| `bird` | 50 | 10 | 14 | 5 | 0 | 0 | 0 | 0 | 0 | 1 | 4 | 0 | 0 |
| `bucranium_animal` | 39 | 2 | 2 | 7 | 0 | 2 | 2 | 0 | 2 | 0 | 1 | 0 | 0 |
| `geometric_floral` | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| `other` | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |

**Top Statistically Enriched Motif-Category × Sign/Word Pairs (`Fisher p < 0.05`):**

- `lion` ↔ `O`: 14/34 docs (lift **8.71×**, Fisher `p` = `4.184e-15`)
- `bull` ↔ `A606`: 8/25 docs (lift **9.47×**, Fisher `p` = `3.289e-08`)
- `goat_agrimi` ↔ `A411B`: 6/21 docs (lift **10.57×**, Fisher `p` = `1.563e-06`)
- `bird` ↔ `*301`: 14/50 docs (lift **2.76×**, Fisher `p` = `5.153e-05`)
- `goat_agrimi` ↔ `A568`: 4/21 docs (lift **11.28×**, Fisher `p` = `9.103e-05`)
- `human` ↔ `I-RA2`: 8/98 docs (lift **3.02×**, Fisher `p` = `0.00012`)
- `griffin` ↔ `KU`: 6/12 docs (lift **4.62×**, Fisher `p` = `0.00058`)
- `bucranium_animal` ↔ `AB164D`: 4/39 docs (lift **6.07×**, Fisher `p` = `0.00119`)
- `human` ↔ `SI`: 8/98 docs (lift **2.42×**, Fisher `p` = `0.00278`)
- `human` ↔ `DA-KA`: 5/98 docs (lift **3.02×**, Fisher `p` = `0.00371`)
