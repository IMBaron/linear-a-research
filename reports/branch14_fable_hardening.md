# Branch 14 — Fable Statistical Hardening & Confound Audit

- **Seed:** `20261203` | **Pure Python 3.13 stdlib ONLY** | **Zero semantic leakage** | **Prospective blindness intact**
- **Runtime:** `140.18s`

## Executive Verdict Matrix (Survived vs. Weakened Under Confound Controls)

| Task | Prior Finding | Confound / Hardening Test | Hardened Statistic | Verdict |
|---|---|---|---|---|
| 14.1a | Branch 4B.1 strict forward slot order (`S1<..S6`) | Remove all 4 contextual fallback clauses | 31/31 pairs (100.0%), 15/15 docs, `p=0.0002` | **SURVIVED** |
| 14.1b | Branch 13.3 `A-` initial vs. `JA-` medial | Strict left-edge audit + exact CMH by word-family & `(wf, site)` | Pooled strict `p=0.00944`; CMH(wf) `p=0.543533`, `OR_MH=2.2075`; CMH(wf,site) `p=1.0` | **WEAKENED / CONFOUNDED BY WORD FAMILY** |
| 14.2a | Branch 12.3 `KI-RO` 4/5 mult-of-5 roundness (`p=0.0067` uniform) | Empirical HT `>=5` & size-matched `±50%` nulls | HT `>=5` analytic `p=0.03655`; size-matched `p=0.02348` | **WEAKENED (ARTIFACT OF HT ROUND-NUMBER BIAS)** |
| 14.2b | Branch 2 `KU-RO` Full Win / `p2` / `p3` | Exact algebraic & rational enumeration proof | 7/12 SP int close; 2/3 SP frac close; `HT 9a` `2J+E=2` vs `HT 104` `2J=1`; both `H/A` secs damaged | **PROVED-HERE (UNATTAINABLE)** |
| 14.3a | Branch 4B.2 HT->ZA cross-site syntax | Shared 5-class HT-trained CE vs CH Archives & Generic Ledger Null | HT CV `1.2394`b; ZA `1.2274`b (`JSD=0.0174`); CH_Num `2.0712`b (`JSD=0.1874`); GenNull `0.9977`b (`JSD=0.1151`) | **PARTIAL (GENERIC LEDGER EXPLAINS BULK OF 5-CLASS CE; JSD SEPARATES LA)** |
| 14.4a | Branch 4A Seal<->Sign coupling | Whole-seal cluster bootstrap + AMI + equal-wt seal match | Diff `0.1024` (95%CI `[0.0053, 0.2478]`); AMI `0.385923` (95%CI `[0.2435, 0.4216]`); eq-wt `p=0.0002` | **SURVIVED** |
| 14.4b | Branch 4C/8 `pos_r(CH,LA) > pos_r(CH,LB)` & LOOCV | Paired bootstrap/swap on `Δr` + exact Hungarian 1-to-1 | `Δr=0.2213` (95%CI `[-0.0711, 0.5158]`, `p2=0.17378`); 1-to-1 LA↔LB `6/51` (`p=0.0008`), CH↔LA `4/29` (`p=0.0152`) | **Δr NOT SIGNIFICANT (CI CROSSES 0); 1-to-1 LA↔LB SURVIVED** |
| 14.4c | Branch 5.3 Diachronic shift & `KU-RO` tablet area | Site-stratified CMH & OLS `area ~ kuro + n_entries` | Proto=Phaistos `71.43%`, KU-RO=HT `96.97%`; adj OLS `beta=-5.18368` (`p=0.15157`), log-adj `p=0.63587` | **DIACHRONIC CONFOUNDED BY SITE; AREA WEAKENED BY ENTRY COUNT** |
| 14.4d | Branch 13.3 Palaikastro East Crete isogloss | Vessel-level 2×2 (1 count per physical vessel) | Table `[[5, 2], [1, 9]]`, Fisher `p=0.034502`, `OR=22.5` | **SURVIVED** |
| 14.5 | Branches 10 & 13 Votive MDL/Kober (`N=500`) | `N=500` S1/S2 + `S3_FixedFormula` + LB NameHeavy matched | 202Z MDL S2 `p=0.02994`; Core45 dedup MDL S2 `p=0.002`, vs S3 `p=0.87026`; Core45 Kober vs S3 `p=0.10379` | **SEE BREAKDOWN BELOW** |

## Task 14.1: Branch 4B.1 Slot-Circularity Audit & `A-` vs. `JA-` Stratification

### 14.1a Branch 4B.1 Strict Lexical-Identity-Only Audit
- **Original (with 4 contextual fallback clauses):** 45 formula docs, 17 multi-slot core docs, **35/35** (`100.00%`) strict forward pairs, **17/17** strict-order docs.
- **Strict lexical-identity-only (all 4 contextual clauses removed):** 45 formula docs, 15 multi-slot core docs, **31/31** (`100.00%`) strict forward pairs, **15/15** strict-order docs (within-doc 5,000-perm `p = 0.0002`).
- **Changed documents (3):**
  - **APZa2** (Apodoulou): `['S4', 'S5']` -> `['S5']` (dropped: `]NA-SI` (was S4))
  - **PKZa10** (Palaikastro): `['S5', 'S6']` -> `['S5']` (dropped: `SI-[` (was S6))
  - **PKZa8** (Palaikastro): `['S2', 'S3', 'S4', 'S5']` -> `['S2', 'S4']` (dropped: `JA-SA[` (was S3), `I-PI[` (was S5))

### 14.1b Stratified `A-` vs. `JA-` Analysis
- **Left-Edge Audit Counts (N = 37):** `{'CONFIRMED_INITIAL': 14, 'UNKNOWN_LEFT_EDGE': 6, 'CONFIRMED_MEDIAL': 17}` -> Strict positional sample `N = 31` (`UNKNOWN_LEFT_EDGE` excluded).
- **Pooled 2×2 Fisher:** Raw `[[A_init, A_med], [JA_init, JA_med]] = [[15, 6], [3, 13]]`, `p = 0.00255`, `OR = 10.8333` | Strict `[[12, 6], [2, 11]]`, `p = 0.00944`, `OR = 11.0`.
- **Exact Stratified CMH (by Word Family S1, S2, S3):**
  - Raw: `S_obs = 15`, `S_exp = 14.349`, `OR_MH = 2.0122`, exact two-sided `p = 0.59451`, one-sided `p_greater = 0.413333`.
  - Strict: `S_obs = 12`, `S_exp = 11.6484`, `OR_MH = 2.2075`, exact two-sided `p = 0.543533`, one-sided `p_greater = 0.543533`.

| Word Family | Raw 2×2 `[[A_i,A_m],[JA_i,JA_m]]` | Raw Fisher `p` | Strict 2×2 `[[A_i,A_m],[JA_i,JA_m]]` | Strict Fisher `p` | Strict `OR` |
|---|---|---|---|---|---|
| `S1` | `[[13, 1], [1, 0]]` | `1.0` | `[[11, 1], [1, 0]]` | `1.0` | `0.0` |
| `S2` | `[[0, 2], [1, 2]]` | `1.0` | `[[0, 2], [0, 2]]` | `1.0` | `0.0` |
| `S3` | `[[2, 3], [1, 11]]` | `0.191176` | `[[1, 3], [1, 9]]` | `0.505495` | `3.0` |

- **Joint `(word_family, site)`-controlled position test (exact CMH):** `n_informative_strata = 1`, `S_obs = 12`, `S_exp = 0.5`, `OR_MH = inf`, exact two-sided `p = 1.0`.
- **Joint `(word_family, position)`-controlled site test:** Palaikastro vs. Other exact CMH `OR_MH = 5.25`, exact two-sided `p = 0.336174`; Multi-site stratified chi² permutation (10,000 draws) `chi2 = 13.0326`, `p = 0.37766`.

#### Full 37-Row Audited `A-` vs. `JA-` Witness Table

| # | Doc ID | Site | Slot | Prefix | Token | Pos | Edge Class | Reason | Prev Token | Prev Vowel | SigLA Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `APZa1` | Apodoulou | S1 | **JA-** | `JA-TA-I-*301-U-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 2 | `IOZa12` | Iouktas | S3 | **JA-** | `JA-SA-SA-RA-ME` | 1 | `UNKNOWN_LEFT_EDGE` | `preceded_by_lacuna_or_num:[?]-[?]` | `[?]-[?]` | `None` | `None` |
| 3 | `IOZa16` | Iouktas | S3 | **JA-** | `JA-SA-SA-RA-ME` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:]*123` | `]*123` | `None` | `None` |
| 4 | `IOZa2` | Iouktas | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 5 | `IOZa2` | Iouktas | S2 | **JA-** | `JA-DI-KI-TU` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:A-TA-I-*301-WA-JA` | `A-TA-I-*301-WA-JA` | `a` | `None` |
| 6 | `IOZa2` | Iouktas | S3 | **JA-** | `JA-SA-SA-RA-ME` | 2 | `CONFIRMED_MEDIAL` | `preceded_by_word:JA-DI-KI-TU` | `JA-DI-KI-TU` | `u` | `None` |
| 7 | `IOZa3` | Iouktas | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 8 | `IOZa6` | Iouktas | S3 | **JA-** | `JA-SA-SA-RA-ME` | 2 | `CONFIRMED_MEDIAL` | `preceded_by_word:I-NA-TA-I-ZU-DI-SI-KA` | `I-NA-TA-I-ZU-DI-SI-KA` | `a` | `None` |
| 9 | `IOZa7` | Iouktas | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 10 | `IOZa8` | Iouktas | S1 | **A-** | `A-NA-TI-*301-WA-JA` | 0 | `UNKNOWN_LEFT_EDGE` | `kaphtor_trans_left_break` | `<LACUNA_LEFT>` | `None` | `None` |
| 11 | `IOZa9` | Iouktas | S3 | **JA-** | `JA-SA-SA-RA-ME` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 12 | `IOZb10` | Iouktas | S3 | **A-** | `A-SA-SA-RA-ME` | 0 | `UNKNOWN_LEFT_EDGE` | `kaphtor_trans_left_break` | `<LACUNA_LEFT>` | `None` | `None` |
| 13 | `KNZa10` | Knossos | S3 | **JA-** | `JA-SA-SA-RA-MA-NA` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:]TA-NU-MU-TI` | `]TA-NU-MU-TI` | `i` | `[2, 0]` |
| 14 | `KOZa1` | Kophinas | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 15 | `PKZa11` | Palaikastro | S1 | **A-** | `A-TA-I-*301-WA-E` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 16 | `PKZa11` | Palaikastro | S2 | **A-** | `A-DI-KI-TE-TE` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:A-TA-I-*301-WA-E` | `A-TA-I-*301-WA-E` | `e` | `None` |
| 17 | `PKZa11` | Palaikastro | S3 | **A-** | `A-SA-SA-RA-ME` | 5 | `CONFIRMED_MEDIAL` | `preceded_by_word:A-KO-A-NE` | `A-KO-A-NE` | `e` | `None` |
| 18 | `PKZa12` | Palaikastro | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 19 | `PKZa12` | Palaikastro | S2 | **A-** | `A-DI-KI-TE` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:A-TA-I-*301-WA-JA` | `A-TA-I-*301-WA-JA` | `a` | `None` |
| 20 | `PKZa14` | Palaikastro | S3 | **JA-** | `JA-SA-SA` | 1 | `CONFIRMED_MEDIAL` | `preceded_by_word:]-TU-ME-I` | `]-TU-ME-I` | `i` | `None` |
| 21 | `PKZa15` | Palaikastro | S2 | **JA-** | `JA-DI-KI-TE-TE-DU-PU₂-RE` | 0 | `UNKNOWN_LEFT_EDGE` | `kaphtor_trans_left_break` | `<LACUNA_LEFT>` | `None` | `None` |
| 22 | `PKZa27` | Palaikastro | S3 | **JA-** | `JA-SA-SA-RA-ME` | 1 | `UNKNOWN_LEFT_EDGE` | `preceded_by_lacuna_or_num:[…]` | `[…]` | `None` | `None` |
| 23 | `PKZa4` | Palaikastro | S3 | **A-** | `A-SA-SA-RA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 24 | `PKZa8` | Palaikastro | S2 | **JA-** | `JA-DI-KI-TE-TE-*307-PU₂-RE` | 2 | `CONFIRMED_MEDIAL` | `preceded_by_word:PA₃-E` | `PA₃-E` | `e` | `None` |
| 25 | `PKZa8` | Palaikastro | S3 | **JA-** | `JA-SA` | 4 | `CONFIRMED_MEDIAL` | `preceded_by_word:TU-ME-I` | `TU-ME-I` | `i` | `None` |
| 26 | `PLZf1` | Platanos | S3 | **JA-** | `JA-SA-SA-RA-ME` | 3 | `CONFIRMED_MEDIAL` | `preceded_by_word:U-QE-TI` | `U-QE-TI` | `i` | `None` |
| 27 | `POZc1` | Poros Herakleiou | S3 | **A-** | `RI-QE-TI-A-SA-SA-RA` | 0 | `CONFIRMED_MEDIAL` | `fused_compound_after_RI-QE-TI` | `RI-QE-TI` | `i` | `None` |
| 28 | `PRZa1` | Prassa | S3 | **A-** | `A-SA-SA-RA-ME` | 2 | `CONFIRMED_MEDIAL` | `preceded_by_word:SE-TO-I-JA` | `SE-TO-I-JA` | `a` | `None` |
| 29 | `PSZa2` | Psykhro | S3 | **JA-** | `JA-SA-SA-RA-ME` | 3 | `CONFIRMED_MEDIAL` | `preceded_by_word:[…]-JA-(TI/E)` | `[…]-JA-(TI/E)` | `e` | `[0, 0]` |
| 30 | `SYZa1` | Syme | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `UNKNOWN_LEFT_EDGE` | `kaphtor_trans_left_break` | `<LACUNA_LEFT>` | `None` | `None` |
| 31 | `SYZa2` | Syme | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 32 | `SYZa3` | Syme | S1 | **A-** | `A-TA-I-*301-WA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 33 | `SYZa4` | Syme | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 34 | `SYZa8` | Syme | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 35 | `TLZa1` | Troullos | S1 | **A-** | `A-TA-I-*301-WA-JA` | 0 | `CONFIRMED_INITIAL` | `pos0_intact_left_margin` | `<START>` | `None` | `None` |
| 36 | `TLZa1` | Troullos | S3 | **JA-** | `JA-SA-SA-RA-ME` | 2 | `CONFIRMED_MEDIAL` | `preceded_by_word:O-SU-QA-RE` | `O-SU-QA-RE` | `e` | `None` |
| 37 | `ZAZb3` | Zakros | S1 | **A-** | `A-TA-I-*301-DE-KA` | 5 | `CONFIRMED_MEDIAL` | `preceded_by_word:A-SE` | `A-SE` | `e` | `None` |

## Task 14.2: `KI-RO` Empirical Round-Number Null & Formal `KU-RO` Attainability Proof

### 14.2a `KI-RO` Empirical Null (Haghia Triada Administrative Integers)
- **HT Clean Integers (`>=1`):** `n = 786`, mult-of-5 = `27.23%`, mult-of-10 = `17.68%`.
- **HT Clean Integers (`>=5`):** `n = 422`, mult-of-5 = `50.71%`, mult-of-10 = `32.94%` (`>=10`: `n = 294`, mult-of-10 = `47.28%`).

| Null Model | Single-Pair `p_hit` (mod 5) | Analytic `P(>=4/5)` | MC 10k `P(>=4/5)` | Single-Pair `p_hit` (mod 10) | Analytic `P(>=2/5)` | MC 10k `P(>=2/5)` |
|---|---|---|---|---|---|---|
| Uniform mod-10 shift (Branch 12) | `0.2` | `0.00672` | — | `0.1` | `0.08146` | — |
| Empirical HT `>= 1` | `0.18194` | `0.00468` | `0.005` | `0.07606` | `0.04954` | `0.0529` |
| Empirical HT `>= 5` | `0.31437` | `0.03655` | `0.035` | `0.17039` | `0.20346` | `0.1997` |
| Size-Matched HT (`±50%`) | `0.28884` (mean) | `0.02348` | `0.0238` | `0.13904` (mean) | `0.13678` | `0.1341` |

### 14.2b Formal `KU-RO` Attainability Proof (`PROVED-HERE`)
- **Partition:** 45 sections = 15 `SP` (12 integer-only + 3 fraction-dependent) + 30 damaged.
- **Integer-Only `SP` Sections:** 7/12 close; 5/12 fail to close (immune to any fraction table):
  - `HT118#col_main`: item_sum=35, total=30, discrepancy=-5
  - `HT119#sec1`: item_sum=159, total=160, discrepancy=+1
  - `HT88#sec1`: item_sum=39, total=6, discrepancy=-33
  - `HT94a#sec1`: item_sum=111, total=110, discrepancy=-1
  - `ZA15b#sec1`: item_sum=3, total=78, discrepancy=+75
- **Fraction-Dependent `SP` Sections:** 2/3 already close under all 4 standard tables (`HT104#sec1`, `HT123+124a#col_OLIV`); sole non-closer is `HT9a#sec1`.
- **Algebraic Impossibility on `HT 9a#sec1`:** `2*J + 1*E = 2` vs. `HT 104#sec1` `2*J = 1  ==>  J = 1/2` -> implied `E = 1`. Exact rational enumeration (`den <= 60`): `0` solutions in `0 < E < J <= 1/2`, and `0` joint solutions closing both `HT 9a` and `HT 104` in `0 < E < J < 1`.
- **`p2` (`H`/`A` Discrimination):** Both `H`/`A`-bearing sections (`HT123+124a#col_*308`, `HT123+124b#sec1`) have `strictly_preserved = False` (`all_ha_sections_damaged = True`).
- **Formal Verdict:** **`PROVED-HERE`** — Relative to the pinned Kaphtor/Navarre/SigLA corpora, Full Win (>=11/12 or >=15/15 SP), p2 (SP H/A discrimination), and p3 (fraction-value fitting gain on SP sections) on linear-a-kuro-arithmetic are mathematically unattainable by fraction-value fitting.

## Task 14.3: Generic-Ledger Controls (Branch 4B.2 Syntax & Branch 12 / LB Twins)

### 14.3a Shared 5-Class (`{WORD, NUMERAL, FRACTION, LOGOGRAM, DIVIDER}`) HT-Trained Syntax
- **HT 5-Fold Object-Grouped CV (5-class):** Bigram CE = `1.2394` bits/tok, Trigram CE = `1.2095` bits/tok.
- **Reference 11-Class HT->ZA:** HT CV Bigram CE = `1.6696`, ZA Bigram CE = `1.5682`, JSD = `0.068` bits.

| Target Corpus | Docs | Tokens | HT-Trained Bigram CE | HT-Trained Trigram CE | Shuffled 5k Mean CE | `Z` vs Shuffled | `p` vs Shuffled | Transition JSD vs HT |
|---|---|---|---|---|---|---|---|---|
| `Zakros_LA` | 37 | 500 | `1.2274` | `1.2087` | `4.2074` | `-20.25` | `0.0002` | `0.0174` |
| `CH_Archives_All` | 79 | 599 | `1.9948` | `1.927` | `4.175` | `-17.17` | `0.0002` | `0.1928` |
| `CH_Archives_NumeralBearing` | 57 | 520 | `2.0712` | `2.0299` | `4.2556` | `-16.06` | `0.0002` | `0.1874` |
| `Generic_Alternating_Ledger_Null` | 148 | 1962 | `0.9977` | `1.0955` | `4.207` | `-45.57` | `0.0002` | `0.1151` |

### 14.3b CH Archival Numerals vs. Linear A Haghia Triada
- **CH Archival (`category=='archives'`):** `n = 104`, `==1`: `22.12%`, mult-of-5 (all): `50.96%` (among `>=5`: `70.67%`, `n=75`), mult-of-10 (all): `47.12%` (among `>=10`: `68.06%`, `n=72`).
- **LA Haghia Triada Tablets:** `n = 786`, `==1`: `23.79%`, mult-of-5 (all): `27.23%` (among `>=5`: `50.71%`, `n=422`), mult-of-10 (all): `17.68%` (among `>=10`: `47.28%`, `n=294`).

### 14.3c Linear B Syllabic Twins (Size-Equalized `N = 717` Tokens, Miller-Madow Bias-Corrected)

| Corpus | Total Tokens | Total Types | `H_final` (Raw, Eq-N) | `H_final` (Miller-Madow, Eq-N) | `H_init` (MM, Eq-N) | `TTR` (Eq-N) |
|---|---|---|---|---|---|---|
| `LA_Admin_SigLA` | 717 | 492 | `5.522` | `5.6005` | `5.218` | `0.6862` |
| `LA_Admin_Kaphtor` | 875 | 578 | `5.5199` | `5.5964` | `5.4519` | `0.6867` |
| `LB_NameHeavy_KNAs_KNV_PYAn_PYJn_PYCn` | 1105 | 633 | `4.4417` | `4.4856` | `4.8896` | `0.6216` |
| `LB_Full_DAMOS` | 7881 | 2905 | `4.8119` | `4.8639` | `5.0785` | `0.6475` |
| `LB_NonNameHeavy` | 6776 | 2432 | `4.8213` | `4.8737` | `5.0663` | `0.6167` |

## Task 14.4: Confound Controls (Branches 4A, 4C/8, 5.3, and 13.3)

### 14.4a Branch 4A Seal <-> Sign Cluster Resampling & AMI
- **Observed (`n=266` docs across `45` multi-impression CMS seals):** Within-seal match = `0.1814`, Between-seal (same site+support) = `0.0791`, Diff = `0.1024`, Equal-weight per-seal match = `0.25`.
- **Information-Theoretic Coupling:** Raw `NMI = 0.705545`, Exact **`AMI = 0.385923`** (`MI = 3.658234` bits, `E[MI] = 2.698738` bits).
- **Whole-Seal Cluster Bootstrap (5,000 draws):** Diff 95% CI = `[0.0053, 0.2478]`, AMI 95% CI = `[0.2435, 0.4216]`.
- **Within-(Site, Support) Deposit Permutation (5,000 draws):** Equal-weight per-seal match `p = 0.0002` (null mean `0.0703`), Diff `p = 0.0002`, AMI `p = 0.0002`.

### 14.4b Branch 4C/8 Direct Contrast `Δr` & Exact Hungarian 1-to-1 Assignment

| Anchor Set | `k` Shared | `pos_r(CH, LA)` | `pos_r(CH, LB)` | `Δr` | Paired Bootstrap 95% CI | Paired Swap `p` (2-sided) |
|---|---|---|---|---|---|---|
| `FMV_2022_HIGH_SigLA` | 16 | `0.408` | `0.2348` | `0.1732` | `[-0.2442, 0.5454]` | `0.42226` |
| `Full_1to1_SigLA` | 27 | `0.3515` | `0.1302` | `0.2213` | `[-0.0711, 0.5158]` | `0.17378` |
| `Full_1to1_Kaphtor` | 28 | `0.3641` | `0.1565` | `0.2076` | `[-0.0871, 0.503]` | `0.20038` |

| Hungarian 1-to-1 Assignment Benchmark | `k` | 1-to-1 Hits (Acc) | Unconstrained Top-1 | Unconstrained Top-5 | Perm `p` (5k) | Surviving 1-to-1 Pairs |
|---|---|---|---|---|---|---|
| `LA_LB_F_joint_cal` | 51 | **6/51** (`0.1176`) | `5/51` | `15/51` | `0.0008` | `a->a, pa->pa, pu->pu, pu2->pu2, ri->ri, ta2->ta2` |
| `LA_LB_F_joint_equal` | 51 | **6/51** (`0.1176`) | `6/51` | `15/51` | `0.001` | `a->a, pa->pa, pu->pu, pu2->pu2, ri->ri, ta2->ta2` |
| `CH_LA_FMV_HIGH_F_joint_cal` | 16 | **3/16** (`0.1875`) | `2/16` | `6/16` | `0.07918` | `031->AB27, 042->AB08, 043->AB01` |
| `CH_LA_FMV_HIGH_F_joint_cal_plus_sup` | 16 | **3/16** (`0.1875`) | `2/16` | `6/16` | `0.07978` | `031->AB27, 042->AB08, 043->AB01` |
| `CH_LA_Full_1to1_F_joint_cal` | 29 | **4/29** (`0.1379`) | `3/29` | `4/29` | `0.0188` | `031->AB27, 042->AB08, 043->AB01, 095->AB60` |
| `CH_LA_Full_1to1_F_joint_cal_plus_sup` | 29 | **4/29** (`0.1379`) | `3/29` | `5/29` | `0.0152` | `031->AB27, 042->AB08, 043->AB01, 095->AB60` |

### 14.4c Branch 5.3 Site-vs.-Period Confounding & `KU-RO` Area Entry-Count OLS
- **Site Dominance:** `71.43%` of Protopalatial docs are from **Phaistos**; `96.97%` of dated `KU-RO` docs are from **Haghia Triada**.
- **Within-Site Exact CMH (Protopalatial vs. LM IB):** Ligature rate unstratified `p = 0.162387` -> site-stratified CMH (`1` informative sites) `p = 1.0`, `OR_MH = inf`.
- **Within-Site Exact CMH (`KU-RO`, Protopalatial vs. LM IB):** Unstratified `p = 1.0` -> site-stratified CMH (`0` informative sites) `p = 1.0`, `OR_MH = None`.
- **Tablet Area OLS (`n = 349` physical tablets, `28` `KU-RO`):**
  - Unadjusted `area ~ has_kuro`: `beta = 18.4636` cm², `t = 4.3832`, Freedman-Lane `p = 0.0002` (`R² = 0.0525`).
  - Adjusted `area ~ has_kuro + n_entries`: `beta_kuro = -5.18368` cm², `t = -1.4364`, Freedman-Lane `p = 0.15157` (`R² = 0.4341`).
  - Adjusted `log(area) ~ has_kuro + log(n_entries + 1)`: `beta_kuro = -0.06171`, `t = -0.4668`, Freedman-Lane `p = 0.63587` (`R² = 0.5397`).

### 14.4d Branch 13.3 Vessel-Level Palaikastro Isogloss Test
- **Physical Vessels (`n = 17`, 0 vessels with conflicting East+Central variants):** Table `[[PK_East, PK_Cent], [Other_East, Other_Cent]] = [[5, 2], [1, 9]]`, Fisher exact two-sided **`p = 0.034502`**, `OR = 22.5`.

## Task 14.5: `N = 500` Null Hardening of Branches 10 & 13 + New Controls

| Corpus / Test | Metric | Null | Observed | Null Mean ± SD | `Z` | Best Control | Controls >= Obs | Exact `p` |
|---|---|---|---|---|---|---|---|---|
| `LA_Kaphtor_Votive_202Z` | MDL bits/word | S2 | `1.5438` | `1.04 ± 0.2311` | `2.181` | `1.721` | `14/500` | `0.02994` |
| `LA_Kaphtor_Votive_202Z` | Kober 2×2 | S2 | `3.0` | `0.796 ± 1.1938` | `1.846` | `8.0` | `45/500` | `0.09182` |
| `Core_Libation_45_DEDUP` | MDL bits/word | S2 | `3.3233` | `1.5879 ± 0.4554` | `3.811` | `3.0029` | `0/500` | `<= 0.0020` (`0.002`) |
| `Core_Libation_45_DEDUP` | Kober 2×2 | S2 | `1.0` | `0.06 ± 0.254` | `3.7` | `2.0` | `28/500` | `0.05788` |
| `LA_Admin_SigLA_Matched` | MDL bits/word | S2 | `1.7602` | `1.6253 ± 0.1917` | `0.704` | `2.3202` | `123/500` | `0.2475` |
| `LA_Admin_SigLA_Matched` | Kober 2×2 | S2 | `12.0` | `23.344 ± 8.0209` | `-1.414` | `58.0` | `477/500` | `0.95409` |
| `LB_NameHeavy_Matched` | MDL bits/word | S2 | `2.073` | `1.5562 ± 0.1953` | `2.646` | `2.1856` | `2/500` | `0.00599` |
| `LB_NameHeavy_Matched` | Kober 2×2 | S2 | `3.0` | `5.554 ± 3.1526` | `-0.81` | `19.0` | `425/500` | `0.8503` |
| `LB_General_Matched` | MDL bits/word | S2 | `1.8889` | `1.4823 ± 0.1923` | `2.115` | `2.1158` | `13/500` | `0.02794` |
| `LB_General_Matched` | Kober 2×2 | S2 | `50.0` | `11.362 ± 5.0674` | `7.625` | `33.0` | `0/500` | `<= 0.0020` (`0.002`) |
| `Core_Libation_45_TOKENS` | MDL bits/tok | S2_Zipf | `0.6329` | `0.7493 ± 0.2918` | `-0.399` | `1.6546` | `316/500` | `0.63273` |
| `Core_Libation_45_DEDUP` | MDL bits/word | S3_FixedFormula | `3.3233` | `4.0549 ± 0.6251` | `-1.17` | `6.2836` | `435/500` | `0.87026` |
| `Core_Libation_45_DEDUP` | Kober 2×2 | S3_FixedFormula | `1.0` | `0.108 ± 0.3295` | `2.707` | `2.0` | `51/500` | `0.10379` |
| `Core_Libation_45_TOKENS` | MDL bits/tok | S3_FixedFormula | `0.6329` | `1.5478 ± 0.6289` | `-1.455` | `3.6772` | `467/500` | `0.93413` |

## Task 14.6: Upstream Pin Audit

- **`plasma-ai/kaphtor@4bab6316`** (2026-12-03): Untagged post-v1.3.1 commit (NOT a v1.3.2 release tag). Resolves cleanly; zero .py changes in models/language-id-kernel/ through v1.4.0 (2ab2a62e, 2026-12-06).
- **`Navarre-AI/linear-a@f787aeba`** (2026-12-01): Current master HEAD. Supersedes the 2026-10-15 snapshot; zero unpinned drift.
