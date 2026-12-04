# Branch 7 — Test I (`omission` vs. `plene`) Orthographic & False-Positive Diagnostic

Generated: `2026-12-04T06:28:02Z` | Runtime: `119.2s` | Master Seed: `20261203`

Every ablation in Tasks 7.1–7.2 is evaluated side-by-side on **Mycenaean Linear B (real Greek positive control)**, **Linear A raw `corpus.json` (505 types)**, and **Linear A strict edge-intact `sigla_db.json` (447 types)**.

## Executive Summary

1. **Task 7.1 (`omission` vs. `plene` Autopsy):** Greek (`diodorus`) is **100% byte-for-byte identical** across `omission` and `plene` (`train_identical=True`, `dev_identical=True`) because `load_family_splits` invokes `lid.diodorus_docs(signs)` without `mode`. By contrast, Semitic shifts massively (`JSD_pre=0.0413` bits, `JSD_suf=0.0712` bits): in `omission`, Semitic's pure-vowel prefix mass is `0.2715` (vs. `0.2669` in `plene`), and `p_pre` rises from `0.3929` to `0.5090`.
2. **Task 7.2(a) (Pure-Vowel Removal — Back-Applying Branch 4C):** Removing pure-vowel prefixes (`no_pure_vowel_pre`, `omission`): **Linear B → Greek** stays `5/5` wins (`p_M<=0.05`: `5/5`, mean `M=+429.00`), while **edge-intact Linear A → Semitic** goes to `5/5` wins (`p_M<=0.05`: `5/5`, mean `M=+12.34`). Removing pure vowels from both prefixes and suffixes (`no_pure_vowel_both`, `omission`): Linear B → Greek is `5/5` (`p_M<=0.05`: `5/5`), while edge-intact Linear A → Semitic is `5/5` (`p_M<=0.05`: `5/5`, mean `M=+13.94`).
3. **Task 7.2(b) (Permutation-Null Geometry, `omission`):** Under Kaphtor's consonant-only permutation (pure vowels fixed), edge-intact LA Semitic gets mean `Z_M=+2.38`, mean `p_M=0.00710` (`5/5`). Under `pure_vowel_plus_cons`, LA Semitic gets mean `Z_M=+2.30`, mean `p_M=0.00810` (`5/5`; LB Greek `5/5`). Under `full_cv_uniform`, LA Semitic gets mean `Z_M=+2.29`, mean `p_M=0.01609` (`5/5`; LB Greek `5/5`).
4. **Task 7.2(c) (Pair-Type Decomposition, edge-intact LA, `omission`):** `containment_1` (`38 pre / 43 suf`): `5/5` wins, mean `M=+18.67`, `p_M<=0.05`: `5/5`; `containment_2` (`23 pre / 21 suf`): `5/5` wins, mean `M=+8.57`, `p_M<=0.05`: `5/5`; `alternation_3` (`0 pre / 3 suf`): `0/5` wins, mean `M=-3.33`, `p_M<=0.05`: `0/5`.
5. **Task 7.2(d) (Same-Site vs. Cross-Site Split, edge-intact LA, `omission`):** Same-site pairs (`36 pre / 23 suf`): `5/5` Semitic wins, mean `M=+8.77`, `p_M<=0.05`: `1/5`. Cross-site pairs (`25 pre / 44 suf`): `5/5` Semitic wins, mean `M=+20.17`, `p_M<=0.05`: `5/5`.
6. **Task 7.3 (LOFO Real-Language Isolate Stress Test, 6 non-Semitic families × 10 draws):** Across 60 held-out non-Semitic isolate draws (`N<=447`), Semitic falsely wins & passes `p_M<=0.05` in **`9/60` (`15.0%`)** in `omission` (Semitic winner rate `26.7%`) and **`2/60` (`3.3%`)** in `plene`.
7. **Task 7.4 (Synthetic Zero-Morphology Nulls, `N=447`, 20 reps each, `omission`):** Semitic false-positive rate (`winner==semitic` & `p_M<=0.05`): **S1 Positional Unigram** `11/20` (`55%`, mean `M=+2.89`), **S2 Bigram Markov** `10/20` (`50%`, mean `M=+1.81`), **S3 Same-Slot Variant Null** `16/20` (`80%`, mean `M=+9.93`).

## 1. Task 7.1 — Orthographic Projection Autopsy (`omission` vs. `plene`)

- **Greek (`diodorus`) identity check:** `train_identical=True` (`40540` tokens), `dev_identical=True` (`19377` tokens), `model_pre_dist_max_diff=0.0`, `model_suf_dist_max_diff=0.0`.

### Trained `BoundAffixModel` Comparison (`max_types=2500`, `seed=20261123`)

| Family | `om` n_pre | `om` n_suf | `om` p_pre | `pl` n_pre | `pl` n_suf | `pl` p_pre | `om` V-pre | `pl` V-pre | `om` V-suf | `pl` V-suf | JSD_pre (bits) | JSD_suf (bits) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `anatolian` | 534 | 835 | 0.3902 | 399 | 538 | 0.4260 | 0.2072 | 0.1662 | 0.0433 | 0.0174 | 0.0370 | 0.0939 |
| `greek` | 315 | 574 | 0.3547 | 315 | 574 | 0.3547 | 0.3366 | 0.3366 | 0.1007 | 0.1007 | 0.0000 | 0.0000 |
| `hattic` | 192 | 309 | 0.3837 | 156 | 219 | 0.4164 | 0.2387 | 0.2494 | 0.1063 | 0.0713 | 0.0276 | 0.0520 |
| `hurrian` | 757 | 1602 | 0.3211 | 611 | 1231 | 0.3319 | 0.3206 | 0.3154 | 0.0711 | 0.0559 | 0.0123 | 0.0322 |
| `latin` | 80 | 194 | 0.2935 | 30 | 45 | 0.4026 | 0.1912 | 0.1871 | 0.0626 | 0.0614 | 0.0952 | 0.2967 |
| `semitic` | 298 | 461 | 0.3929 | 253 | 244 | 0.5090 | 0.2715 | 0.2669 | 0.1126 | 0.0390 | 0.0413 | 0.0712 |
| `sumerian` | 57 | 59 | 0.4915 | 165 | 101 | 0.6194 | 0.2254 | 0.2575 | 0.0396 | 0.0192 | 0.0596 | 0.0893 |

### Top-10 Semitic Prefix Probability Shifts (`omission` vs. `plene`)

| Sign | Pure V? | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |
|---|---|---:|---:|---:|---:|---:|---:|
| `WA` | False | 0.15416 | 0.10491 | +0.04925 | +0.385 | 3 | +1.155 |
| `PI` | False | 0.04775 | 0.07304 | -0.02529 | -0.425 | 1 | -0.425 |
| `ME` | False | 0.01501 | 0.03586 | -0.02085 | -0.871 | 0 | -0.000 |
| `KI` | False | 0.02319 | 0.04382 | -0.02063 | -0.636 | 1 | -0.636 |
| `PA` | False | 0.03411 | 0.05445 | -0.02034 | -0.468 | 1 | -0.468 |
| `U` | True | 0.09141 | 0.07835 | +0.01305 | +0.154 | 2 | +0.308 |
| `JE` | False | 0.02319 | 0.03586 | -0.01266 | -0.436 | 0 | -0.000 |
| `MI` | False | 0.02592 | 0.03851 | -0.01259 | -0.396 | 0 | -0.000 |
| `RI` | False | 0.06685 | 0.05445 | +0.01240 | +0.205 | 1 | +0.205 |
| `WE` | False | 0.01228 | 0.00133 | +0.01095 | +2.224 | 0 | +0.000 |

### Top-10 Semitic Suffix Probability Shifts (`omission` vs. `plene`)

| Sign | Pure V? | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |
|---|---|---:|---:|---:|---:|---:|---:|
| `A` | True | 0.04921 | 0.01876 | +0.03045 | +0.964 | 0 | +0.000 |
| `RI` | False | 0.05088 | 0.02165 | +0.02923 | +0.855 | 2 | +1.709 |
| `NA` | False | 0.01251 | 0.03896 | -0.02645 | -1.136 | 1 | -1.136 |
| `TO` | False | 0.02252 | 0.04762 | -0.02510 | -0.749 | 0 | -0.000 |
| `MI` | False | 0.01418 | 0.03896 | -0.02478 | -1.011 | 1 | -1.011 |
| `ME` | False | 0.00417 | 0.02742 | -0.02325 | -1.883 | 2 | -3.766 |
| `JA` | False | 0.03420 | 0.01587 | +0.01832 | +0.767 | 3 | +2.302 |
| `E` | True | 0.01918 | 0.00144 | +0.01774 | +2.587 | 2 | +5.175 |
| `DA` | False | 0.00584 | 0.02165 | -0.01581 | -1.310 | 2 | -2.621 |
| `SU` | False | 0.02752 | 0.01299 | +0.01454 | +0.751 | 1 | +0.751 |

### Spotlight on Key Diagnostic Semitic Signs (`I-`, `A-`, `WA-`; `-SE`, `-RE`, `-RO`, `-TI`, `-TA`)

| Side | Sign | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |
|---|---|---:|---:|---:|---:|---:|---:|
| `pre` | `I` | 0.03683 | 0.03320 | +0.00363 | +0.104 | 6 | +0.623 |
| `pre` | `A` | 0.11323 | 0.11819 | -0.00496 | -0.043 | 15 | -0.643 |
| `pre` | `WA` | 0.15416 | 0.10491 | +0.04925 | +0.385 | 3 | +1.155 |
| `suf` | `SE` | 0.03086 | 0.02742 | +0.00344 | +0.118 | 6 | +0.710 |
| `suf` | `RE` | 0.02752 | 0.03896 | -0.01144 | -0.347 | 4 | -1.390 |
| `suf` | `RO` | 0.01918 | 0.00722 | +0.01197 | +0.978 | 4 | +3.911 |
| `suf` | `TI` | 0.03586 | 0.02742 | +0.00845 | +0.269 | 5 | +1.343 |
| `suf` | `TA` | 0.04587 | 0.04473 | +0.00114 | +0.025 | 6 | +0.151 |

## 2. Task 7.2 — Surgical Ablations & Back-Application of Branches 4B.3 & 4C (`5` seeds, `n_perm=2000`)

### 2(a) Pure-Vowel Removal (Back-Applying Branch 4C's 80–94% Aegean Initial-Vowel Universal)

| Mode | Variant | Corpus | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `omission` | `baseline_unmodified` | Linear B (control) | `greek` | 5/5 | 5/5 | +515.04 | +2.00 | 0.02479 | `{'greek': 5}` |
| `omission` | `baseline_unmodified` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +35.02 | +2.53 | 0.00590 | `{'semitic': 5}` |
| `omission` | `baseline_unmodified` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +28.94 | +2.38 | 0.00710 | `{'semitic': 5}` |
| `omission` | `no_pure_vowel_pre` | Linear B (control) | `greek` | 5/5 | 5/5 | +429.00 | +2.00 | 0.02579 | `{'greek': 5}` |
| `omission` | `no_pure_vowel_pre` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +20.28 | +2.46 | 0.00890 | `{'semitic': 5}` |
| `omission` | `no_pure_vowel_pre` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +12.34 | +2.35 | 0.00870 | `{'semitic': 5}` |
| `omission` | `no_pure_vowel_both` | Linear B (control) | `greek` | 5/5 | 5/5 | +420.78 | +2.00 | 0.02419 | `{'greek': 5}` |
| `omission` | `no_pure_vowel_both` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +18.86 | +2.47 | 0.00870 | `{'semitic': 5}` |
| `omission` | `no_pure_vowel_both` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +13.94 | +2.35 | 0.00860 | `{'semitic': 5}` |
| `plene` | `baseline_unmodified` | Linear B (control) | `greek` | 5/5 | 2/5 | +424.64 | +1.73 | 0.06537 | `{'greek': 5}` |
| `plene` | `baseline_unmodified` | LA raw `corpus.json` | `semitic` | 4/5 | 0/5 | +11.42 | +0.57 | 0.31234 | `{'latin': 1, 'semitic': 4}` |
| `plene` | `baseline_unmodified` | LA edge-intact `sigla` | `semitic` | 4/5 | 0/5 | +15.11 | +0.81 | 0.24078 | `{'latin': 1, 'semitic': 4}` |
| `plene` | `no_pure_vowel_pre` | Linear B (control) | `greek` | 5/5 | 2/5 | +362.88 | +1.73 | 0.06527 | `{'greek': 5}` |
| `plene` | `no_pure_vowel_pre` | LA raw `corpus.json` | `semitic` | 3/5 | 0/5 | +1.92 | +0.38 | 0.36952 | `{'latin': 2, 'semitic': 3}` |
| `plene` | `no_pure_vowel_pre` | LA edge-intact `sigla` | `semitic` | 3/5 | 0/5 | +6.83 | +0.66 | 0.28316 | `{'latin': 2, 'semitic': 3}` |
| `plene` | `no_pure_vowel_both` | Linear B (control) | `greek` | 5/5 | 3/5 | +321.44 | +1.76 | 0.06087 | `{'greek': 5}` |
| `plene` | `no_pure_vowel_both` | LA raw `corpus.json` | `semitic` | 3/5 | 0/5 | +0.44 | +0.37 | 0.36971 | `{'latin': 2, 'semitic': 3}` |
| `plene` | `no_pure_vowel_both` | LA edge-intact `sigla` | `semitic` | 3/5 | 0/5 | +8.53 | +0.72 | 0.26947 | `{'latin': 2, 'semitic': 3}` |

### 2(b) Permutation-Null Geometry Check

| Mode | Null Geometry | Corpus | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M |
|---|---|---|---|---:|---:|---:|---:|---:|
| `omission` | `kaphtor_cons_only` | Linear B (control) | `greek` | 5/5 | 5/5 | +515.04 | +2.00 | 0.02479 |
| `omission` | `kaphtor_cons_only` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +35.02 | +2.53 | 0.00590 |
| `omission` | `kaphtor_cons_only` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +28.94 | +2.38 | 0.00710 |
| `omission` | `pure_vowel_plus_cons` | Linear B (control) | `greek` | 5/5 | 5/5 | +515.04 | +2.60 | 0.00450 |
| `omission` | `pure_vowel_plus_cons` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +35.02 | +2.58 | 0.00380 |
| `omission` | `pure_vowel_plus_cons` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +28.94 | +2.30 | 0.00810 |
| `omission` | `full_grid_c_and_v` | Linear B (control) | `greek` | 5/5 | 5/5 | +515.04 | +2.79 | 0.00110 |
| `omission` | `full_grid_c_and_v` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +35.02 | +2.82 | 0.00260 |
| `omission` | `full_grid_c_and_v` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +28.94 | +2.73 | 0.00500 |
| `omission` | `full_cv_uniform` | Linear B (control) | `greek` | 5/5 | 5/5 | +515.04 | +3.92 | 0.00050 |
| `omission` | `full_cv_uniform` | LA raw `corpus.json` | `semitic` | 5/5 | 5/5 | +35.02 | +2.44 | 0.01080 |
| `omission` | `full_cv_uniform` | LA edge-intact `sigla` | `semitic` | 5/5 | 5/5 | +28.94 | +2.29 | 0.01609 |
| `plene` | `kaphtor_cons_only` | Linear B (control) | `greek` | 5/5 | 2/5 | +424.64 | +1.73 | 0.06537 |
| `plene` | `kaphtor_cons_only` | LA raw `corpus.json` | `semitic` | 4/5 | 0/5 | +11.42 | +0.57 | 0.31234 |
| `plene` | `kaphtor_cons_only` | LA edge-intact `sigla` | `semitic` | 4/5 | 0/5 | +15.11 | +0.81 | 0.24078 |
| `plene` | `pure_vowel_plus_cons` | Linear B (control) | `greek` | 5/5 | 5/5 | +424.64 | +2.23 | 0.01949 |
| `plene` | `pure_vowel_plus_cons` | LA raw `corpus.json` | `semitic` | 4/5 | 0/5 | +11.42 | +0.90 | 0.20999 |
| `plene` | `pure_vowel_plus_cons` | LA edge-intact `sigla` | `semitic` | 4/5 | 1/5 | +15.11 | +1.07 | 0.16442 |
| `plene` | `full_grid_c_and_v` | Linear B (control) | `greek` | 5/5 | 5/5 | +424.64 | +3.02 | 0.00290 |
| `plene` | `full_grid_c_and_v` | LA raw `corpus.json` | `semitic` | 4/5 | 2/5 | +11.42 | +1.64 | 0.05357 |
| `plene` | `full_grid_c_and_v` | LA edge-intact `sigla` | `semitic` | 4/5 | 4/5 | +15.11 | +1.84 | 0.03338 |
| `plene` | `full_cv_uniform` | Linear B (control) | `greek` | 5/5 | 5/5 | +424.64 | +4.02 | 0.00070 |
| `plene` | `full_cv_uniform` | LA raw `corpus.json` | `semitic` | 4/5 | 2/5 | +11.42 | +1.53 | 0.07246 |
| `plene` | `full_cv_uniform` | LA edge-intact `sigla` | `semitic` | 4/5 | 1/5 | +15.11 | +1.53 | 0.06597 |

### 2(c) Pair-Type Decomposition (`containment_1` vs. `containment_2` vs. `alternation_3`)

| Mode | Pair Type | Corpus | `n_pre` / `n_suf` | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| `omission` | `containment_1` | Linear B (control) | 198 / 419 | `greek` | 5/5 | 5/5 | +237.49 | +2.32 | 0.00890 | `{'greek': 5}` |
| `omission` | `containment_1` | LA raw `corpus.json` | 42 / 50 | `semitic` | 5/5 | 3/5 | +14.45 | +1.70 | 0.05317 | `{'semitic': 5}` |
| `omission` | `containment_1` | LA edge-intact `sigla` | 38 / 43 | `semitic` | 5/5 | 5/5 | +18.67 | +1.89 | 0.02979 | `{'semitic': 5}` |
| `omission` | `containment_2` | Linear B (control) | 194 / 252 | `greek` | 5/5 | 5/5 | +152.27 | +1.99 | 0.02489 | `{'greek': 5}` |
| `omission` | `containment_2` | LA raw `corpus.json` | 18 / 32 | `semitic` | 5/5 | 5/5 | +14.79 | +2.98 | 0.00070 | `{'semitic': 5}` |
| `omission` | `containment_2` | LA edge-intact `sigla` | 23 / 21 | `semitic` | 5/5 | 5/5 | +8.57 | +2.20 | 0.01539 | `{'semitic': 5}` |
| `omission` | `alternation_3` | Linear B (control) | 63 / 179 | `greek` | 5/5 | 2/5 | +123.43 | +1.48 | 0.08046 | `{'greek': 5}` |
| `omission` | `alternation_3` | LA raw `corpus.json` | 2 / 4 | `semitic` | 4/5 | 0/5 | +2.05 | +1.08 | 0.16512 | `{'semitic': 4, 'greek': 1}` |
| `omission` | `alternation_3` | LA edge-intact `sigla` | 0 / 3 | `semitic` | 0/5 | 0/5 | -3.33 | -0.26 | 0.57741 | `{'greek': 5}` |
| `plene` | `containment_1` | Linear B (control) | 198 / 419 | `greek` | 5/5 | 5/5 | +150.66 | +2.00 | 0.02619 | `{'greek': 5}` |
| `plene` | `containment_1` | LA raw `corpus.json` | 42 / 50 | `semitic` | 3/5 | 0/5 | +2.43 | +0.26 | 0.40140 | `{'latin': 2, 'semitic': 3}` |
| `plene` | `containment_1` | LA edge-intact `sigla` | 38 / 43 | `semitic` | 4/5 | 0/5 | +2.90 | +0.77 | 0.24528 | `{'latin': 1, 'semitic': 4}` |
| `plene` | `containment_2` | Linear B (control) | 194 / 252 | `greek` | 5/5 | 3/5 | +126.25 | +1.65 | 0.07046 | `{'greek': 5}` |
| `plene` | `containment_2` | LA raw `corpus.json` | 18 / 32 | `semitic` | 5/5 | 3/5 | +9.48 | +1.70 | 0.04947 | `{'semitic': 5}` |
| `plene` | `containment_2` | LA edge-intact `sigla` | 23 / 21 | `semitic` | 5/5 | 3/5 | +12.35 | +1.52 | 0.12394 | `{'semitic': 5}` |
| `plene` | `alternation_3` | Linear B (control) | 63 / 179 | `greek` | 5/5 | 2/5 | +135.66 | +1.43 | 0.12414 | `{'greek': 5}` |
| `plene` | `alternation_3` | LA raw `corpus.json` | 2 / 4 | `semitic` | 1/5 | 0/5 | -2.38 | -0.48 | 0.65617 | `{'latin': 4, 'semitic': 1}` |
| `plene` | `alternation_3` | LA edge-intact `sigla` | 0 / 3 | `semitic` | 0/5 | 0/5 | -4.29 | -0.89 | 0.77351 | `{'latin': 4, 'hurrian': 1}` |

### 2(d) Same-Site vs. Cross-Site Split (Edge-Intact SigLA, Back-Applying Branch 4B.3)

| Mode | Site Split | `n_pre` / `n_suf` | `pre_rate` | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| `omission` | `same_site` | 36 / 23 | 0.6102 | `semitic` | 5/5 | 1/5 | +8.77 | +1.43 | 0.08446 | `{'semitic': 5}` |
| `omission` | `cross_site` | 25 / 44 | 0.3623 | `semitic` | 5/5 | 5/5 | +20.17 | +2.84 | 0.00300 | `{'semitic': 5}` |
| `plene` | `same_site` | 36 / 23 | 0.6102 | `semitic` | 4/5 | 0/5 | +6.46 | +0.44 | 0.34253 | `{'latin': 1, 'semitic': 4}` |
| `plene` | `cross_site` | 25 / 44 | 0.3623 | `semitic` | 5/5 | 1/5 | +7.04 | +1.08 | 0.16152 | `{'semitic': 5}` |

## 3. Task 7.3 — Leave-One-Family-Out (LOFO) Real-Language Isolate Stress Test (`N <= 447`, `10` draws, `n_perm=1000`)

### In-Model 1-Seed Sanity Check (True Family Kept IN the 7-Family Model)

| Mode | Held-Out Family | Pool | N | Winner | True-Fam M | True-Fam p_M | Semitic M | Semitic p_M |
|---|---|---|---:|---|---:|---:|---:|---:|
| `omission` | `anatolian` | `fam_dev` | 447 | `anatolian` | +12.07 | 0.01898 | -32.12 | 0.77123 |
| `omission` | `greek` | `fam_dev` | 447 | `greek` | +39.76 | 0.00100 | -39.76 | 1.00000 |
| `omission` | `hattic` | `fam_dev` | 282 | `hattic` | +41.53 | 0.01199 | -73.95 | 0.95405 |
| `omission` | `hurrian` | `fam_dev` | 447 | `hurrian` | +26.35 | 0.00100 | -55.63 | 0.97902 |
| `omission` | `latin` | `fam_dev` | 447 | `latin` | +15.36 | 0.00999 | -15.36 | 0.79221 |
| `omission` | `sumerian` | `fam_dev` | 84 | `sumerian` | +8.47 | 0.19780 | -13.64 | 0.84316 |
| `plene` | `anatolian` | `fam_dev` | 447 | `anatolian` | +18.79 | 0.00200 | -43.02 | 1.00000 |
| `plene` | `greek` | `fam_dev` | 447 | `greek` | +34.22 | 0.00100 | -34.22 | 1.00000 |
| `plene` | `hattic` | `fam_dev` | 298 | `hattic` | +30.14 | 0.00899 | -49.89 | 0.98901 |
| `plene` | `hurrian` | `fam_dev` | 447 | `hurrian` | +10.55 | 0.00999 | -64.88 | 0.99700 |
| `plene` | `latin` | `fam_dev` | 447 | `latin` | +4.10 | 0.04396 | -4.10 | 0.83417 |
| `plene` | `sumerian` | `fam_dev` | 112 | `sumerian` | +33.04 | 0.00100 | -35.01 | 0.99900 |

### LOFO Isolate Results (True Family REMOVED from Training Arms — 6 Remaining Arms)

| Mode | Held-Out Isolate | Source Pool | N | Semitic Wins (/10) | Semitic FP (`win & p<=0.05`) | Mean `M_sem` | Mean `p_M_sem` | Winner Counts |
|---|---|---|---:|---:|---:|---:|---:|---|
| `omission` | `anatolian` | `fam_dev` | 447 | 0/10 | **0/10 (0%)** | -24.01 | 0.55754 | `{'hurrian': 5, 'hattic': 5}` |
| `omission` | `greek` | `fam_dev` | 447 | 7/10 | **3/10 (30%)** | +6.52 | 0.18142 | `{'hattic': 2, 'semitic': 7, 'latin': 1}` |
| `omission` | `hattic` | `fam_train+dev` | 447 | 0/10 | **0/10 (0%)** | -38.32 | 0.44625 | `{'anatolian': 10}` |
| `omission` | `hurrian` | `fam_dev` | 447 | 0/10 | **0/10 (0%)** | -44.61 | 0.68152 | `{'anatolian': 10}` |
| `omission` | `latin` | `fam_dev` | 447 | 9/10 | **6/10 (60%)** | +3.92 | 0.06224 | `{'semitic': 9, 'hattic': 1}` |
| `omission` | `sumerian` | `fam_train+dev` | 305 | 0/10 | **0/10 (0%)** | -33.84 | 0.81918 | `{'hurrian': 10}` |
| `omission` | **ALL 6 ISOLATES** | — | — | **16/60 (26.7%)** | **9/60 (15.0%)** | -21.72 | 0.45803 | `{'hurrian': 15, 'hattic': 8, 'semitic': 16, 'latin': 1, 'anatolian': 20}` |
| `plene` | `anatolian` | `fam_dev` | 447 | 0/10 | **0/10 (0%)** | -27.49 | 0.94196 | `{'hurrian': 10}` |
| `plene` | `greek` | `fam_dev` | 447 | 5/10 | **0/10 (0%)** | -2.06 | 0.42198 | `{'latin': 4, 'semitic': 5, 'hattic': 1}` |
| `plene` | `hattic` | `fam_train+dev` | 447 | 0/10 | **0/10 (0%)** | -14.65 | 0.61259 | `{'anatolian': 7, 'hurrian': 3}` |
| `plene` | `hurrian` | `fam_dev` | 447 | 0/10 | **0/10 (0%)** | -31.50 | 0.83296 | `{'anatolian': 10}` |
| `plene` | `latin` | `fam_dev` | 447 | 4/10 | **2/10 (20%)** | -0.68 | 0.42597 | `{'semitic': 4, 'greek': 2, 'sumerian': 1, 'hattic': 2, 'anatolian': 1}` |
| `plene` | `sumerian` | `fam_train+dev` | 407 | 0/10 | **0/10 (0%)** | -17.16 | 0.34865 | `{'hurrian': 10}` |
| `plene` | **ALL 6 ISOLATES** | — | — | **9/60 (15.0%)** | **2/60 (3.3%)** | -15.59 | 0.59735 | `{'hurrian': 23, 'latin': 4, 'semitic': 9, 'hattic': 3, 'anatolian': 18, 'greek': 2, 'sumerian': 1}` |

## 4. Task 7.4 — Synthetic Open-CV Zero-Morphology Null Stress Test (`N=447`, `20` replicates, `n_perm=1000`)

| Mode | Generator / Corpus | Mean `n_pre` / `n_suf` | Mean `pre_rate` | Semitic Wins | Semitic FP (`win & p<=0.05`) | Mean `M_sem` | Mean `Z_M_sem` | Mean `p_M_sem` | Winner Counts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `omission` | **Real Edge-Intact LA (447)** | 61 / 67 | 0.4766 | 1/1 | 1/1 | +29.92 | +2.62 | 0.00200 | `{'semitic': 1}` |
| `omission` | `S1_positional_unigram` | 34.9 / 43.8 | 0.4422 | 12/20 (60%) | **11/20 (55%)** | +2.89 | +1.79 | 0.07108 | `{'sumerian': 8, 'semitic': 12}` |
| `omission` | `S2_bigram_markov` | 79.5 / 113.1 | 0.4134 | 10/20 (50%) | **10/20 (50%)** | +1.81 | +2.14 | 0.03422 | `{'semitic': 10, 'sumerian': 10}` |
| `omission` | `S3_same_slot_variant` | 82.3 / 94.6 | 0.4657 | 16/20 (80%) | **16/20 (80%)** | +9.93 | +2.25 | 0.01643 | `{'sumerian': 4, 'semitic': 16}` |
| `plene` | **Real Edge-Intact LA (447)** | 61 / 67 | 0.4766 | 0/1 | 0/1 | -0.12 | -0.02 | 0.50649 | `{'latin': 1}` |
| `plene` | `S1_positional_unigram` | 34.9 / 43.8 | 0.4422 | 13/20 (65%) | **6/20 (30%)** | +1.44 | +0.77 | 0.29955 | `{'sumerian': 2, 'semitic': 13, 'latin': 5}` |
| `plene` | `S2_bigram_markov` | 79.5 / 113.1 | 0.4134 | 17/20 (85%) | **7/20 (35%)** | +17.04 | +1.38 | 0.14905 | `{'semitic': 17, 'hattic': 2, 'sumerian': 1}` |
| `plene` | `S3_same_slot_variant` | 82.3 / 94.6 | 0.4657 | 16/20 (80%) | **3/20 (15%)** | +14.37 | +1.10 | 0.16139 | `{'semitic': 16, 'latin': 4}` |
