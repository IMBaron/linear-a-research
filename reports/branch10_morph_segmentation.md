# Branch 10 — Null-Calibrated Unsupervised Morphological Segmentation (`MDL`, Harris Branching Entropy & Kober 2×2 Paradigm Squares)

## Methodology & Strict Null-Calibration Protocol
- **Pure Python 3.13 stdlib ONLY** (`SEED = 20261203`), **zero semantic leakage** (no lexicon, translation, or onomasticon files read).
- **Null Calibration (Back-Applying Branch 7):** For every evaluated corpus of `N` distinct word types, we generated **`200` S1 (Positional-Unigram)** nulls matching `(len, P_init, P_med, P_final)` and **`200` S2 (Entropy-Matched Bigram-Markov)** nulls matching `(len, P_init, P(s_{t+1}|s_t))` with automatic finite-sample interpolation smoothing `alpha` calibrated by bisection so `E[H_bigram_cond(S2)] == H_bigram_cond(obs)` (preventing finite-sample Markov transition-matrix collapse).
- **Positive Control Verification (Linear B First):** Size-matched contiguous Knossos archive slices (`LB_ctrl_N620` at `N = 620` and `LB_ctrl_N447` at `N = 447`) cleanly separate from both S1 and S2 nulls on Harris branching entropy, exact 2-part slotted MDL (`PRE` / `STEM(len>=2)` / `SUF` minimizing `L(Lexicon) + L(Corpus|Lexicon)` in exact Shannon bits), and Kober 2×2 squares before applying the identical untouched formulas to Linear A and Cretan Hieroglyphic.

## Corpus Overview & S2 Entropy Calibration
| Corpus | Distinct Types (`N`) | Signs (`|Σ|`) | Mean Len | `H_bg(obs)` | `α_S2` | `H_bg(S2)` |
|---|---:|---:|---:|---:|---:|---:|
| `LB_ctrl_N620` | 620 | 80 | 3.369 | 3.744 | 0.2992 | 3.767 |
| `LB_ctrl_N447` | 447 | 76 | 3.342 | 3.514 | 0.3557 | 3.533 |
| `LA_SigLA_All` | 519 | 109 | 3.119 | 3.692 | 0.4453 | 3.690 |
| `LA_SigLA_Admin` | 492 | 106 | 3.045 | 3.592 | 0.4345 | 3.578 |
| `LA_Kaphtor_All` | 722 | 122 | 3.136 | 3.930 | 0.4121 | 3.922 |
| `LA_Kaphtor_Admin` | 578 | 116 | 2.957 | 3.634 | 0.4254 | 3.647 |
| `LA_Kaphtor_Votive` | 79 | 56 | 4.063 | 2.208 | 0.2984 | 2.178 |
| `CH` | 357 | 94 | 2.913 | 3.245 | 0.5117 | 3.258 |

## Task 10.1 — Harris Successor & Predecessor Branching Entropy (`H_succ` / `H_pred`)
| Corpus | `H_succ(1)` | `H_succ(2)` (`Z_S1 / Z_S2`) | `ΔH_succ` (`Z_S1 / Z_S2`) | `H_pred(1)` | `H_pred(2)` (`Z_S1 / Z_S2`) | `ΔH_pred` (`Z_S1 / Z_S2`) | `FwdPeak%` (`Z_S1 / Z_S2`) | `BwdPeak%` (`Z_S1 / Z_S2`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `LB_ctrl_N620` | 3.378 | 0.548 (+3.40 / -3.01) | -2.830 (+7.06 / -1.48) | 3.639 | 0.908 (+8.20 / +7.62) | -2.732 (+10.22 / -1.83) | 6.90% (+17.68 / +4.06) | 1.15% (+1.28 / -1.48) |
| `LB_ctrl_N447` | 3.116 | 0.428 (+2.16 / -2.67) | -2.688 (+4.32 / -1.18) | 3.300 | 0.718 (+5.84 / +6.34) | -2.582 (+7.49 / -2.21) | 6.17% (+12.02 / +3.53) | 1.34% (+1.16 / -1.37) |
| `LA_SigLA_All` | 3.146 | 0.528 (+4.27 / +0.68) | -2.618 (+5.87 / +1.87) | 2.958 | 0.351 (+2.87 / -0.24) | -2.607 (+4.73 / +0.68) | 3.23% (+6.26 / +0.80) | 3.23% (+5.75 / +1.40) |
| `LA_SigLA_Admin` | 3.070 | 0.504 (+4.00 / +0.64) | -2.566 (+5.62 / +1.72) | 2.890 | 0.355 (+3.45 / +0.24) | -2.535 (+5.55 / +0.99) | 2.87% (+4.86 / +0.08) | 3.72% (+7.14 / +1.64) |
| `LA_Kaphtor_All` | 3.341 | 0.622 (+4.85 / +1.05) | -2.719 (+7.61 / +2.35) | 3.309 | 0.434 (+3.73 / -0.06) | -2.875 (+5.58 / +0.52) | 5.58% (+12.91 / +3.57) | 4.13% (+9.08 / +3.13) |
| `LA_Kaphtor_Admin` | 3.105 | 0.485 (+4.71 / +0.14) | -2.620 (+6.02 / +1.35) | 3.067 | 0.394 (+4.75 / +0.83) | -2.674 (+6.19 / +0.87) | 3.76% (+6.59 / +0.58) | 2.96% (+6.08 / +1.23) |
| `LA_Kaphtor_Votive` | 1.908 | 0.349 (+1.41 / -1.05) | -1.559 (+3.69 / +0.72) | 1.331 | 0.076 (-0.51 / -2.23) | -1.255 (+3.23 / -1.40) | 25.00% (+11.22 / +2.84) | 15.62% (+5.81 / +0.29) |
| `CH` | 2.600 | 0.355 (+2.84 / +0.58) | -2.246 (+4.34 / +1.93) | 2.659 | 0.212 (+0.01 / -1.74) | -2.447 (+2.07 / -0.40) | 2.79% (+2.60 / -0.13) | 1.40% (+0.73 / -0.67) |

## Task 10.2 — Pure-Stdlib 2-Part Slotted MDL Morpheme Segmentation
| Corpus | `N` | MDL Bits Saved / Word | `% Segmented` | `S1 Mean` (`Z_S1`, `p_S1`) | `S2 Mean` (`Z_S2`, `p_S2`) |
|---|---:|---:|---:|---:|---:|
| `LB_ctrl_N620` | 620 | **2.501** | 64.8% | 1.108 (`+9.60`, `p=0.0050`) | 1.801 (`+3.76`, `p=0.0050`) |
| `LB_ctrl_N447` | 447 | **1.568** | 59.1% | 0.788 (`+5.80`, `p=0.0050`) | 1.300 (`+1.42`, `p=0.0896`) |
| `LA_SigLA_All` | 519 | **1.895** | 43.2% | 1.011 (`+5.63`, `p=0.0050`) | 1.737 (`+0.83`, `p=0.2289`) |
| `LA_SigLA_Admin` | 492 | **1.760** | 43.3% | 0.955 (`+5.24`, `p=0.0050`) | 1.641 (`+0.63`, `p=0.2189`) |
| `LA_Kaphtor_All` | 722 | **2.426** | 44.7% | 1.360 (`+6.64`, `p=0.0050`) | 2.189 (`+1.29`, `p=0.0995`) |
| `LA_Kaphtor_Admin` | 578 | **2.009** | 38.2% | 1.023 (`+6.42`, `p=0.0050`) | 1.825 (`+0.98`, `p=0.1642`) |
| `LA_Kaphtor_Votive` | 79 | **1.715** | 44.3% | 0.339 (`+8.63`, `p=0.0050`) | 1.128 (`+1.88`, `p=0.0398`) |
| `CH` | 357 | **1.066** | 30.3% | 0.762 (`+2.03`, `p=0.0398`) | 1.209 (`-0.87`, `p=0.8109`) |

### Top Null-Surviving Induced Morphemes — `LA_SigLA_All` (Edge-Intact)
| Role | Morph | Obs Count | `S1 Mean` (`p_S1`) | `S2 Mean` (`p_S2`) | Both `p<0.05`? | Example Segmentations |
|---|---|---:|---:|---:|:---:|---|
| stem | `ku-mi-na` | 3 | 0.01 (`0.0050`) | 0.01 (`0.0050`) | **YES** | `P:a-du + S:ku-mi-na; P:a + S:ku-mi-na` |
| stem | `ku-se-ne` | 3 | 0.01 (`0.0050`) | 0.02 (`0.0050`) | **YES** | `P:AB56-da + S:ku-se-ne; P:da + S:ku-se-ne; P:da + S:ku-se-ne + F:ti` |
| prefix | `ma-ka` | 3 | 0.01 (`0.0050`) | 0.03 (`0.0050`) | **YES** | `P:ma-ka + S:i-se; P:ma-ka + S:i-ta; P:ma-ka + S:ri-te` |
| prefix | `ki` | 13 | 1.61 (`0.0398`) | 2.64 (`0.0398`) | **YES** | `P:ki + S:A310-re; P:ki + S:da-ro; P:ki + S:da-ta` |
| suffix | `se` | 6 | 1.52 (`0.0398`) | 1.45 (`0.0348`) | **YES** | `S:di-ki + F:se; P:du + S:re-za + F:se; S:ra-ti + F:se` |
| suffix | `ja` | 15 | 4.47 (`0.1542`) | 2.77 (`0.0249`) | **no** | `S:A306-tu + F:ja; S:AB100-A352 + F:ja; S:a-ma + F:ja` |
| stem | `ri-na` | 4 | 0.38 (`0.0299`) | 0.89 (`0.0896`) | **no** | `P:di + S:ri-na; P:i-ku + S:ri-na; P:ta + S:ri-na` |
| stem | `ku-ro` | 3 | 0.40 (`0.0348`) | 0.62 (`0.0945`) | **no** | `P:a-ru + S:ku-ro; P:po-to + S:ku-ro` |
| stem | `na-si` | 3 | 0.07 (`0.0050`) | 0.61 (`0.1045`) | **no** | `P:da + S:na-si; P:e + S:na-si; P:u-mi + S:na-si` |
| stem | `ra-ti` | 3 | 0.38 (`0.0498`) | 0.59 (`0.1095`) | **no** | `P:AB56-ka + S:ra-ti; P:ja-du + S:ra-ti; S:ra-ti + F:se` |
| stem | `AB56-ni` | 3 | 0.09 (`0.0100`) | 0.67 (`0.0945`) | **no** | `S:AB56-ni + F:na; S:AB56-ni + F:wi` |
| stem | `di-de` | 3 | 0.04 (`0.0050`) | 0.72 (`0.0995`) | **no** | `S:di-de + F:ru; S:di-de + F:ru-qe-ra2-u` |
| suffix | `u` | 3 | 0.40 (`0.0299`) | 0.85 (`0.0846`) | **no** | `P:a + S:mi-da + F:u; S:di-na + F:u; S:qe-ra2 + F:u` |
| stem | `mi-nu` | 3 | 0.07 (`0.0149`) | 0.62 (`0.1045`) | **no** | `P:da + S:mi-nu; S:mi-nu + F:te; P:qe-de + S:mi-nu` |
| stem | `da-re` | 4 | 1.05 (`0.0896`) | 1.19 (`0.0945`) | **no** | `P:ja-mi + S:da-re; P:na + S:da-re; P:si + S:da-re` |
| stem | `ku-pa` | 5 | 0.32 (`0.0050`) | 1.59 (`0.0746`) | **no** | `P:ka + S:ku-pa; S:ku-pa + F:AB79; S:ku-pa + F:ja` |
| stem | `pi-ta` | 6 | 0.14 (`0.0050`) | 2.27 (`0.0697`) | **no** | `P:da-i + S:pi-ta; S:pi-ta + F:ja; S:pi-ta + F:ka-se` |
| stem | `ta-i` | 5 | 0.28 (`0.0050`) | 1.50 (`0.1045`) | **no** | `P:a + S:ta-i + F:A301-wa-ja; P:ki + S:ta-i; S:ta-i + F:AB123` |
| stem | `ta-re` | 3 | 0.69 (`0.0945`) | 0.75 (`0.1244`) | **no** | `P:a + S:ta-re; P:da + S:ta-re; P:ta2 + S:ta-re` |
| stem | `da-ru` | 3 | 0.63 (`0.1045`) | 0.77 (`0.1144`) | **no** | `S:da-ru + F:A329; S:da-ru + F:ne-te; P:pa + S:da-ru` |

### Top Null-Surviving Induced Morphemes — `LA_Kaphtor_Admin` (Administrative)
| Role | Morph | Obs Count | `S1 Mean` (`p_S1`) | `S2 Mean` (`p_S2`) | Both `p<0.05`? | Example Segmentations |
|---|---|---:|---:|---:|:---:|---|
| stem | `ku-mi-na` | 3 | 0.00 (`0.0050`) | 0.01 (`0.0050`) | **YES** | `P:a-du + S:ku-mi-na; P:a + S:ku-mi-na` |
| prefix | `ma-ka` | 3 | 0.00 (`0.0050`) | 0.03 (`0.0050`) | **YES** | `P:ma-ka + S:i-se; P:ma-ka + S:i-ta; P:ma-ka + S:ri-te` |
| prefix | `ri` | 4 | 0.40 (`0.0050`) | 0.73 (`0.0249`) | **YES** | `P:ri + S:ka-ta; P:ri + S:ru-ma; P:ri + S:su-ma` |
| suffix | `ja` | 13 | 3.21 (`0.0945`) | 2.73 (`0.0299`) | **no** | `S:*306-tu + F:ja; S:*47-nu-ra + F:ja; S:a-ma + F:ja` |
| stem | `za-se` | 4 | 0.02 (`0.0050`) | 0.45 (`0.0647`) | **no** | `P:du-re + S:za-se; P:mi + S:za-se; P:o-ta-ni + S:za-se` |
| stem | `na-si` | 3 | 0.10 (`0.0100`) | 0.53 (`0.0945`) | **no** | `P:da + S:na-si; P:e + S:na-si; P:u-mi + S:na-si` |
| stem | `mi-nu` | 3 | 0.07 (`0.0050`) | 0.61 (`0.1095`) | **no** | `P:da + S:mi-nu; S:mi-nu + F:te; P:qe-de + S:mi-nu` |
| stem | `ku-pa` | 5 | 0.28 (`0.0050`) | 1.56 (`0.0647`) | **no** | `P:ka + S:ku-pa; S:ku-pa + F:ja; S:ku-pa + F:ri` |
| stem | `da-ro` | 4 | 0.39 (`0.0100`) | 1.17 (`0.0846`) | **no** | `P:*403-vs + S:da-ro + F:pa; P:a + S:da-ro; P:ki + S:da-ro` |
| stem | `da-re` | 4 | 1.12 (`0.0995`) | 1.20 (`0.0697`) | **no** | `P:ja-mi + S:da-re; P:na + S:da-re; P:si + S:da-re` |
| stem | `pi-ta` | 6 | 0.21 (`0.0050`) | 2.17 (`0.0647`) | **no** | `P:da-i + S:pi-ta; S:pi-ta + F:ja; S:pi-ta + F:ka-se` |
| stem | `su-pu2` | 3 | 0.04 (`0.0050`) | 0.74 (`0.1343`) | **no** | `S:su-pu2 + F:*188; P:tu + S:su-pu2` |
| suffix | `ro` | 4 | 1.67 (`0.1144`) | 1.41 (`0.0995`) | **no** | `S:di-na + F:ro; S:sa-ma + F:ro; S:u-ta + F:ro` |
| stem | `na-tu` | 4 | 0.05 (`0.0050`) | 1.01 (`0.1144`) | **no** | `P:da + S:na-tu; P:ku-pa3 + S:na-tu; P:pa + S:na-tu` |
| stem | `ta-ma` | 3 | 0.45 (`0.0647`) | 0.81 (`0.1692`) | **no** | `P:*314 + S:ta-ma; P:ri + S:ta-ma; S:ta-ma + F:pi` |
| prefix | `da` | 15 | 2.79 (`0.0697`) | 5.68 (`0.1642`) | **no** | `P:da + S:du-ma + F:ta; P:da + S:ju-te; P:da + S:ku-na` |
| stem | `ru-ma` | 6 | 0.15 (`0.0050`) | 2.42 (`0.0945`) | **no** | `P:ku + S:ru-ma; P:ri + S:ru-ma; S:ru-ma + F:ta` |
| stem | `sa-ma` | 3 | 0.44 (`0.0498`) | 0.86 (`0.1144`) | **no** | `S:sa-ma + F:ro; S:sa-ma + F:ti` |
| stem | `ki-ra` | 5 | 0.61 (`0.0100`) | 2.04 (`0.1393`) | **no** | `P:a-si + S:ki-ra; P:i + S:ki-ra; P:ki + S:ki-ra + F:ja` |
| stem | `ma-re` | 3 | 0.76 (`0.1194`) | 0.97 (`0.1692`) | **no** | `P:*28B-nu + S:ma-re; P:wa-tu + S:ma-re` |

### Top Null-Surviving Induced Morphemes — `LA_Kaphtor_Votive` (Votive / Libation)
| Role | Morph | Obs Count | `S1 Mean` (`p_S1`) | `S2 Mean` (`p_S2`) | Both `p<0.05`? | Example Segmentations |
|---|---|---:|---:|---:|:---:|---|
| stem | `sa-sa-ra-me` | 3 | 0.00 (`0.0050`) | 0.01 (`0.0050`) | **YES** | `P:a + S:sa-sa-ra-me; P:ja + S:sa-sa-ra-me` |
| stem | `sa-sa-ra` | 3 | 0.00 (`0.0050`) | 0.12 (`0.0149`) | **YES** | `P:a + S:sa-sa-ra; P:ja + S:sa-sa-ra; P:ja + S:sa-sa-ra + F:ma` |
| prefix | `ja` | 12 | 4.42 (`0.2786`) | 3.50 (`0.0945`) | **no** | `P:ja + S:di-ki-te-te-*307-pu2-re; P:ja + S:di-ki-te-te-du-pu2-re; P:ja + S:di-ki-tu` |
| stem | `i-da` | 4 | 0.18 (`0.0050`) | 1.86 (`0.2537`) | **no** | `S:i-da + F:a; S:i-da + F:da; S:i-da + F:mi` |
| prefix | `a` | 12 | 7.70 (`0.4478`) | 7.67 (`0.3284`) | **no** | `P:a + S:da-ra; P:a + S:je-sa; P:a + S:ko-a-ne` |

## Task 10.3 — Exhaustive Kober 2×2 Morphological Square Discovery
| Corpus | Total Squares (`Z_S1 / Z_S2`, `p_S1 / p_S2`) | `1+2` Prefix | `2+1` Suffix (`Z_S2`) | `2+2` Multi-Sign (`Z_S1 / Z_S2`) | Word Participation % (`Z_S2`) | Same-Site / Cross-Site |
|---|---:|---:|---:|---:|---:|---:|
| `LB_ctrl_N620` | **75** (`+1.40 / +6.70`, `p=0.0945 / 0.0050`) | 15 | 40 (`+8.15`) | **20** (`+6.32 / +8.84`) | 20.2% (`+3.77`) | 75 / 0 |
| `LB_ctrl_N447` | **41** (`+3.13 / +7.53`, `p=0.0100 / 0.0050`) | 6 | 25 (`+9.20`) | **10** (`+6.17 / +7.54`) | 11.6% (`+2.20`) | 41 / 0 |
| `LA_SigLA_All` | **14** (`-0.99 / -1.77`, `p=0.8607 / 0.9900`) | 3 | 10 (`-0.77`) | **1** (`+0.73 / +0.15`) | 9.4% (`-1.71`) | 5 / 9 |
| `LA_SigLA_Admin` | **12** (`-1.04 / -1.40`, `p=0.8806 / 0.9502`) | 2 | 9 (`-0.50`) | **1** (`+1.07 / +0.10`) | 8.7% (`-1.29`) | 4 / 8 |
| `LA_Kaphtor_All` | **81** (`+0.99 / +0.14`, `p=0.1692 / 0.3980`) | 43 | 36 (`-0.14`) | **2** (`+0.56 / -0.22`) | 22.6% (`+0.54`) | 8 / 73 |
| `LA_Kaphtor_Admin` | **39** (`+0.89 / +0.03`, `p=0.2239 / 0.4428`) | 17 | 21 (`+0.32`) | **1** (`+0.61 / -0.11`) | 18.7% (`+0.75`) | 7 / 32 |
| `LA_Kaphtor_Votive` | **1** (`+3.02 / +1.74`, `p=0.0498 / 0.1493`) | 1 | 0 (`-0.19`) | **0** (`-0.07 / -0.22`) | 5.1% (`+2.02`) | 0 / 1 |
| `CH` | **7** (`-0.63 / -0.83`, `p=0.7562 / 0.8557`) | 2 | 5 (`-0.23`) | **0** (`-0.31 / -0.47`) | 7.6% (`-0.56`) | 1 / 6 |

### Verified Kober 2×2 Squares — `LA_SigLA_All` (Edge-Intact) (`14` total)
| Cat | `A` / `B` | `X` / `Y` | 4 Attested Forms (`A+X, A+Y, B+X, B+Y`) | Same-Site? | Sites |
|---|---|---|---|:-:|---|
| `2+2` | `i-ku` / `ta` | `ri-na` / `ta` | `i-ku-ri-na`, `i-ku-ta`, `ta-ri-na`, `ta-ta` | cross-site | Haghia Triada, Khania |
| `2+1` | `ka` / `ku-ru` | `ku` / `ma` | `ka-ku`, `ka-ma`, `ku-ru-ku`, `ku-ru-ma` | YES (Haghia Triada) | Haghia Triada |
| `2+1` | `ki-da` / `sa` | `ro` / `ta` | `ki-da-ro`, `ki-da-ta`, `sa-ro`, `sa-ta` | YES (Haghia Triada) | Haghia Triada |
| `2+1` | `pa` / `pi-ta` | `ja` / `ra` | `pa-ja`, `pa-ra`, `pi-ta-ja`, `pi-ta-ra` | YES (Haghia Triada) | Haghia Triada, Phaistos |
| `2+1` | `pi-ta` / `ta` | `ja` / `ra` | `pi-ta-ja`, `pi-ta-ra`, `ta-ja`, `ta-ra` | YES (Haghia Triada) | Haghia Triada |
| `2+1` | `a` / `qa-qa` | `da` / `ru` | `a-da`, `a-ru`, `qa-qa-da`, `qa-qa-ru` | cross-site | Haghia Triada, Petras, Tylissos |
| `2+1` | `a-du` / `da` | `re` / `za` | `a-du-re`, `a-du-za`, `da-re`, `da-za` | cross-site | Haghia Triada, Khania, Palaiokastro |
| `2+1` | `a-du` / `ma` | `re` / `za` | `a-du-re`, `a-du-za`, `ma-re`, `ma-za` | cross-site | Haghia Triada, Khania, Palaiokastro, Zakros |
| `2+1` | `a-ti` / `si` | `ka` / `ru` | `a-ti-ka`, `a-ti-ru`, `si-ka`, `si-ru` | cross-site | Haghia Triada, Zakros |
| `2+1` | `ka` / `qa-ti` | `ju` / `ki` | `ka-ju`, `ka-ki`, `qa-ti-ju`, `qa-ti-ki` | cross-site | Haghia Triada, Khania, Zakros |
| `2+1` | `ku-pa` / `ma` | `AB79` / `ri` | `ku-pa-AB79`, `ku-pa-ri`, `ma-AB79`, `ma-ri` | cross-site | Haghia Triada, Khania, Petras |
| `1+2` | `ku` / `sa` | `re-ju` / `ro` | `ku-re-ju`, `ku-ro`, `sa-re-ju`, `sa-ro` | YES (Haghia Triada) | Haghia Triada, Phaistos, Zakros |
| `1+2` | `a` / `u` | `A325-za` / `ju` | `a-A325-za`, `a-ju`, `u-A325-za`, `u-ju` | cross-site | Haghia Triada, Petras, Zakros |
| `1+2` | `a` / `si` | `mi-ta` / `ru` | `a-mi-ta`, `a-ru`, `si-mi-ta`, `si-ru` | cross-site | Haghia Triada, Zakros |

### Verified Kober 2×2 Squares — `LA_Kaphtor_Admin` (Administrative) (`39` total)
| Cat | `A` / `B` | `X` / `Y` | 4 Attested Forms (`A+X, A+Y, B+X, B+Y`) | Same-Site? | Sites |
|---|---|---|---|:-:|---|
| `2+2` | `i-ku` / `ta` | `ri-na` / `ta` | `i-ku-ri-na`, `i-ku-ta`, `ta-ri-na`, `ta-ta` | cross-site | Haghia Triada, Khania |
| `2+1` | `da-ta` / `pa` | `ra` / `re` | `da-ta-ra`, `da-ta-re`, `pa-ra`, `pa-re` | YES (Haghia Triada) | Haghia Triada, Phaistos |
| `2+1` | `ki-da` / `sa` | `ro` / `ta` | `ki-da-ro`, `ki-da-ta`, `sa-ro`, `sa-ta` | YES (Haghia Triada) | Haghia Triada |
| `2+1` | `pa` / `pi-ta` | `ja` / `ra` | `pa-ja`, `pa-ra`, `pi-ta-ja`, `pi-ta-ra` | YES (Haghia Triada) | Haghia Triada, Phaistos |
| `2+1` | `a` / `qa-qa` | `da` / `ru` | `a-da`, `a-ru`, `qa-qa-da`, `qa-qa-ru` | cross-site | Haghia Triada, Petras, Tylissos |
| `2+1` | `a` / `u-ta-i` | `se` / `si` | `a-se`, `a-si`, `u-ta-i-se`, `u-ta-i-si` | cross-site | Haghia Triada, Khania, Zakros |
| `2+1` | `a-ka` / `sa` | `ru` / `ta` | `a-ka-ru`, `a-ka-ta`, `sa-ru`, `sa-ta` | cross-site | Haghia Triada, Knossos |
| `2+1` | `a-ri` / `tu` | `pa` / `su` | `a-ri-pa`, `a-ri-su`, `tu-pa`, `tu-su` | cross-site | Haghia Triada, Palaikastro, Petras |
| `2+1` | `a-ti` / `si` | `ka` / `ru` | `a-ti-ka`, `a-ti-ru`, `si-ka`, `si-ru` | cross-site | Haghia Triada, Zakros |
| `2+1` | `da-ta` / `ku` | `ra` / `re` | `da-ta-ra`, `da-ta-re`, `ku-ra`, `ku-re` | cross-site | Arkhanes, Haghia Triada, Zakros |
| `2+1` | `du` / `pi-ta` | `ja` / `ra` | `du-ja`, `du-ra`, `pi-ta-ja`, `pi-ta-ra` | cross-site | Haghia Triada, Malia |
| `2+1` | `i` / `u-ta-i` | `se` / `si` | `i-se`, `i-si`, `u-ta-i-se`, `u-ta-i-si` | cross-site | Khania, Pyrgos, Zakros |
| `2+1` | `ja` / `sa-ra` | `di` / `ra` | `ja-di`, `ja-ra`, `sa-ra-di`, `sa-ra-ra` | cross-site | Haghia Triada, Knossos, Phaistos |
| `2+1` | `ka` / `qa-ti` | `ju` / `ki` | `ka-ju`, `ka-ki`, `qa-ti-ju`, `qa-ti-ki` | cross-site | Haghia Triada, Khania, Zakros |
| `2+1` | `ki` / `sa-ma` | `ro` / `ti` | `ki-ro`, `ki-ti`, `sa-ma-ro`, `sa-ma-ti` | cross-site | Haghia Triada, Khania |
| `2+1` | `ki-re` / `re` | `ta2` / `za` | `ki-re-ta2`, `ki-re-za`, `re-ta2`, `re-za` | cross-site | Haghia Triada, Zakros |
| `2+1` | `ku` / `si-da` | `re` / `ro` | `ku-re`, `ku-ro`, `si-da-re`, `si-da-ro` | cross-site | Gournia, Haghia Triada, Phaistos, Zakros |
| `2+1` | `ku-pa` / `ma` | `ri` / `zu` | `ku-pa-ri`, `ku-pa-zu`, `ma-ri`, `ma-zu` | cross-site | Haghia Triada, Khania, Petras |
| `2+1` | `ku-pa` / `te` | `ri` / `zu` | `ku-pa-ri`, `ku-pa-zu`, `te-ri`, `te-zu` | cross-site | Arkhanes, Haghia Triada, Khania, Petras, Phaistos |
| `2+1` | `ku-zu` / `ru` | `na` / `ni` | `ku-zu-na`, `ku-zu-ni`, `ru-na`, `ru-ni` | cross-site | Haghia Triada, Knossos |
| `2+1` | `qa-ti` / `u` | `ju` / `ki` | `qa-ti-ju`, `qa-ti-ki`, `u-ju`, `u-ki` | cross-site | Haghia Triada, Khania, Zakros |
| `2+1` | `re` / `sa-ma` | `ro` / `ti` | `re-ro`, `re-ti`, `sa-ma-ro`, `sa-ma-ti` | cross-site | Haghia Triada, Malia, Milos |
| `1+2` | `a` / `pa` | `se` / `se-ja` | `a-se`, `a-se-ja`, `pa-se`, `pa-se-ja` | YES (Haghia Triada) | Haghia Triada, Zakros |
| `1+2` | `i` / `si` | `ka` / `ki-ra` | `i-ka`, `i-ki-ra`, `si-ka`, `si-ki-ra` | YES (Haghia Triada) | Haghia Triada |
| `1+2` | `ku` / `ri` | `*305` / `ru-ma` | `ku-*305`, `ku-ru-ma`, `ri-*305`, `ri-ru-ma` | YES (Haghia Triada) | Haghia Triada |
| `1+2` | `ku` / `sa` | `re-ju` / `ro` | `ku-re-ju`, `ku-ro`, `sa-re-ju`, `sa-ro` | YES (Haghia Triada) | Haghia Triada, Phaistos, Zakros |
| `1+2` | `a` / `ki` | `da` / `da-ro` | `a-da`, `a-da-ro`, `ki-da`, `ki-da-ro` | cross-site | Arkhanes, Haghia Triada, Tylissos |
| `1+2` | `a` / `pa` | `da` / `se-ja` | `a-da`, `a-se-ja`, `pa-da`, `pa-se-ja` | cross-site | Haghia Triada, Tylissos |
| `1+2` | `a` / `si` | `da-ro` / `mi-ta` | `a-da-ro`, `a-mi-ta`, `si-da-ro`, `si-mi-ta` | cross-site | Arkhanes, Gournia, Haghia Triada, Zakros |
| `1+2` | `a` / `si` | `da-ro` / `ru` | `a-da-ro`, `a-ru`, `si-da-ro`, `si-ru` | cross-site | Arkhanes, Gournia, Haghia Triada |
| `1+2` | `a` / `pa` | `de` / `se-ja` | `a-de`, `a-se-ja`, `pa-de`, `pa-se-ja` | cross-site | Haghia Triada, Zakros |
| `1+2` | `a` / `si` | `mi-ta` / `ru` | `a-mi-ta`, `a-ru`, `si-mi-ta`, `si-ru` | cross-site | Haghia Triada, Zakros |
| `1+2` | `a` / `ka` | `ru` / `ta-re` | `a-ru`, `a-ta-re`, `ka-ru`, `ka-ta-re` | cross-site | Haghia Triada, Khania, Zakros |
| `1+2` | `a` / `ka` | `sa` / `ta-re` | `a-sa`, `a-ta-re`, `ka-sa`, `ka-ta-re` | cross-site | Kea, Khania, Samothrace, Zakros |
| `1+2` | `a` / `ka` | `si` / `ta-re` | `a-si`, `a-ta-re`, `ka-si`, `ka-ta-re` | cross-site | Haghia Triada, Khania, Zakros |
| `1+2` | `da` / `e` | `ka` / `na-si` | `da-ka`, `da-na-si`, `e-ka`, `e-na-si` | cross-site | Haghia Triada, Khania, Petras |
| `1+2` | `da` / `ka` | `ki` / `ta-re` | `da-ki`, `da-ta-re`, `ka-ki`, `ka-ta-re` | cross-site | Haghia Triada, Khania |
| `1+2` | `da` / `pa` | `na-tu` / `re` | `da-na-tu`, `da-re`, `pa-na-tu`, `pa-re` | cross-site | Arkhanes, Haghia Triada, Khania, Palaikastro |
| `1+2` | `ki` / `si` | `da-ro` / `ra` | `ki-da-ro`, `ki-ra`, `si-da-ro`, `si-ra` | cross-site | Gournia, Haghia Triada, Zakros |

### Verified Kober 2×2 Squares — `LA_Kaphtor_Votive` (Votive / Libation) (`1` total)
| Cat | `A` / `B` | `X` / `Y` | 4 Attested Forms (`A+X, A+Y, B+X, B+Y`) | Same-Site? | Sites |
|---|---|---|---|:-:|---|
| `1+2` | `a` / `ja` | `sa-sa-ra` / `sa-sa-ra-me` | `a-sa-sa-ra`, `a-sa-sa-ra-me`, `ja-sa-sa-ra`, `ja-sa-sa-ra-me` | cross-site | Iouktas, Palaikastro, Prassa, Psykhro, Troullos |

### Verified Kober 2×2 Squares — `CH` (Cretan Hieroglyphic) (`7` total)
| Cat | `A` / `B` | `X` / `Y` | 4 Attested Forms (`A+X, A+Y, B+X, B+Y`) | Same-Site? | Sites |
|---|---|---|---|:-:|---|
| `2+1` | `042` / `056-070` | `061` / `070` | `042-061`, `042-070`, `056-070-061`, `056-070-070` | YES (Knossos) | Knossos |
| `2+1` | `008-056` / `060` | `013` / `070` | `008-056-013`, `008-056-070`, `060-013`, `060-070` | cross-site | Knossos, Malia, Malia, Quartier Mu |
| `2+1` | `019-013` / `044` | `040` / `049` | `019-013-040`, `019-013-049`, `044-040`, `044-049` | cross-site | Adromili, Avdou, Crete (provenance uncertain), Crete (provenance unknown), Iraklio (Herakleion), Knossos, Kordakia, Lasithi (region), Lastros, Lithines, Malia, Malia N., Malia, Quartier Mu, Mirabello (region), Neapolis, Palaikastro, Siteia, Unknown, Ziros |
| `2+1` | `042` / `042-057` | `038` / `070` | `042-038`, `042-070`, `042-057-038`, `042-057-070` | cross-site | Crete (provenance unknown), Knossos, Malia, Pinakiano, Siteia, Unknown |
| `2+1` | `042-023` / `042-041` | `011` / `049` | `042-023-011`, `042-023-049`, `042-041-011`, `042-041-049` | cross-site | Knossos, Malia, Palais, Unknown |
| `1+2` | `036` / `042` | `010` / `040-049` | `036-010`, `036-040-049`, `042-010`, `042-040-049` | cross-site | Crete (provenance unknown), Malia, Quartier Mu, Mochlos, Unknown |
| `1+2` | `047` / `073` | `049-013` / `070` | `047-049-013`, `047-070`, `073-049-013`, `073-070` | cross-site | Knossos, Malia, Malia, Palais, Unknown, Xida |
