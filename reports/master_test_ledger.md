# Master Test Ledger (Branches 1–16) — Global BH-FDR & V3R1T4S Kit Labels

**Generated (UTC):** `2026-12-06T21:42:03Z`  
**Total Logged Tests:** `40` (`7` Confirmatory, `4` Positive Controls, `29` Exploratory)  
**Exploratory Surviving Global BH-FDR (`q_global < 0.05`):** `17 / 29` (`q_global < 0.01`: `12 / 29`)  
**Unpanelled `PROMISING` Exploratory Leads Surviving `q_global < 0.05` (excluding `KNOWN` & `WEAKENED`):** `10`  

> **Methodological Note:** Permutation-floor p-values are written `<= floor` (`1/(N+1)`) and entered conservatively at their floor value in the single global Benjamini–Hochberg correction across all exploratory tests. No finding has yet undergone a three-skeptic panel (Rule 3).

## Complete Ledger

| Branch | Test ID | Category | Description | Raw `p` | Global BH `q` | Effect / Metric | Best Control / Caveat | Kit Label | Status |
|---|---|---|---|---:|---:|---|---|---|---|
| 1B | `B1B_H1` | CONFIRMATORY | Held-out H1: final:-SE | `1.0000` | `—` | hits=?/?, Bonf p=1.0000 | N/A | `NUMERICAL` | NEGATIVE |
| 1B | `B1B_H2` | CONFIRMATORY | Held-out H2: final:-KA | `1.0000` | `—` | hits=?/?, Bonf p=1.0000 | N/A | `NUMERICAL` | NEGATIVE |
| 1B | `B1B_H3` | CONFIRMATORY | Held-out H3: init:DA- | `1.0000` | `—` | hits=?/?, Bonf p=1.0000 | N/A | `NUMERICAL` | NEGATIVE |
| 1B | `B1B_H4` | CONFIRMATORY | Held-out H4: final:-SI | `1.0000` | `—` | hits=?/?, Bonf p=1.0000 | N/A | `NUMERICAL` | NEGATIVE |
| 1B | `B1B_H5` | CONFIRMATORY | Held-out H5: init:I- | `1.0000` | `—` | hits=?/?, Bonf p=1.0000 | N/A | `NUMERICAL` | NEGATIVE |
| 2/14.2b | `B14_KURO_ATTAIN` | CONFIRMATORY | Formal KU-RO attainability proof (45 sections; 5/12 SP int fail; HT 9a 2J+E=2) | `N/A` | `—` | 13/45 close; 0 rational solutions for HT 9a with 0<E<J<=1/2 | Exact algebraic proof | `PROVED-HERE` | NEGATIVE |
| 7/16.1 | `B16_TESTI_QUAL` | CONFIRMATORY | Test I Qualification Curve at LA size (N=447, omission, names-and-goods) | `N/A` | `—` | LB Name-Heavy recall 10.0% vs S1/S2 gibberish FP 70%/60% (margin -60%) | Unqualified zone at N=447 | `NUMERICAL` | NEGATIVE |
| 4A | `B4A_MASKED_CV` | EXPLORATORY | Masked-slot 5-fold distributional role prediction (2,000-5,000 perms) | `<= 0.0002` | `0.0010` | Exceeds 5,000-perm null | 0/5,000 nulls beat obs | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 4A/14.4a | `B14_SEAL_CLUSTER` | EXPLORATORY | Seal <-> incised sign coupling (whole-seal cluster resampling, n=266 docs, 45 seals) | `<= 0.0002` | `0.0010` | diff=+10.24% CI[+0.53%,+24.78%]; AMI=0.3859 CI[0.244,0.422] | 0/5,000 deposit-cluster perms | `KNOWN` | KNOWN / RE-MEASURED |
| 4B/14.1a | `B14_LIBATION_ORDER` | EXPLORATORY | Libation formula S1..S6 strict forward order (strict lexical-identity-only) | `<= 0.0002` | `0.0010` | 31/31 pairs (100%) across 15/15 core docs | 0/5,000 within-doc shuffles | `KNOWN` | KNOWN / RE-MEASURED |
| 4B/14.3a | `B14_HT_ZA_SYNTAX` | EXPLORATORY | HT-trained 5-class ledger syntax transfer to Zakros vs CH & Generic Null | `<= 0.0005` | `0.0016` | ZA CE=1.227, JSD=0.0174 vs Generic Null JSD=0.1151, CH JSD=0.187 | Generic Null CE=0.998 (beats ZA CE) | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 4B | `B4B_STEM_CONTAIN` | EXPLORATORY | Edge-intact stem-containment pairs: same-site clustering vs random pairs | `0.0090` | `0.0174` | Enriched within same site/tablet | 5,000-perm null | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 4C | `B4C_LA_LB_CTRL` | POSITIVE_CONTROL | Positive control: LA SigLA vs LB positional Pearson r (51 shared signs) | `<= 0.0001` | `—` | r = +0.32..+0.39 | 0/10,000 perms | `KNOWN` | CONTROL |
| 4C | `B4C_CH_LA_POS` | EXPLORATORY | CH vs LA positional Pearson r (Full 1-to-1 SigLA) | `0.0115` | `0.0208` | r = +0.3515 | 10,000-perm null | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 14.4b | `B14_CH_LA_VS_LB_DIFF` | EXPLORATORY | Direct contrast Δr = pos_r(CH, LA) - pos_r(CH, LB) (Full 1-to-1 SigLA, k=27) | `0.1738` | `0.2291` | Δr = +0.2213, 95% CI [-0.0711, +0.5158] | CI crosses 0 | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 8/14.4b | `B14_HUNGARIAN_LALB` | POSITIVE_CONTROL | Exact Hungarian 1-to-1 bipartite matching: LA <-> LB positive control (51 signs) | `0.0008` | `—` | 6/51 exact 1-to-1 matches | 5,000-perm null | `NUMERICAL` | CONTROL |
| 8/14.4b | `B14_HUNGARIAN_CHLA` | EXPLORATORY | Exact Hungarian 1-to-1 bipartite matching: CH <-> LA Full 1-to-1 (29 signs) | `0.0152` | `0.0259` | 4/29 exact matches (031->re, 042->a, 043->da, 095->ra) | 5,000-perm null | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 8 | `B8_GOAL26_CORR` | EXPLORATORY | Branch 8 LOOCV score vs independent Goal 26 composite (SigLA) | `0.0040` | `0.0097` | r = +0.5053 | One-sided Pearson | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 5 | `B5_SCRIBE_CMS` | EXPLORATORY | Scribe <-> CMS seal coupling NMI (circularity caveat: hands partly defined by signs) | `<= 0.0002` | `0.0010` | NMI = 0.7714 | 0/5,000 perms | `HEURISTIC` | WEAKENED / CONFOUNDED |
| 5/14.4c | `B14_PERIOD_WITHIN_SITE` | EXPLORATORY | Protopalatial vs LM IB ligature rate stratified within site (exact CMH) | `1.0000` | `1.0000` | 71.4% Proto = Phaistos; 97.0% KU-RO = HT | Only 1 informative site | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 5/14.4c | `B14_KURO_AREA_OLS` | EXPLORATORY | KU-RO tablet area controlling for entry count (OLS + Freedman-Lane 5k perms, n=349) | `0.1516` | `0.2094` | beta_kuro = -5.18 cm² (log-area p=0.636) | Reverses unadjusted +18.46 cm² | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 6 | `B6_ACROPHONY` | EXPLORATORY | High-power acrophony test on Class 1 phonetic ligatures | `0.1040` | `0.1508` | p = 0.104..0.380 across all variants | Null | `NUMERICAL` | NEGATIVE |
| 6 | `B6_CLASS1_FRAC` | EXPLORATORY | Class 1 phonetic ligatures vs bare ideograms fraction rate | `0.0071` | `0.0158` | 27.0% vs 41.8% | Exact 2x2 Fisher | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 6 | `B6_LIG_SITE_NMI` | EXPLORATORY | Ligature site localization NMI (2,000 perms) | `<= 0.0005` | `0.0016` | Strong site-specific ligatures | 0/2,000 perms | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 11 | `B11_GRAPHIC_ARB` | EXPLORATORY | Mantel test: visual shape similarity vs positional similarity (clean SigLA PNGs) | `0.7594` | `0.8471` | Null (signs are graphically arbitrary) | 5,000-perm Mantel | `NUMERICAL` | NEGATIVE |
| 12 | `B12_ROUNDEL_CIRC` | EXPLORATORY | Roundel rim circumference vs seal impression count (115 physical roundels) | `<= 0.0002` | `0.0010` | r = 0.8073 (partly geometric rim constraint) | 0/5,000 perms | `KNOWN` | KNOWN / RE-MEASURED |
| 12 | `B12_GRA_NI` | EXPLORATORY | GRA:NI co-occurrence ratio (~1.91:1 across 15 tablets) | `0.0004` | `0.0016` | Spearman rho = 0.8415, ratio ~1.91:1 | 15 tablets | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 12/14.2a | `B14_KIRO_EMP_NULL` | EXPLORATORY | KI-RO >=4/5 mult-5 sums under empirical HT >=5 round-number null (10,000 draws) | `0.0365` | `0.0558` | 4/5 pairs; HT>=5 mult-5 base rate is 50.71% | Size-matched HT p=0.0235 | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 13 | `B13_ARCHANES_COLLOC` | EXPLORATORY | Internal CHIC collocation of Archanes Formula segments (042-019 | 019-095-052) | `8.69e-12` | `0.0000` | Strong internal CHIC collocation only | Exact Fisher inside CHIC | `KNOWN` | KNOWN / RE-MEASURED |
| 13/14.1b | `B14_A_JA_STRAT` | EXPLORATORY | A- vs JA- clause position stratified by word family (strict left-intact N=31, exact CMH) | `0.5435` | `0.6460` | OR_MH = 2.21 (pooled p=0.00255 was Simpson's paradox) | S1: 11:1 A-, S3: 10:4 JA- | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 13/14.4d | `B14_PK_VESSEL` | EXPLORATORY | Palaikastro vs Central Crete regional variant at physical vessel level (n=17 vessels) | `0.0345` | `0.0556` | Table [[5,2],[1,9]], OR = 22.5 | Exact 2x2 Fisher (1 obs/vessel) | `KNOWN` | KNOWN / RE-MEASURED |
| 10/14.5 | `B14_VOTIVE_MDL_S2` | EXPLORATORY | Core_Libation_45 deduplicated types MDL vs 500 S2 Markov nulls | `<= 0.0020` | `0.0053` | obs=3.3233, Z=+3.81 | best S2 ctrl=3.0029 (0/500 beat obs) | `NUMERICAL` | WEAKENED / CONFOUNDED |
| 10/14.5 | `B14_VOTIVE_MDL_S3` | EXPLORATORY | Core_Libation_45 deduplicated types MDL vs 500 S3_FixedFormula random-variant nulls | `0.8703` | `0.9348` | obs=3.3233 vs S3 mean=4.0549, Z=-1.17 | 435/500 fixed-formula nulls beat obs | `NUMERICAL` | NEGATIVE |
| 10/14.5 | `B14_LB_GEN_KOBER` | POSITIVE_CONTROL | Positive control: size-matched LB General (N=492) Kober 2x2 squares vs 500 S2 nulls | `<= 0.0020` | `—` | obs=50 squares, Z=+7.63 | 0/500 S2 nulls beat obs | `NUMERICAL` | CONTROL |
| 15.2 | `B15_VOWEL_ROW_KW` | EXPLORATORY | LA <-> LB positional stability differs across vowel rows (Kruskal-Wallis, 5,000 perms) | `0.0014` | `0.0041` | H = 15.7938; e-row mean JSD = 0.2391 (9/10 FDR-sig) | Consonant cols H=9.82, p=0.6825 | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 15.2 | `B15_E_ROW_CONTRAST` | EXPLORATORY | LA <-> LB e-row vs non-e-row mean positional JSD contrast (5,000 perms) | `0.0084` | `0.0174` | diff = +0.1331 JSD bits | o vs non-o p=0.9846 | `NUMERICAL` | PROMISING (single-context, unpanelled) |
| 15.3 | `B15_KOBER_VOWEL_LB` | POSITIVE_CONTROL | Positive control: size-matched LB Kober vowel-tier pairs vs 500 S1/S2/GridPerm nulls | `<= 0.0020` | `—` | 18 final same-C pairs, 31 2x2 squares, 75 cross-C pairs | 0/500 beat obs on all 3 nulls (S1/S2/GridPerm) | `NUMERICAL` | CONTROL |
| 15.3 | `B15_KOBER_VOWEL_LA` | EXPLORATORY | Linear A Kaphtor (len>=3) Kober vowel-tier pairs vs 500 S2 Markov nulls | `0.5569` | `0.6460` | 7 pairs, 0 triplets, 0 2x2 squares (SigLA: 3 pairs, S2 p=0.9082) | Beats S1 (0.018) & GridPerm (0.010), fails S2 | `NUMERICAL` | NEGATIVE |
| 16.3a | `B16_REDUPLICATION` | EXPLORATORY | Edge-intact LA syllabic reduplication (X-X) vs 500 S2 Markov nulls | `0.4970` | `0.6267` | 17/447 words (3.80%), 0 X-Y-X-Y | S1 p=0.9561; LB p=0.0719 | `NUMERICAL` | NEGATIVE |
| 16.3c | `B16_TOPONYM_HEADER` | EXPLORATORY | Shared LA <-> LB canonical Crete toponyms enriched in Admin tablet headers | `1.0000` | `1.0000` | 0/2 multi-word tablets (all 40 shared words: 9/33 vs 157/698, perm p=0.1822) | 5,000 within-tablet perms | `NUMERICAL` | NEGATIVE |

## Confound Hardening Audit Notes (Branch 14 Impact)

- **`B1B_H1` (1B):** Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).
- **`B1B_H2` (1B):** Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).
- **`B1B_H3` (1B):** Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).
- **`B1B_H4` (1B):** Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).
- **`B1B_H5` (1B):** Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).
- **`B14_KURO_ATTAIN` (2/14.2b):** Full Win / p2 / p3 unattainable by fraction-value fitting on current pinned data.
- **`B16_TESTI_QUAL` (7/16.1):** Verified zero .py changes in kaphtor language-id-kernel through v1.4.0 (2ab2a62e).
- **`B14_SEAL_CLUSTER` (4A/14.4a):** Survives whole-seal & deposit cluster resampling; overlaps Hallager (1996) & Schoep (2002).
- **`B14_LIBATION_ORDER` (4B/14.1a):** Survives removing all 4 contextual fallback clauses; canonical order is KNOWN (Davis 2013).
- **`B14_HT_ZA_SYNTAX` (4B/14.3a):** Low CE alone is generic ledger rhythm; transition JSD still separates ZA from CH & Generic Null.
- **`B4C_LA_LB_CTRL` (4C):** Steele & Meissner (2017) backward-projection control.
- **`B14_CH_LA_VS_LB_DIFF` (14.4b):** CH-LA vs CH-LB direct contrast is not significant (all 3 suites p=0.174..0.422).
- **`B14_HUNGARIAN_CHLA` (8/14.4b):** Survives strict 1-to-1 bipartite constraint; FMV HIGH subset marginal (3/16, p=0.0798).
- **`B5_SCRIBE_CMS` (5):** Circularity caveat moved to headline; scribal hands are partially defined by sign forms.
- **`B14_PERIOD_WITHIN_SITE` (5/14.4c):** Diachronic shift is structurally confounded with site.
- **`B14_KURO_AREA_OLS` (5/14.4c):** KU-RO tablets are larger simply because they hold more entries.
- **`B6_ACROPHONY` (6):** Clean negative with pre-computed power analysis.
- **`B11_GRAPHIC_ARB` (11):** Clean negative.
- **`B12_ROUNDEL_CIRC` (12):** Consistent with Hallager (1996) receipt interpretation; partly geometric.
- **`B12_GRA_NI` (12):** Descriptive; full-tablet LB numeral twin awaits open DAMOS numeral export.
- **`B14_KIRO_EMP_NULL` (12/14.2a):** Weakens 3.5x-5.4x vs uniform null (p=0.0067); suggestive only.
- **`B13_ARCHANES_COLLOC` (13):** Tests CHIC internal co-occurrence ONLY, not LA link; link is CONTESTED (Ferrara et al. 2021).
- **`B14_A_JA_STRAT` (13/14.1b):** Clause-initial sandhi collapses once stratified by word family; lexical-slot preference survives.
- **`B14_PK_VESSEL` (13/14.4d):** Survives vessel deduplication; overlaps Thomas (2020) & Davis (2026) regional orthography.
- **`B14_VOTIVE_MDL_S2` (10/14.5):** Beats S2 Markov at floor, but FAILS S3_FixedFormula control below (p=0.8703).
- **`B14_VOTIVE_MDL_S3` (10/14.5):** Repeated fixed-formula + random 1-sign variants fully explains votive MDL compression.
- **`B14_LB_GEN_KOBER` (10/14.5):** LB Name-Heavy drops to 3 squares (p=0.8503), matching LA Admin (p=0.9541).
- **`B15_VOWEL_ROW_KW` (15.2):** e vs non-e permutation p=0.0084; AB38 e remains shifted even vs LB Name-Heavy (q=0.0373).
- **`B15_KOBER_VOWEL_LB` (15.3):** Cleanly detects Mycenaean Greek CV-grid vowel inflection.
- **`B15_KOBER_VOWEL_LA` (15.3):** Clean negative: no productive CV vowel-tier paradigms detected in LA.
- **`B16_REDUPLICATION` (16.3a):** Clean negative.
- **`B16_TOPONYM_HEADER` (16.3c):** Clean negative.
