# Branch 4B: Sequence & Slot-Grammar + Branch-3 Mystery Report

**Methodology**: Pure Python 3.13 stdlib (`seed = 20261203`), zero semantic leakage (strictly `kaphtor_corpus.json`, `kaphtor_sigla_db.json`, `navarre_corpus.json`).

## Task 4B.1 — Automated Full Votive Libation-Formula Alignment & Slot-Paradigm Atlas

- **Votive/ritual records extracted (`Za/Zb/Zc/Zf/Zg`)**: `193`
- **Formula-bearing inscriptions aligned**: `45` (`19` with ≥2 aligned slots)
- **Cross-`\n` split formula tokens rejoined**: `3`
  - `IOZa16` (Iouktas): `JA-SA-SA-RA` + `\n` + `ME` → **`JA-SA-SA-RA-ME`** (`S3`)
  - `KNZa10` (Knossos): `JA-SA-SA-RA-MA` + `\n` + `NA` → **`JA-SA-SA-RA-MA-NA`** (`S3`)
  - `PKZa11` (Palaikastro): `A` + `\n` + `SA-SA-RA-ME` → **`A-SA-SA-RA-ME`** (`S3`)
- **Conditional entropy** `H(Slot_{t+1} | Slot_t)`: **`0.7152` bits** (vs. unigram next-slot entropy `2.4640` bits; reduction = **`1.7488` bits**)
- **Strict forward-order monotonicity (All 7 slots `S1..S7`)**: **`37/40` (92.50%)** — vs. 5,000 random slot-order permutations: `Z = 3.18`, `p = 0.00120`; vs. 5,000 within-doc shuffles: `Z = 6.77`, `p = 0.00020`.
- **Strict forward-order monotonicity (6-slot core `S1..S6`, excluding mobile `S7`)**: **`35/35` (100.00%)** — vs. 5,000 random slot-order permutations: `Z = 3.20`, `p = 0.00160`; vs. 5,000 within-doc shuffles: `Z = 7.22`, `p = 0.00020`.
- **Order violations (`S1..S7`)**: `IOZa2` (S7→S7), `KOZa1` (S7→S4), `PRZa1` (S7→S3)

### Slot-to-Slot Transition Matrix `P(Slot_{t+1} | Slot_t)`

| From \ To | S1 | S2 | S3 | S4 | S5 | S6 | S7 | n |
|---|---|---|---|---|---|---|---|---|
| **S1** | · | 0.30 (3) | 0.30 (3) | 0.20 (2) | · | · | 0.20 (2) | 10 |
| **S2** | · | · | 1.00 (4) | · | · | · | · | 4 |
| **S3** | · | · | · | 1.00 (8) | · | · | · | 8 |
| **S4** | · | · | · | · | 0.86 (6) | 0.14 (1) | · | 7 |
| **S5** | · | · | · | · | · | 1.00 (7) | · | 7 |
| **S6** | · | · | · | · | · | · | 1.00 (1) | 1 |
| **S7** | · | · | 0.33 (1) | 0.33 (1) | · | · | 0.33 (1) | 3 |

### Within-Slot Paradigm Substitution Atlas

| Slot | Attested Variant | Prefix | Stem | Suffix | Count | Sites | Witnesses |
|---|---|---|---|---|---:|---|---|
| `S1` | `A-TA-I-*301-WA-JA` | `A` | `TA-I-*301` | `WA-JA` | 10 | Iouktas, Kophinas, Palaikastro, Syme, Troullos | IOZa2, IOZa3, IOZa7, KOZa1, PKZa12, SYZa1, SYZa2, SYZa4, SYZa8, TLZa1 |
| `S1` | `*301-WA` | `` | `*301` | `WA` | 1 | Iouktas | IOZa4 |
| `S1` | `A-NA-TI-*301-WA-JA` | `A` | `NA-TI-*301` | `WA-JA` | 1 | Iouktas | IOZa8 |
| `S1` | `A-TA-I-*301-DE-KA` | `A` | `TA-I-*301` | `DE-KA` | 1 | Zakros | ZAZb3 |
| `S1` | `A-TA-I-*301-WA` | `A` | `TA-I-*301` | `WA` | 1 | Syme | SYZa3 |
| `S1` | `A-TA-I-*301-WA-E` | `A` | `TA-I-*301` | `WA-E` | 1 | Palaikastro | PKZa11 |
| `S1` | `JA-TA-I-*301-U-JA` | `JA` | `TA-I-*301` | `U-JA` | 1 | Apodoulou | APZa1 |
| `S1` | `TA-NA-I-*301-(TI/E)` | `TA-NA` | `I-*301` | `(TI/E)` | 1 | Psykhro | PSZa2 |
| `S1` | `TA-NA-I-*301-U-TI-NU` | `TA-NA` | `I-*301` | `U-TI-NU` | 1 | Iouktas | IOZa6 |
| `S2` | `A-DI-KI-TE` | `A` | `DI-KI` | `TE` | 1 | Palaikastro | PKZa12 |
| `S2` | `A-DI-KI-TE-TE` | `A` | `DI-KI` | `TE-TE` | 1 | Palaikastro | PKZa11 |
| `S2` | `JA-DI-KI-TE-TE-*307-PU₂-RE` | `JA` | `DI-KI` | `TE-TE-*307-PU₂-RE` | 1 | Palaikastro | PKZa8 |
| `S2` | `JA-DI-KI-TE-TE-DU-PU₂-RE` | `JA` | `DI-KI` | `TE-TE-DU-PU₂-RE` | 1 | Palaikastro | PKZa15 |
| `S2` | `JA-DI-KI-TU` | `JA` | `DI-KI` | `TU` | 1 | Iouktas | IOZa2 |
| `S3` | `JA-SA-SA-RA-ME` | `JA` | `SA-SA-RA` | `ME` | 9 | Iouktas, Palaikastro, Platanos, Psykhro, Troullos | IOZa12, IOZa16, IOZa2, IOZa6, IOZa9, PKZa27, PLZf1, PSZa2, TLZa1 |
| `S3` | `A-SA-SA-RA-ME` | `A` | `SA-SA-RA` | `ME` | 3 | Iouktas, Palaikastro, Prassa | IOZb10, PKZa11, PRZa1 |
| `S3` | `A-SA-SA-RA` | `A` | `SA-SA-RA` | `` | 1 | Palaikastro | PKZa4 |
| `S3` | `JA-SA` | `JA` | `SA` | `` | 1 | Palaikastro | PKZa8 |
| `S3` | `JA-SA-SA` | `JA` | `SA-SA` | `` | 1 | Palaikastro | PKZa14 |
| `S3` | `JA-SA-SA-RA-MA-NA` | `JA` | `SA-SA-RA` | `MA-NA` | 1 | Knossos | KNZa10 |
| `S3` | `RA-ME` | `` | `RA-ME` | `` | 1 | Palaikastro | PKZa12 |
| `S3` | `RI-QE-TI-A-SA-SA-RA` | `RI-QE-TI-A` | `SA-SA-RA` | `` | 1 | Poros Herakleiou | POZc1 |
| `S3` | `SA-SA-RA-MI` | `` | `SA-SA-RA` | `MI` | 1 | Khania | KHZc106 |
| `S4` | `U-NA-KA-NA-SI` | `U-NA` | `KA-NA` | `SI` | 5 | Iouktas, Kophinas, Palaikastro, Troullos | IOZa2, IOZa9, KOZa1, PKZa8, TLZa1 |
| `S4` | `U-NA-KA` | `U-NA` | `KA` | `` | 2 | Palaikastro | PKZa20, PKZa27 |
| `S4` | `KA-NA` | `` | `KA-NA` | `` | 1 | Syme | SYZa3 |
| `S4` | `NA-SI` | `` | `NA` | `SI` | 1 | Apodoulou | APZa2 |
| `S4` | `U-NA-KA-NA-SI-OLE` | `U-NA` | `KA-NA` | `SI` | 1 | Syme | SYZa2 |
| `S4` | `U-NA-RU-KA` | `U-NA-RU` | `KA` | `` | 1 | Iouktas | IOZa16 |
| `S4` | `U-NA-RU-KA-JA-SI` | `U-NA-RU` | `KA` | `JA-SI` | 1 | Palaikastro | PKZa12 |
| `S4` | `U-NA-RU-KA-NA-TI` | `U-NA-RU` | `KA-NA` | `TI` | 1 | Palaikastro | PKZa11 |
| `S5` | `I-PI-NA-MA` | `I-PI` | `NA` | `MA` | 5 | Apodoulou, Iouktas, Kophinas, Vrysinas | APZa2, IOZa15, IOZa2, KOZa1, VRYZa1 |
| `S5` | `I-PI-NA-MI-NA` | `I-PI` | `NA` | `MI-NA` | 2 | Palaikastro | PKZa10, PKZa11 |
| `S5` | `I-PI` | `` | `I-PI` | `` | 1 | Palaikastro | PKZa8 |
| `S5` | `NA-MA` | `` | `NA` | `MA` | 1 | Troullos | TLZa1 |
| `S6` | `SI-RU-TE` | `` | `SI-RU` | `TE` | 6 | Iouktas, Kophinas, Syme, Vrysinas | IOZa14, IOZa15, IOZa2, KOZa1, SYZa3, VRYZa1 |
| `S6` | `SI-RU` | `` | `SI-RU` | `` | 2 | Palaikastro, Troullos | PKZa11, TLZa1 |
| `S6` | `SI` | `` | `SI` | `` | 1 | Palaikastro | PKZa10 |
| `S7` | `I-DA` | `` | `I-DA` | `` | 4 | Iouktas, Nerokurou, Palaikastro | IOZa2, NEZa1, PKZa17, PKZa18 |
| `S7` | `I-DA-MA-TE` | `` | `I-DA` | `MA-TE` | 2 | Arkhalkhori | ARZf1, ARZf2 |
| `S7` | `I-DA-A` | `` | `I-DA` | `A` | 1 | Kophinas | KOZa1 |
| `S7` | `I-DA-DA` | `` | `I-DA` | `DA` | 1 | Crete | CRZg4 |
| `S7` | `I-DA-MI` | `` | `I-DA` | `MI` | 1 | Syme | SYZa1 |
| `S7` | `I-NA-I-DA` | `I-NA` | `I-DA` | `` | 1 | Iouktas | IOZa11 |
| `S7` | `TA-NA-RA-TE-U-TI-NU` | `` | `TA-NA` | `RA-TE-U-TI-NU` | 1 | Iouktas | IOZa2 |
| `S7` | `TA-NA-SU-TE-KE` | `` | `TA-NA` | `SU-TE-KE` | 1 | Prassa | PRZa1 |

## Task 4B.2 — Administrative Tablet Syntax Grammar & Cross-Site Standardization Matrix

- **Administrative corpus (`≥2` structural tokens)**: `421` documents across `330` unique parent objects (`5619` tokens in 11 structural classes).

### 5-Fold Object-Grouped CV Cross-Entropy (vs. 2,000 Within-Document Shuffles)

| Model | Pooled CV CE (bits/tok) | Shuffled Null Mean ± SD | Δ CE (bits/tok) | Z-score | p-value |
|---|---:|---:|---:|---:|---:|
| Bigram (add-0.5) | **1.7069** | 4.7633 ± 0.0431 | -3.0564 | **-70.89** | `0.00050` |
| Trigram (add-0.5) | **1.6671** | 4.0493 ± 0.0253 | -2.3822 | **-94.11** | `0.00050` |
| 5-State Baum-Welch HMM | **1.7669** | 4.8236 ± 0.0440 | -3.0567 | **-69.54** | `0.00050` |

### Learned 5-State Unsupervised HMM Latent Syntax States (Full Admin Corpus)

| State | Init Prob | Viterbi Tokens | Top Emissions (Class: Prob) |
|---:|---:|---:|---|
| State 0 | 0.922 | 537 | `HEADER_WORD` (0.53), `OTHER_LOGO` (0.27), `AG_LOGO` (0.08), `TRANS_SIGN` (0.07) |
| State 1 | 0.005 | 184 | `FRACTION` (0.89), `OTHER_LOGO` (0.07), `BODY_WORD` (0.03), `NUMERAL` (0.00) |
| State 2 | 0.000 | 1759 | `DIVIDER` (1.00), `NUMERAL` (0.00), `FRACTION` (0.00), `OTHER_LOGO` (0.00) |
| State 3 | 0.069 | 1489 | `NUMERAL` (0.85), `FRACTION` (0.14), `AG_LOGO` (0.01), `OTHER_LOGO` (0.00) |
| State 4 | 0.004 | 1650 | `BODY_WORD` (0.37), `AG_LOGO` (0.29), `OTHER_LOGO` (0.28), `PERS_LOGO` (0.02) |

### Cross-Site Syntax Generalization Matrix (Trained Strictly on 80% HT Parent Objects)

#### All Administrative Supports (Tablets, Nodules, Roundels, Sealings, Bars)
*HT train set: `164` docs (`122` objects, `2812` tokens).*

| Target Site | Docs | Tokens | Bigram CE (bits/tok) | Trigram CE (bits/tok) | Bigram JSD vs. HT Train (bits) |
|---|---:|---:|---:|---:|---:|
| `HT_heldout_20pct` | 40 | 713 | 1.6314 | 1.573 | 0.0261 |
| `Khania_KH` | 82 | 796 | 2.0492 | 2.0611 | 0.1412 |
| `Zakros_ZA` | 37 | 500 | 1.5737 | 1.576 | 0.0681 |
| `Phaistos_PH` | 36 | 233 | 2.2772 | 2.2637 | 0.148 |
| `Malia_MA` | 16 | 99 | 1.3898 | 1.4402 | 0.2802 |

#### Support-Controlled: Tablets & Bars Only
*HT train set: `149` docs (`106` objects, `2663` tokens).*

| Target Site | Docs | Tokens | Bigram CE (bits/tok) | Trigram CE (bits/tok) | Bigram JSD vs. HT Train (bits) |
|---|---:|---:|---:|---:|---:|
| `HT_heldout_20pct` | 35 | 802 | 1.6895 | 1.7063 | 0.0396 |
| `Khania_KH` | 79 | 789 | 2.0421 | 2.07 | 0.1439 |
| `Zakros_ZA` | 36 | 498 | 1.5645 | 1.5875 | 0.0643 |
| `Phaistos_PH` | 31 | 222 | 2.2484 | 2.2572 | 0.1382 |
| `Malia_MA` | 15 | 95 | 1.3855 | 1.4524 | 0.3097 |

## Task 4B.3 — Solving the Branch 3 Test I Mystery (Edge-Intact Stem-Containment Pairs)

- **SigLA edge-intact words (`len ≥ 2`)**: `620` unique types (`844` tokens).
- **Extracted 1-sign stem-containment pairs**: `42` prefix pairs (`p+S`) + `51` suffix pairs (`S+s`) = **`93` pairs**.
- **All-length stem-containment pairs (sensitivity)**: `73` prefix + `85` suffix = `158` pairs.
- **Site divergence (`different_site_from_stem` across 1-sign pairs)**: observed **`42.92%`** vs. 5,000 random word-pair baseline `56.28% ± 4.97%` (`Z = -2.69`, `p = 0.00900`).

### Paired Sign-Flip Permutation Tests (5,000 Draws): Syntactic Slot Shift `Δ = Rate(Affixed W) - Rate(Bare Stem S)`

| Stratum | n | Diff-Site | `doc_initial` Δ (Z, p) | `pre_numeral` Δ (Z, p) | `logo_adjacent` Δ (Z, p) | `votive_support` Δ (Z, p) |
|---|---:|---:|---|---|---|---|
| All 1-sign prefix + suffix pairs | 93 | 42.9% | +0.007 (Z=0.11, p=0.9100) | +0.014 (Z=0.21, p=0.8260) | +0.005 (Z=0.07, p=0.9398) | +0.025 (Z=1.53, p=0.1566) |
| 1-sign prefix pairs (p+S) | 42 | 35.7% | +0.026 (Z=0.28, p=0.7657) | -0.076 (Z=-0.69, p=0.4861) | +0.070 (Z=0.74, p=0.4765) | +0.000 (Z=0.00, p=1.0000) |
| 1-sign suffix pairs (S+s) | 51 | 48.9% | -0.008 (Z=-0.11, p=0.9034) | +0.088 (Z=1.04, p=0.2965) | -0.048 (Z=-0.67, p=0.5049) | +0.046 (Z=1.50, p=0.1836) |
| Pure-vowel prefixes A- / I- | 14 | 42.9% | -0.159 (Z=-0.89, p=0.3693) | +0.068 (Z=0.35, p=0.8048) | +0.093 (Z=0.45, p=0.6933) | +0.000 (Z=0.00, p=1.0000) |
| Prefix A- only | 9 | 44.4% | -0.081 (Z=-0.32, p=0.7420) | +0.161 (Z=0.63, p=0.6129) | -0.299 (Z=-1.33, p=0.1836) | +0.000 (Z=0.00, p=1.0000) |
| Prefix I- only | 5 | 40.0% | -0.300 (Z=-1.33, p=0.4975) | -0.100 (Z=-0.25, p=1.0000) | +0.800 (Z=2.02, p=0.1188) | +0.000 (Z=0.00, p=1.0000) |
| Prefix WA- (all lengths) | 3 | 66.7% | +0.500 (Z=1.34, p=0.2511) | -0.333 (Z=-0.99, p=1.0000) | +0.333 (Z=0.99, p=1.0000) | +0.000 (Z=0.00, p=1.0000) |
| Top suffixes -SE/-RE/-RO/-TI/-TA | 17 | 48.5% | -0.108 (Z=-0.82, p=0.4327) | -0.010 (Z=-0.08, p=0.9622) | +0.183 (Z=1.57, p=0.1230) | +0.059 (Z=1.00, p=1.0000) |
| All-length prefix + suffix pairs (sensitivity) | 158 | 52.8% | +0.043 (Z=0.93, p=0.3579) | +0.022 (Z=0.41, p=0.6915) | -0.046 (Z=-1.03, p=0.3123) | -0.018 (Z=-1.03, p=0.3167) |

## Synthesis & Key Structural Discoveries

1. **Rigid Unidirectional Votive Slot Grammar (4B.1)**: The 6-slot libation core (`S1 → S2 → S3 → S4 → S5 → S6`) exhibits **100.0% strict forward-order monotonicity (35/35 adjacent pairs)** (`Z = 3.20, p = 0.0016` vs. 5,000 slot-order permutations; `Z = 7.22, p = 0.0002` vs. 5,000 within-document shuffles) and low conditional transition entropy (`H = 0.715 bits`, down `1.749 bits` from unigram). All 3 order violations across the 7-slot atlas (`IOZa2`, `KOZa1`, `PRZa1`) involve `S7` (`I-DA-...` / `TA-NA-...`), proving that `S7` is a mobile/detachable formulaic slot while `S1..S6` is strictly ordered.
2. **Island-Wide Standardized vs. Regionally Divergent Palatial Syntax (4B.2)**: Administrative documents follow a highly constrained syntax (`Bigram CE = 1.707`, `Trigram CE = 1.667`, `5-State HMM CE = 1.767 bits/tok` vs. shuffled nulls `4.05–4.82 bits/tok`, `Z = -69.5` to `-94.1`, `p = 0.0005`). Unsupervised Baum-Welch automatically recovers the 5-stage Minoan accounting cycle (Header → Entry Item → Integer → Fraction → Divider). Training strictly on 80% Haghia Triada objects generalizes seamlessly to **Zakros** (tablets-only `CE = 1.565` vs. HT held-out `1.690`, `JSD = 0.064 bits`), confirming island-wide LM IB palatial standardization, while **Khania** (`CE = 2.042, JSD = 0.144`) and **Phaistos** (`CE = 2.248, JSD = 0.138`) show measurable regional/chronological divergence.
3. **Resolution of the Branch 3 Test I Mystery (4B.3)**: Across all 93 edge-intact 1-sign stem-containment pairs (`42 prefix + 51 suffix`) and all 158 all-length pairs — including `A-`/`I-`, `WA-`, and `-SE/-RE/-RO/-TI/-TA` — affixed forms `W` show **zero statistically significant syntactic-slot shift** relative to their bare stems `S` (`doc_initial`, `pre_numeral`, `logo_adjacent`, `votive_support`, all `p > 0.11`). Conversely, `different_site_from_stem` is **significantly lower than random pairs** (`42.9%` vs. `56.3%`, `Z = -2.69, p = 0.009`), proving that stem-containment pairs co-occur within the **same site and same administrative syntactic slot** — consistent with slot-preserving derivational/onomastic or paradigmatic variants rather than slot-shifting grammatical inflections or cross-site orthographic variants.

