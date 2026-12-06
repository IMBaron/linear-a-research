# Branch 15: 4-Source Concordance, 51-Sign LA↔LB Stability Atlas & Kober CV-Grid Search

- **Generated:** `2026-12-06T21:33:42.614736+00:00`
- **Seed:** `20261203` (pure Python 3.13 stdlib)
- **Leakage & Blindness:** Zero semantic leakage; prospective blindness maintained (`KN Zg 58` readings redacted).

---
## Task 15.1: Whole-Corpus 4-Source Concordance (Fable Opp 4)

### Source Inventory
- `lineara_inscriptions.js`: **1711** valid + **1** duplicate (`KH101`) + **9** JS parse errors
- `navarre_corpus.json`: **1884** records
- `kaphtor_corpus.json`: **1719** records
- `kaphtor_sigla_db.json`: **802** documents
- **Aligned Unique Canonical Documents:** **1807**

### Mutually Exclusive Discrepancy Classification
| Bucket | Document Count |
|---|---:|
| `JS_PARSE_ERROR` | 9 |
| `DUPLICATE_OR_ID_SPLIT` | 20 |
| `TRAP4_FRACTION_ENCODING` | 18 |
| `EDITORIAL_ONLY` | 235 |
| `SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF` | 317 |
| `MISSING_OR_UNPUBLISHED` | 124 |
| `EXACT_MATCH` | 1084 |

### Mandatory Self-Check (`HT 123+124a` vs. `HT 123+124b`)
- `HT 123+124a` in `SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF`: **`True`** (fraction diff: `True`)
- `HT 123+124b` has fraction diff: **`False`** (Branch 9 `variant` fix verified: **`True`**)
- Note: HT 123+124a has a genuine fraction diff (SigLA 8 E vs lineara/kaphtor/navarre 8 JE) AND sign diff (da-ki vs DA-TU). HT 123+124b has ZERO fraction diffs once the Branch 9 variant fix (A709-2 -> L2) and Trap 4 compound normalization (JE=J+E, EF=E+F) are applied; note it does have a genuine syllabogram diff (SigLA tu-ro-di-da vs lineara/kaphtor TU-PA-DI-DA).

### Substantive Discrepancy Breakdown
- Total documents with substantive diffs: **317** (sign diffs: **258**, fraction diffs: **88**, numeral diffs: **21**)

### Top 20 Substantive Discrepancies
| Canon ID | Diff Kinds | # Diffs | First Diff Summary |
|---|---|---:|---|
| `HT62+73` | `fraction_diff, numeral_diff, sign_diff` | 5 | `lineara_vs_kaphtor` numeral_diff @1: `[15, 4, 18, 6]` vs `[15, 7, 18, 6]` |
| `HT61` | `fraction_diff, numeral_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @3: `['A579']` vs `['A579', 'AB06(na)', 'AB120(GRA)', 'AB77(ka)']` |
| `KH6` | `fraction_diff, sign_diff` | 5 | `lineara_vs_kaphtor` sign_diff @16: `['A624', 'AB21M(OVISm)', 'A624', 'AB23(mu)']` vs `['A624', 'AB22M(CAPm)', 'A624', 'AB23(mu)']` |
| `HT136A` | `numeral_diff, sign_diff` | 4 | `lineara_vs_kaphtor` sign_diff @0: `['AB22F(CAPf)']` vs `['AB21F(OVISf)']` |
| `HT17` | `numeral_diff, sign_diff` | 4 | `lineara_vs_kaphtor` sign_diff @1: `['AB60(ra)', 'AB37(ti)', 'AB04(te)', 'AB131A(VIN)']` vs `['AB60(ra)', 'AB164', 'AB37(ti)', 'AB04(te)']` |
| `PE2` | `fraction_diff, sign_diff` | 4 | `lineara_vs_kaphtor` sign_diff @2: `['AB39(pi)', 'A305', 'AB73(mi)', 'AB08(a)']` vs `['AB39(pi)', 'AB31(sa)', 'A305', 'AB73(mi)']` |
| `PHWC46` | `fraction_diff, sign_diff` | 4 | `lineara_vs_kaphtor` sign_diff @1: `['A328', 'AB38(e)', 'AB37(ti)']` vs `['A328']` |
| `HT135B` | `numeral_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @2: `['AB24(ne)']` vs `['AB24(ne)', 'AB21F(OVISf)']` |
| `HTWC3017` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @4: `['AB07(di)', 'A306', 'A624', 'A629']` vs `['AB07(di)', 'A303', 'A629', 'A629']` |
| `KH11` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` fraction_diff @4: `['K=1/10', 'K+L2=3/20', 'A=1/24', 'B=1/5', 'K+L2=3/20', 'K+L2=3/20']` vs `['K=1/10', 'K+L2=3/20', 'A=1/24', 'B=1/5', 'K=1/10', 'L2=1/20', 'K+L2=3/20']` |
| `KH13` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @5: `['A304', 'A303', 'AB01(da)', 'AB28(i)']` vs `['A304', 'AB01(da)', 'AB28(i)']` |
| `KH19` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @1: `['A306', 'A569', 'A615']` vs `['A306', 'A100', 'A307', 'A615']` |
| `KH2` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @3: `['A306', 'A626']` vs `['A306', 'A303']` |
| `KH7A` | `fraction_diff, sign_diff` | 3 | `lineara_vs_navarre` sign_diff @20: `['AB67(ki)', 'A571', 'A624', 'AB09(se)']` vs `['AB67(ki)', 'A100', 'A624', 'AB09(se)']` |
| `PH7B` | `fraction_diff, sign_diff` | 3 | `lineara_vs_kaphtor` sign_diff @3: `['AB60(ra)', 'A131C']` vs `['AB60(ra)']` |
| `ZA15A` | `fraction_diff, sign_diff` | 3 | `lineara_vs_kaphtor` sign_diff @32: `['AB38(e)', 'A363', 'AB44(ke)', 'AB80(ma)']` vs `['AB38(e)', 'A364', 'AB44(ke)', 'AB80(ma)']` |
| `ARKH3A` | `fraction_diff, sign_diff` | 2 | `lineara_vs_sigla` sign_diff @2: `['AB24(ne)', 'AB120(GRA)', 'AB122(OLIV)', 'AB131B(VIN)']` vs `['AB24(ne)', 'AB120B(GRA)', 'AB122(OLIV)', 'AB131B(VIN)']` |
| `HT102` | `fraction_diff, sign_diff` | 2 | `lineara_vs_sigla` sign_diff @8: `['A574', 'A100', 'A574', 'AB07(di)']` vs `['A574', 'AB100(VIR)', 'A574', 'AB07(di)']` |
| `HT108` | `numeral_diff, sign_diff` | 2 | `lineara_vs_kaphtor` numeral_diff @3: `[2, 5, 10]` vs `[2, 4, 10]` |
| `HT10A` | `numeral_diff, sign_diff` | 2 | `lineara_vs_navarre` sign_diff @5: `['AB80(ma)', 'AB03(pa)', 'AB01(da)', 'AB27(re)']` vs `['AB80(ma)', 'AB10(u)', 'A325', 'AB17(za)']` |

### The 9 `lineara.xyz` JS Parse-Error Records
| ID | Error Kind | Site | Support |
|---|---|---|---|
| `KH104` | `trailing_comma` | Khania | Tablet |
| `KH105` | `trailing_comma` | Khania | Tablet |
| `THEZg15` | `trailing_comma` | Thera | Loom weight |
| `THEZg16` | `trailing_comma` | Thera | Triton |
| `VRYZb2` | `trailing_comma` | Vrysinas | clay vessel |
| `VRYZb3` | `trailing_comma` | Vrysinas | clay vessel |
| `KNZg57a` | `trailing_comma` | Knossos | ivory object |
| `KNZg57b` | `invalid_unicode_escape` | Knossos | ivory object |
| `KNZg58` | `trailing_comma` | Knossos | ivory object |

---
## Task 15.2: Complete 51-Sign `LA ↔ LB` Positional & Entropy Stability Atlas (Fable Opp 7)

- Shared signs tested (`n_LA >= 5`): **48** (low-count `1 <= n_LA < 5`: **6**)
- BH-FDR significant (`q < 0.05`) vs. `LB_Full`: **34** / 48
- BH-FDR significant (`q < 0.05`) vs. `LB_NameHeavy`: **29** / 48

### Cross-Sign Positional Correlations
| Comparison | N Signs | `r_init` | `r_med` | `r_final` | Mean `r` |
|---|---:|---:|---:|---:|---:|
| `LA_SigLA_vs_LB_Full` | 48 | 0.5408 | 0.2859 | 0.3564 | **0.3944** |
| `LA_SigLA_vs_LB_NameHeavy` | 47 | 0.4877 | 0.2965 | 0.2531 | **0.3458** |
| `LA_Kaphtor_vs_LB_Full` | 47 | 0.6310 | 0.2451 | 0.2877 | **0.3879** |

### Vowel-Row Stability Summary
| Vowel Row | N Signs | Mean JSD | Median JSD | Mean L1 | FDR Sig (`q<0.05`) |
|---|---:|---:|---:|---:|---:|
| `a` | 15 | 0.0688 | 0.0386 | 0.4033 | 8 |
| `e` | 10 | 0.2391 | 0.1752 | 0.9427 | 9 |
| `i` | 11 | 0.1506 | 0.1283 | 0.6981 | 9 |
| `o` | 4 | 0.0387 | 0.0316 | 0.3701 | 1 |
| `u` | 8 | 0.1481 | 0.1725 | 0.6654 | 7 |

- **Vowel-row permutation test (`N=5,000`):** Kruskal-Wallis `H = 15.7938` (`p = 0.0014`), ANOVA `F = 3.0065` (`p = 0.0246`)
- **Contrasts:** `e vs non-e` diff = `0.1331` (`p = 0.0084`); `o vs non-o` diff = `-0.1036` (`p = 0.9846`); `e+o vs a+i+u` diff = `0.068` (`p = 0.09798`)
- **Consonant-column permutation test (`N=5,000`):** Kruskal-Wallis `H = 9.8247` (`p = 0.68246`), ANOVA `F = 2.0993` (`p = 0.06819`)

### Complete Primary Sign Atlas (Ranked by `JSD_pos_full` Descending)
| Sign | AB | `n_LA` | `n_LB` | `P_LA (I/M/F)` | `P_LB (I/M/F)` | `JSD_full` | `q_full` | `JSD_NH` | `q_NH` | `ΔH_L` | `ΔH_R` |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| `je` | `AB46` | 7 | 103 | 0.71/0.00/0.29 | 0.01/0.97/0.02 | 0.9107 | 0.0004 | 0.8499 | 0.0006 | -1.094 | -0.855 |
| `wi` | `AB40` | 13 | 239 | 0.46/0.08/0.46 | 0.27/0.71/0.02 | 0.4170 | 0.0004 | 0.3877 | 0.0006 | -0.807 | -0.338 |
| `me` | `AB13` | 13 | 447 | 0.23/0.15/0.62 | 0.38/0.57/0.04 | 0.3224 | 0.0004 | 0.3166 | 0.0015 | +0.575 | -1.058 |
| `ru` | `AB26` | 51 | 216 | 0.18/0.31/0.51 | 0.36/0.61/0.04 | 0.2323 | 0.0004 | 0.2812 | 0.0006 | +0.749 | -1.351 |
| `qi` | `AB21` | 16 | 53 | 0.50/0.25/0.25 | 0.28/0.72/0.00 | 0.2318 | 0.0019 | 0.1409 | 0.5797 | -0.429 | -1.022 |
| `tu` | `AB69` | 37 | 132 | 0.24/0.30/0.46 | 0.61/0.36/0.03 | 0.2245 | 0.0004 | 0.1161 | 0.0115 | +1.443 | -1.039 |
| `su` | `AB58` | 27 | 95 | 0.22/0.37/0.41 | 0.57/0.41/0.02 | 0.2110 | 0.0004 | 0.1623 | 0.1283 | +2.296 | -0.331 |
| `qe` | `AB78` | 25 | 333 | 0.64/0.20/0.16 | 0.21/0.14/0.65 | 0.2040 | 0.0004 | 0.1160 | 0.0106 | -1.204 | +1.976 |
| `re` | `AB27` | 60 | 577 | 0.07/0.35/0.58 | 0.10/0.80/0.11 | 0.1964 | 0.0004 | 0.1669 | 0.0006 | +0.342 | -1.681 |
| `ni` | `AB30` | 38 | 247 | 0.11/0.55/0.34 | 0.00/0.96/0.04 | 0.1907 | 0.0004 | 0.2004 | 0.0019 | -0.114 | +0.762 |
| `ne` | `AB24` | 25 | 248 | 0.00/0.32/0.68 | 0.16/0.60/0.24 | 0.1894 | 0.0004 | 0.1946 | 0.0006 | +0.224 | -1.560 |
| `u` | `AB10` | 34 | 516 | 0.65/0.12/0.24 | 0.19/0.50/0.31 | 0.1885 | 0.0004 | 0.2500 | 0.0006 | -1.946 | +0.483 |
| `ti` | `AB37` | 54 | 360 | 0.11/0.41/0.48 | 0.18/0.75/0.07 | 0.1713 | 0.0004 | 0.2118 | 0.0006 | +0.562 | -0.170 |
| `ra2` | `AB76` | 35 | 37 | 0.03/0.17/0.80 | 0.00/0.62/0.38 | 0.1678 | 0.0011 | 0.1000 | 0.2533 | -0.844 | -1.682 |
| `e` | `AB38` | 11 | 1101 | 0.27/0.27/0.45 | 0.69/0.21/0.10 | 0.1610 | 0.0365 | 0.1488 | 0.0373 | +1.887 | -0.330 |
| `ki` | `AB67` | 65 | 288 | 0.52/0.28/0.20 | 0.30/0.69/0.01 | 0.1591 | 0.0004 | 0.1944 | 0.0006 | -0.620 | -0.138 |
| `pu` | `AB50` | 12 | 150 | 0.58/0.08/0.33 | 0.74/0.24/0.02 | 0.1565 | 0.0396 | 0.1913 | 0.0115 | +0.342 | +0.045 |
| `ja` | `AB57` | 60 | 766 | 0.32/0.25/0.43 | 0.01/0.36/0.63 | 0.1505 | 0.0004 | 0.1411 | 0.0006 | -0.061 | +1.125 |
| `sa` | `AB31` | 64 | 189 | 0.69/0.27/0.05 | 0.25/0.53/0.22 | 0.1498 | 0.0004 | 0.1458 | 0.0010 | -1.689 | -0.214 |
| `ta2` | `AB66` | 10 | 11 | 0.20/0.00/0.80 | 0.00/0.09/0.91 | 0.1480 | 0.3649 | 0.1080 | — | +0.218 | +0.563 |
| `se` | `AB09` | 37 | 131 | 0.08/0.32/0.59 | 0.18/0.63/0.18 | 0.1339 | 0.0004 | 0.2940 | 0.0006 | +0.220 | -1.258 |
| `di` | `AB07` | 55 | 133 | 0.31/0.40/0.29 | 0.58/0.40/0.02 | 0.1283 | 0.0004 | 0.0260 | 0.4970 | +1.612 | -0.559 |
| `te` | `AB04` | 41 | 709 | 0.27/0.17/0.56 | 0.27/0.51/0.21 | 0.1223 | 0.0004 | 0.0642 | 0.0090 | +0.238 | -1.028 |
| `du` | `AB51` | 47 | 73 | 0.34/0.36/0.30 | 0.48/0.49/0.03 | 0.1107 | 0.0004 | 0.0788 | 0.1219 | +0.263 | +0.427 |
| `de` | `AB45` | 18 | 326 | 0.11/0.56/0.33 | 0.10/0.20/0.70 | 0.1106 | 0.0192 | 0.1086 | 0.0800 | +0.262 | +1.606 |
| `za` | `AB17` | 23 | 49 | 0.00/0.39/0.61 | 0.18/0.24/0.57 | 0.1045 | 0.0365 | 0.3171 | 0.0124 | +0.350 | -0.909 |
| `si` | `AB41` | 56 | 421 | 0.39/0.34/0.27 | 0.11/0.67/0.22 | 0.1003 | 0.0004 | 0.1591 | 0.0006 | -1.098 | +1.047 |
| `mi` | `AB73` | 40 | 174 | 0.23/0.45/0.33 | 0.19/0.75/0.06 | 0.0976 | 0.0004 | 0.0228 | 0.4121 | +0.604 | -0.437 |
| `wa` | `AB54` | 14 | 402 | 0.50/0.14/0.36 | 0.19/0.35/0.46 | 0.0894 | 0.1088 | 0.1183 | 0.0501 | -0.315 | +0.310 |
| `to` | `AB05` | 12 | 1296 | 0.17/0.58/0.25 | 0.26/0.25/0.49 | 0.0853 | 0.1224 | 0.0593 | 0.2413 | +0.463 | +1.114 |
| `ri` | `AB53` | 49 | 484 | 0.10/0.63/0.27 | 0.14/0.82/0.04 | 0.0834 | 0.0004 | 0.1194 | 0.0006 | +0.283 | +0.019 |
| `pi` | `AB39` | 19 | 379 | 0.42/0.37/0.21 | 0.17/0.42/0.41 | 0.0644 | 0.0760 | 0.0530 | 0.1525 | -0.239 | -0.111 |
| `pa` | `AB03` | 61 | 614 | 0.52/0.20/0.28 | 0.73/0.20/0.07 | 0.0593 | 0.0004 | 0.1130 | 0.0006 | +0.802 | +0.225 |
| `ro` | `AB02` | 74 | 1003 | 0.03/0.09/0.88 | 0.03/0.29/0.69 | 0.0450 | 0.0011 | 0.0792 | 0.0006 | -1.759 | -1.237 |
| `nu` | `AB55` | 29 | 99 | 0.07/0.55/0.38 | 0.05/0.78/0.17 | 0.0439 | 0.0960 | 0.2278 | 0.0047 | -0.612 | -0.327 |
| `ke` | `AB44` | 7 | 877 | 0.14/0.43/0.43 | 0.25/0.54/0.22 | 0.0403 | 0.5377 | 0.1765 | 0.1219 | +1.135 | -0.230 |
| `da` | `AB01` | 83 | 441 | 0.52/0.34/0.14 | 0.51/0.46/0.03 | 0.0386 | 0.0025 | 0.0904 | 0.0006 | +0.217 | +0.374 |
| `ra` | `AB60` | 55 | 764 | 0.11/0.44/0.45 | 0.20/0.54/0.26 | 0.0342 | 0.0185 | 0.1053 | 0.0006 | +0.442 | -0.973 |
| `ma` | `AB80` | 64 | 253 | 0.31/0.41/0.28 | 0.34/0.53/0.13 | 0.0265 | 0.0439 | 0.1161 | 0.0006 | +0.296 | -0.291 |
| `ko` | `AB70` | 9 | 1049 | 0.44/0.33/0.22 | 0.59/0.28/0.13 | 0.0183 | 0.7384 | 0.0382 | 0.4504 | +0.824 | +0.632 |
| `ka` | `AB77` | 73 | 481 | 0.47/0.23/0.30 | 0.43/0.36/0.21 | 0.0172 | 0.0667 | 0.0450 | 0.0115 | -0.490 | +0.059 |
| `ku` | `AB81` | 106 | 239 | 0.67/0.25/0.08 | 0.78/0.20/0.02 | 0.0171 | 0.0446 | 0.0051 | 0.8638 | +0.803 | -0.550 |
| `ta` | `AB59` | 76 | 735 | 0.25/0.43/0.32 | 0.13/0.47/0.40 | 0.0169 | 0.0600 | 0.0143 | 0.1624 | -0.425 | +0.333 |
| `qa` | `AB16` | 26 | 144 | 0.69/0.23/0.08 | 0.60/0.24/0.16 | 0.0133 | 0.4795 | 0.0286 | 0.4121 | -0.661 | +0.138 |
| `i` | `AB28B` | 74 | 350 | 0.46/0.35/0.19 | 0.34/0.46/0.20 | 0.0124 | 0.1554 | 0.0064 | 0.6712 | -0.469 | +0.543 |
| `na` | `AB06` | 66 | 681 | 0.06/0.44/0.50 | 0.02/0.51/0.47 | 0.0088 | 0.3348 | 0.0984 | 0.0040 | +1.118 | +0.472 |
| `a` | `AB08` | 88 | 814 | 0.94/0.02/0.03 | 0.89/0.04/0.07 | 0.0067 | 0.3154 | 0.0067 | 0.4802 | -0.360 | -0.191 |
| `o` | `AB61` | 7 | 912 | 0.57/0.29/0.14 | 0.59/0.22/0.19 | 0.0063 | 1.0000 | 0.0109 | 0.9016 | +0.225 | +0.690 |

---
## Task 15.3: Kober Vowel-Tier Search Through the CV Grid (Fable Opp 8)

- **Null calibrations:** `N = 500` (floor `<= 0.0020`) across `S1` (position shuffle), `S2` (Markov), and `S_GridPerm` (CV-grid consonant-row permutation).
- **Mandatory Positive Control Check (`LB_Full` & `LB_NameHeavy`):** **`FAILED`** (LB_Full TokenMatched SigLA all-3: `False`, LB_Full TokenMatched Kaphtor all-3: `True`, LB_NameHeavy All S1+S_GridPerm: `True`, all-3: `False`)

### Primary Results (`len >= 3`, Final-Sign Same-Consonant Vowel Pairs)
| Corpus | Types | Obs | `S1` Mean / Z / Best / `p` | `S2` Mean / Z / Best / `p` | `S_GridPerm` Mean / Z / Best / `p` | Triplets | 2×2 Sq | Cross-C |
|---|---:|---:|---|---|---|---:|---:|---:|
| `LB_Full_TokenMatched_SigLA` | 411 | **4** | 0.606 / 4.607 / 4 / `0.0040` | 3.84 / 0.082 / 12 / `0.5389` | 1.036 / 3.059 / 4 / `0.0259` | 0 | 0 | 1 |
| `LB_Full_TokenMatched_Kaphtor` | 573 | **18** | 1.238 / 15.886 / 6 / `<= 0.0020` | 5.898 / 4.773 / 15 / `<= 0.0020` | 2.108 / 7.087 / 12 / `<= 0.0020` | 0 | 31 | 75 |
| `LB_NameHeavy_TokenMatched_SigLA` | 449 | **4** | 0.76 / 3.513 / 4 / `0.0160` | 6.072 / -0.764 / 17 / `0.8263` | 1.472 / 1.976 / 7 / `0.0739` | 0 | 1 | 2 |
| `LB_NameHeavy_All` | 744 | **12** | 2.116 / 6.519 / 9 / `<= 0.0020` | 11.49 / 0.151 / 25 / `0.4750` | 3.386 / 4.425 / 10 / `<= 0.0020` | 0 | 3 | 16 |
| `LA_SigLA_All` | 372 | **3** | 1.652 / 1.07 / 6 / `0.2295` | 5.284 / -0.984 / 17 / `0.9082` | 1.48 / 1.316 / 6 / `0.1896` | 0 | 0 | 1 |
| `LA_SigLA_Admin` | 349 | **2** | 1.472 / 0.439 / 8 / `0.4591` | 5.42 / -1.525 / 12 / `0.9800` | 1.452 / 0.469 / 7 / `0.4132` | 0 | 0 | 0 |
| `LA_SigLA_Votive` | 20 | **1** | 0 / inf / 0 / `<= 0.0020` | 0.048 / 4.453 / 1 / `0.0499` | 0.06 / 3.958 / 1 / `0.0619` | 0 | 0 | 0 |
| `LA_Kaphtor_All` | 484 | **7** | 2.164 / 3.161 / 10 / `0.0180` | 7.076 / -0.028 / 17 / `0.5569` | 2.296 / 3.28 / 8 / `0.0100` | 0 | 0 | 2 |
| `LA_Kaphtor_Admin` | 370 | **5** | 1.76 / 2.435 / 6 / `0.0359` | 5.884 / -0.349 / 16 / `0.6786` | 1.724 / 2.686 / 5 / `0.0240` | 0 | 0 | 1 |
| `LA_Kaphtor_Votive` | 115 | **1** | 0.074 / 3.439 / 2 / `0.0739` | 0.494 / 0.692 / 4 / `0.3752` | 0.08 / 3.391 / 1 / `0.0818` | 0 | 0 | 0 |

### Sensitivity Results (`len >= 2`, Final-Sign Same-Consonant Vowel Pairs)
| Corpus | Types | Obs | `S1` Mean / Z / `p` | `S2` Mean / Z / `p` | `S_GridPerm` Mean / Z / `p` |
|---|---:|---:|---|---|---|
| `LA_SigLA_All` | 519 | **23** | 18.162 / 1.251 / `0.1277` | 26.316 / -0.61 / `0.7505` | 14.588 / 2.217 / `0.0319` |
| `LA_Kaphtor_All` | 722 | **63** | 32.146 / 6.145 / `<= 0.0020` | 52.342 / 1.475 / `0.0998` | 32.176 / 5.532 / `<= 0.0020` |
| `LB_Full_TokenMatched_SigLA` | 473 | **10** | 3.676 / 3.426 / `0.0060` | 9.762 / 0.071 / `0.5130` | 4.076 / 3.087 / `0.0120` |
| `LB_NameHeavy_TokenMatched_SigLA` | 501 | **7** | 2.83 / 2.818 / `0.0100` | 9.958 / -0.879 / `0.8483` | 3.268 / 1.944 / `0.0599` |

### Surviving Linear A Vowel-Tier Pairs & Triplets — LA_SigLA_All (`len >= 3`)
- Final same-consonant pairs: **3**
- Final triplets: **0**
- Initial same-consonant pairs: **1** (`A-/JA-` pairs: **0**)

| Stem | Consonant | Vowels | Word Pair |
|---|---|---|---|
| `da-ta-` | `r` | `a/e` | `da-ta-ra` ↔ `da-ta-re` |
| `ja-sa-sa-ra-` | `m` | `a/e` | `ja-sa-sa-ra-ma` ↔ `ja-sa-sa-ra-me` |
| `ta-na-` | `t` | `e/i` | `ta-na-te` ↔ `ta-na-ti` |

### Surviving Linear A Vowel-Tier Pairs & Triplets — LA_Kaphtor_All (`len >= 3`)
- Final same-consonant pairs: **7**
- Final triplets: **0**
- Initial same-consonant pairs: **1** (`A-/JA-` pairs: **3**)

| Stem | Consonant | Vowels | Word Pair |
|---|---|---|---|
| `a-da-` | `r` | `a/o` | `a-da-ra` ↔ `a-da-ro` |
| `da-ta-` | `r` | `a/e` | `da-ta-ra` ↔ `da-ta-re` |
| `ja-sa-sa-ra-` | `m` | `a/e` | `ja-sa-sa-ra-ma` ↔ `ja-sa-sa-ra-me` |
| `ku-zu-` | `n` | `a/i` | `ku-zu-na` ↔ `ku-zu-ni` |
| `si-da-` | `r` | `e/o` | `si-da-re` ↔ `si-da-ro` |
| `ta-na-` | `t` | `e/i` | `ta-na-te` ↔ `ta-na-ti` |
| `u-ta-i-` | `s` | `e/i` | `u-ta-i-se` ↔ `u-ta-i-si` |
