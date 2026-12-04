# Branch 5 — The Minoan Administrative Network

**Pure Python 3.13 stdlib** | **Deterministic `SEED = 20261203`** | **`5,000`-draw stratified permutations** | **Zero semantic leakage** (strictly `kaphtor_corpus.json`, `navarre_corpus.json`, `navarre_physical_objects.json`, `kaphtor_sigla_db.json`).

## Executive Summary

- **Task 5.1 (Scribe ↔ CMS Seal ↔ Incised Sign):** Across **146** sealed documents with attributed scribes (out of **305** sealed documents in `kaphtor_sigla_db.json`), scribe identity and CMS seal identity are strongly coupled (`NMI = 0.7714`, `(site, support)`-stratified `Z = +14.85`, `p = 0.000200`). Within-scribe same-CMS match rate is **71.2%** vs. **19.4%** between different scribes in the same `(site, support)` stratum (**3.68×** lift, `Z = +14.88`, `p = 0.000200`). However, the network is **not** strictly 1-to-1: **14/38** multi-doc scribes (36.84%) stamp with ≥2 distinct seals, and **14/24** multi-doc CMS seals (58.33%) are countermarked by ≥2 scribes (multi-scribe bureaus, led by `CMS II,6 no. 11` with **14** scribes across **34** scribe-attributed docs / **44** total docs). When predicting the primary incised Linear A sign/word (`N = 145`), **Scribe** achieves `H(Token | Scribe) = 0.3503` bits (`NMI = 0.8142`, `Z = +20.13`, `p = 0.000200`) vs. **CMS seal** `H(Token | CMS) = 1.5990` bits (`NMI = 0.6605`, `Z = +10.83`, `p = 0.000200`); conditional on Scribe, CMS adds only `I(Token; CMS | Scribe) = 0.0303` bits (`p = 1.000000`), whereas conditional on CMS, Scribe adds `I(Token; Scribe | CMS) = 1.2790` bits (`p = 0.000200`) — noting the paleographic caveat that single-sign nodule scribe attributions are partly defined by sign ductus.
- **Task 5.2 (Haghia Triada Room Specialization & Multi-Room Scribe Experiment):** Across **141** physical HT tablets in the 4 major archive rooms, omnibus room-level commodity/header segregation is **non-significant** (`NMI(room; primary_commodity) = 0.0877`, `Z = +0.17`, `p = 0.397720`; pooled commodity `χ² = 18.15`, `p = 0.226955`; pooled header `χ² = 11.58`, `p = 0.617477`), because all 4 rooms archive mixed agricultural commodities; only **1** specific room–feature pair survives Benjamini-Hochberg `q < 0.05` (`Casa Room 7` enrichment in `A-DU`: `6/29 = 20.7%` vs. `1/112 = 0.9%`, `OR = 28.96`, `q = 0.0162`). In the **Multi-Room Scribe Natural Experiment** (**12** multi-room scribes across **79** scribe+room physical tablets), **individual scribe portfolio outperforms room findspot** for commodity profiles: `Same-Scribe/Diff-Room` Jaccard (**0.2764**) exceeds `Diff-Scribe/Same-Room` (**0.1796**) by `+0.0968` (`p = 0.0134`; Cosine `0.3603` vs. `0.2635`, `p = 0.0650`), while word inventories cluster specifically at the `Same-Scribe/Same-Room` transaction-batch level (`Cosine = 0.0967` vs. `0.0272–0.0380` in all other strata).
- **Task 5.3 (Physical Ergonomics & Diachronic Evolution):** `dimensions_cm` parses for **634/802** `sigla_db` documents (**79.05%** overall; **100.0%** of non-null records), yielding **349** unique physical tablets. Multi-face tablets (`median 31.45 cm²`) are significantly larger than single-face tablets (`14.85 cm²`, `p = 0.000200`), `VIR` rosters (`39.96 cm²`) exceed commodity-only tablets (`21.14 cm²`, `p = 0.002799`), and `KU-RO` totaling tablets (`41.87 cm²`, taller portrait aspect `1.361`) are largest of all (`p = 0.000200`). Diachronically (Protopalatial `N = 91`, `LM IA` `N = 31`, `LM IB` `N = 1383`), fraction token rate is **stable** (`8.23%` → `7.36%`, `p = 0.6141`), while **ligature token rate drops** (`15.64%` → `8.93%`, `p = 0.001310`), **tablet-only `KU-RO` totaling emerges in `LM IB`** (`0/61 = 0.00%` → `33/370 = 8.92%`, `p = 0.008181`), and N-matched sign-inventory Jaccard follows a clean chronological gradient (`LM IA vs LM IB = 0.4176` > `Proto vs LM IA = 0.3815` > `Proto vs LM IB = 0.2843`).

## 1. Task 5.1 — Scribe ↔ CMS Seal ↔ Incised Sign Coupling

- **Dataset:** `305` sealed documents in `kaphtor_sigla_db.json` (100% matched to `kaphtor_corpus.json`), of which **`146`** carry an attributed scribe (`57` distinct scribes, `29` distinct CMS seals) and **`145`** have both an attributed scribe and a readable primary incised token.

### 1.1 Scribe ↔ CMS Seal Coupling (`(site, support)`-Stratified Permutation Test)

| Metric | Observed | Null Mean ± SD | Z-score | Perm p (5,000 draws) |
|---|---:|---:|---:|---:|
| `NMI(Scribe; CMS)` | 0.7714 | 0.6284 ± 0.0096 | +14.85 | 0.000200 |
| Within-Scribe Same-CMS Rate (`205` pairs) | 71.22% | 29.02% ± 2.84% | +14.88 | 0.000200 |
| Between-Scribe Same-`(site, support)` Same-CMS Rate (`3908` pairs) | 19.37% | — | — | Lift = **3.68×** |

### 1.2 Sphragistic Cardinality & Multi-Scribe Bureaus

| Dimension | Total | 1-to-1 (Single) | Many-to-1 / Poly (≥2) | Poly % |
|---|---:|---:|---:|---:|
| All Scribes on Sealed Docs | 57 | 43 (1 seal) | 14 (≥2 seals) | 24.56% |
| Multi-Doc Scribes (≥2 sealed docs) | 38 | 24 (1 seal) | 14 (≥2 seals) | 36.84% |
| All CMS Seals with Scribe | 29 | 15 (1 scribe) | 14 (≥2 scribes) | 48.28% |
| Multi-Doc CMS Seals (≥2 scribe docs) | 24 | 10 (1 scribe) | 14 (≥2 scribes) | 58.33% |

**Spotlight — `CMS II,6 no. 11`:** `44` total sealed documents (`34` with attributed scribe), countermarked by **`14` distinct scribes** (`{'HT Wa Scribe 84': 6, 'HT Wa Scribe 50': 4, 'HT Wa Scribe 68': 4, 'HT Wa Scribe 52': 3, 'HT Wa Scribe 53': 3, 'HT Wa Scribe 54': 3, 'HT Wa Scribe 98': 3, 'HT Wa Scribe 51': 2, 'HT Wa Scribe 63': 1, 'HT Wa Scribe 71': 1, 'HT Wa Scribe 80': 1, 'HT Wa Scribe 81': 1, 'HT Wa Scribe 85': 1, 'HT Wa Scribe 105': 1}`), motif: *man in kilt and man in robe walking left*, incised tokens: `{'KU': 8, 'I-RA2': 7, 'DA-KA': 5, 'SI-KA': 5, 'SI': 4, '*301': 4, 'ZE': 3, 'KA': 2, 'A520': 1, 'DA': 1, 'I': 1, 'TA': 1, 'KA-KU-PA': 1, 'A303': 1}`.

**Top CMS Multi-Scribe Bureaus:**

| CMS Seal | Total Docs | Scribe Docs | Distinct Scribes | Top Incised Tokens |
|---|---:|---:|---:|---|
| `CMS II,6 no. 11` | 44 | 34 | 14 | `KU` (8), `I-RA2` (7), `DA-KA` (5), `SI-KA` (5) |
| `CMS II,6 no. 110` | 22 | 13 | 7 | `*301` (14), `ZE` (5), `A704` (1), `A707` (1) |
| `CMS II,6 no. 117` | 9 | 8 | 6 | `KU` (9) |
| `CMS II,6 no. 142` | 20 | 17 | 5 | `PA-SE-JA` (2), `SE` (2), `WA-DI-NI` (2), `AB79-DI-RA` (2) |
| `CMS II,6 no. 101` | 7 | 4 | 4 | `KU` (6), `*301` (1) |
| `CMS V Supp. 1A no. 169` | 16 | 12 | 3 | `ZE` (6), `AB164D` (4), `*301` (2), `A606` (1) |
| `CMS II,6 no. 28` | 10 | 4 | 3 | `KU` (3), `SI` (2), `KA` (1), `I` (1) |
| `CMS II,6 no. 87` | 4 | 4 | 3 | `O` (3), `TA` (1) |

**Top Poly-Seal Scribes:**

| Scribe | Sealed Docs | Distinct CMS Seals | Top Incised Tokens |
|---|---:|---:|---|
| `HT Wa Scribe 84` | 8 | 3 | `KU` (8) |
| `KH Wc Scribe 59` | 3 | 3 | `O` (3) |
| `KH Wc Scribe 54` | 9 | 2 | `A411B` (8), `A411` (1) |
| `KH Wa Scribe 52` | 6 | 2 | `AB86` (3), `RO` (3) |
| `HT Wa Scribe 100` | 5 | 2 | `*301` (5) |
| `HT Wa Scribe 53` | 4 | 2 | `I-RA2` (4) |
| `HT Wc Scribe 111` | 4 | 2 | `KA-KU-PA` (1), `A629 + A624` (1), `AB188-DU` (1), `A630` (1) |
| `KH Wc Scribe 60` | 4 | 2 | `O` (4) |

### 1.3 Scribe vs. CMS Seal as Predictors of Primary Incised Token

Evaluated on `N = 145` sealed documents with both attributed scribe and readable primary incised token (`38` distinct tokens, `H(Token) = 4.3841` bits):

| Predictor / Metric | Value | Null Mean ± SD | Z-score | Perm p |
|---|---:|---:|---:|---:|
| `H(Token | CMS)` | 1.5990 bits | — | — | `I = 2.7851` bits |
| `H(Token | Scribe)` | 0.3503 bits | — | — | `I = 4.0338` bits |
| `H(Token | CMS, Scribe)` | 0.3200 bits | — | — | — |
| `NMI(Token; CMS)` | 0.6605 | 0.5282 ± 0.0122 | +10.83 | 0.000200 |
| `NMI(Token; Scribe)` | 0.8142 | 0.6219 ± 0.0095 | +20.13 | 0.000200 |
| Conditional `I(Token; CMS | Scribe)` | 0.0303 bits | 0.0412 ± 0.0111 | -0.99 | 1.000000 |
| Conditional `I(Token; Scribe | CMS)` | 1.2790 bits | 0.8169 ± 0.0332 | +13.90 | 0.000200 |
| Within-CMS Same-Token Rate (`948` pairs) | 21.41% | — | — | vs. Within-Scribe **75.00%** (`204` pairs) |

## 2. Task 5.2 — Haghia Triada Room-Level Specialization & Multi-Room Scribe Experiment

- **Physical Tablet Inventory:** `205` HT tablet faces consolidate into **`152`** unique physical tablets (`parent_object`), of which **`141`** lie in the 4 major archives and **`5`** tablets (+ **`857`** nodules) lie in `Portico 11 and Room 13`.

### 2.1 Commodity & Header Distribution Across HT Rooms (Physical Tablets)

| Room | Phys. Tablets | GRA | OLE | OLIV | VIN | FIC/NI | CYP | VIR | *304 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Villa Magazine | 71 | 16 | 17 | 5 | 12 | 10 | 5 | 12 | 9 |
| Casa Room 7 | 29 | 12 | 5 | 2 | 5 | 11 | 7 | 10 | 5 |
| Casa del Lebete | 30 | 7 | 4 | 2 | 0 | 3 | 0 | 3 | 2 |
| Casa Room 9 | 11 | 7 | 5 | 2 | 4 | 5 | 1 | 1 | 3 |
| Portico 11 and Room 13 | 5 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

| Room | Phys. Tablets | KU-RO | KI-RO | SA-RA2 | A-DU | KA-PA | KI-RE-TA-NA |
|---|---:|---:|---:|---:|---:|---:|---:|
| Villa Magazine | 71 | 10 | 4 | 6 | 0 | 2 | 1 |
| Casa Room 7 | 29 | 8 | 3 | 9 | 6 | 3 | 1 |
| Casa del Lebete | 30 | 3 | 1 | 1 | 1 | 1 | 0 |
| Casa Room 9 | 11 | 5 | 1 | 3 | 0 | 0 | 1 |
| Portico 11 and Room 13 | 5 | 0 | 1 | 0 | 0 | 0 | 1 |

### 2.2 Global Room-Specialization Permutation Tests & Pairwise JSD (4 Major Rooms)

| Global Test (5,000 `parent_object` room-label permutations) | Observed | Null Mean ± SD | Z-score | Perm p |
|---|---:|---:|---:|---:|
| `NMI(Room; Primary Commodity)` (`N = 91` tablets) | 0.0877 | 0.0840 ± 0.0220 | +0.17 | 0.397720 |
| Pooled Commodity Presence `χ²` (4 rooms × 8 commodities) | 18.15 | 14.95 ± 4.84 | +0.66 | 0.226955 |
| Pooled Header Presence `χ²` (4 rooms × 6 headers) | 11.58 | 13.45 ± 4.78 | -0.39 | 0.617477 |

| Room Pair | JSD (Commodities) | JSD (Headers) | JSD (Clean Words) |
|---|---:|---:|---:|
| Villa Magazine vs. Casa Room 7 | 0.0650 | 0.1198 | 0.7393 |
| Villa Magazine vs. Casa del Lebete | 0.1618 | 0.1342 | 0.7207 |
| Villa Magazine vs. Casa Room 9 | 0.0706 | 0.0525 | 0.7973 |
| Casa Room 7 vs. Casa del Lebete | 0.1651 | 0.1757 | 0.7206 |
| Casa Room 7 vs. Casa Room 9 | 0.0928 | 0.1787 | 0.7752 |
| Casa del Lebete vs. Casa Room 9 | 0.0941 | 0.2362 | 0.8080 |

**Top Fisher Exact Room Enrichments / Depletions (BH-FDR across all 56 room×feature tests):**

| Room | Feature | In-Room | Other 3 Rooms | Odds Ratio | Fisher p | BH-FDR q |
|---|---|---:|---:|---:|---:|---:|
| Casa Room 7 | `A-DU` (header) | 6/29 (20.7%) | 1/112 (0.9%) | 28.96 | 0.000290 | 0.016240 |
| Casa Room 7 | `SA-RA2` (header) | 9/29 (31.0%) | 10/112 (8.9%) | 4.59 | 0.004401 | 0.082186 |
| Casa Room 7 | `CYP` (commodity) | 7/29 (24.1%) | 6/112 (5.4%) | 5.62 | 0.005537 | 0.082186 |
| Villa Magazine | `A-DU` (header) | 0/71 (0.0%) | 7/70 (10.0%) | 0.0 | 0.006344 | 0.082186 |
| Casa del Lebete | `VIN` (commodity) | 0/30 (0.0%) | 21/111 (18.9%) | 0.0 | 0.007338 | 0.082186 |
| Casa Room 9 | `GRA` (commodity) | 7/11 (63.6%) | 35/130 (26.9%) | 4.75 | 0.016643 | 0.144384 |
| Casa Room 7 | `FIC/NI` (commodity) | 11/29 (37.9%) | 18/112 (16.1%) | 3.19 | 0.018048 | 0.144384 |
| Casa Room 7 | `VIR` (commodity) | 10/29 (34.5%) | 16/112 (14.3%) | 3.16 | 0.028304 | 0.190711 |
| Casa Room 9 | `KU-RO` (header) | 5/11 (45.5%) | 21/130 (16.2%) | 4.33 | 0.030650 | 0.190711 |
| Casa Room 9 | `FIC/NI` (commodity) | 5/11 (45.5%) | 24/130 (18.5%) | 3.68 | 0.048764 | 0.262838 |
| Casa Room 9 | `VIN` (commodity) | 4/11 (36.4%) | 17/130 (13.1%) | 3.8 | 0.060071 | 0.262838 |
| Villa Magazine | `FIC/NI` (commodity) | 10/71 (14.1%) | 19/70 (27.1%) | 0.44 | 0.063147 | 0.262838 |

### 2.3 Causal-Style Multi-Room Scribe Natural Experiment

Across **`79`** physical HT tablets with both attributed scribe and archive findspot (`23` scribes, including **`12` multi-room scribes**):

| Pair Stratum (Distinct Physical Tablets) | Comm. Pairs | Comm. Cosine | Comm. Jaccard | Word Pairs | Word Cosine | Word Jaccard |
|---|---:|---:|---:|---:|---:|---:|
| Same-Scribe, Same-Room | 36 | 0.3378 | 0.2816 | 60 | 0.0967 | 0.0569 |
| Same-Scribe, Different-Room | 43 | 0.3603 | 0.2764 | 65 | 0.0322 | 0.0144 |
| Different-Scribe, Same-Room | 460 | 0.2635 | 0.1796 | 811 | 0.0272 | 0.0132 |
| Different-Scribe, Different-Room (Baseline) | 1057 | 0.2750 | 0.1978 | 1765 | 0.0380 | 0.0177 |

| Contrast (5,000-draw two-sided permutation) | Commodity Cosine Δ (p) | Commodity Jaccard Δ (p) | Word Cosine Δ (p) | Word Jaccard Δ (p) |
|---|---:|---:|---:|---:|
| Same-Scribe/Diff-Room − Diff-Scribe/Same-Room | +0.0968 (`p=0.0650`) | +0.0968 (`p=0.0134`) | +0.0050 (`p=0.6717`) | +0.0012 (`p=0.8600`) |
| Same-Scribe/Diff-Room − Baseline | +0.0853 (`p=0.1004`) | +0.0786 (`p=0.0516`) | -0.0058 (`p=0.6625`) | -0.0033 (`p=0.6399`) |
| Diff-Scribe/Same-Room − Baseline | -0.0115 (`p=0.5335`) | -0.0182 (`p=0.1968`) | -0.0108 (`p=0.0144`) | -0.0045 (`p=0.0664`) |

### 2.4 Cross-Support Bridge (`Portico 11` Nodules ↔ HT Tablet Rooms)

| Single-Sign Countermark | Portico 11 Nodules | Villa Mag. | Casa Rm 7 | Casa Lebete | Casa Rm 9 | Portico 11 Tabs | Total HT Tabs |
|---|---:|---:|---:|---:|---:|---:|---:|
| `*301` | 224 | 1 | 1 | 1 | 0 | 0 | 3 |
| `KU` | 151 | 6 | 0 | 2 | 1 | 0 | 9 |
| `KA` | 149 | 6 | 1 | 1 | 0 | 0 | 8 |
| `SI` | 92 | 3 | 2 | 2 | 1 | 0 | 8 |
| `RO` | 88 | 0 | 1 | 0 | 0 | 0 | 1 |
| `ZE` | 40 | 1 | 0 | 0 | 0 | 0 | 1 |
| `O` | 3 | 0 | 1 | 1 | 0 | 0 | 2 |
| `TE` | 25 | 15 | 3 | 1 | 1 | 0 | 20 |
| `I` | 25 | 1 | 2 | 0 | 3 | 0 | 6 |
| `TA` | 12 | 0 | 2 | 1 | 0 | 0 | 3 |

| Multi-Sign Nodule Word | Portico 11 Nodules | Villa Mag. | Casa Rm 7 | Casa Lebete | Casa Rm 9 | Portico 11 Tabs | Total HT Tabs |
|---|---:|---:|---:|---:|---:|---:|---:|
| `I-RA2` | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| `SI-KA` | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| `DA-KA` | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| `*301-*301` | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| `*188-DU` | 1 | 0 | 0 | 1 | 0 | 0 | 1 |
| `E-*301` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `J-*301` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `JE-TA-NA` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `KA-SI` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `KU-PA` | 1 | 0 | 1 | 0 | 0 | 0 | 1 |
| `PA-TA-NE` | 1 | 0 | 1 | 1 | 0 | 0 | 2 |
| `SI+SE-RA+KA` | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. Task 5.3 — Physical Ergonomics & Diachronic Evolution

### 3.1 Physical Ergonomics (`dimensions_cm` from `kaphtor_sigla_db.json`)

- **Parse Rate:** `634/802` (`79.05%` overall; `100.0%` of non-null `dimensions_cm` entries). Deduplicating `452` tablet faces yields **`349` unique physical tablets**. dimensions_cm is stored as [width_cm, height_cm, thickness_cm] (portrait H > W on 192/349 unique tablets, e.g. HT 13 = 6.1 x 10.5 x 0.8 cm).

| Tablet Category | Physical Tablets | Median Area (cm²) | Mean Area (cm²) | Median Aspect (H/W) | Mean Aspect (H/W) |
|---|---:|---:|---:|---:|---:|
| `KU-RO` Totaling | 28 | 41.87 | 42.85 | 1.361 | 1.349 |
| Non-`KU-RO` | 321 | 17.0 | 24.39 | 1.041 | 1.109 |
| `VIR` Personnel Roster | 35 | 39.96 | 38.89 | 1.207 | 1.184 |
| Non-`VIR` | 314 | 17.55 | 24.42 | 1.044 | 1.122 |
| Commodity-Only (no `VIR`/`KU-RO`) | 120 | 21.14 | 28.77 | 1.26 | 1.199 |
| Multi-Face (`a+b`) | 102 | 31.45 | 34.48 | 1.262 | 1.187 |
| Single-Face | 247 | 14.85 | 22.32 | 1.027 | 1.104 |

| Comparison (Mann-Whitney U, 5,000 permutations) | Area `U` | Area `r` | Area `p` | Aspect `U` | Aspect `r` | Aspect `p` |
|---|---:|---:|---:|---:|---:|---:|
| `KU-RO` vs. Non-`KU-RO` | 7083.0 | +0.576 | 0.000200 | 6160.0 | +0.371 | 0.002000 |
| `VIR` vs. Non-`VIR` | 7838.0 | +0.426 | 0.000200 | 6170.5 | +0.123 | 0.231354 |
| `KU-RO` vs. Commodity-Only | 2525.0 | +0.503 | 0.000200 | 2090.5 | +0.244 | 0.046591 |
| `VIR` vs. Commodity-Only | 2788.0 | +0.328 | 0.002799 | 2088.0 | -0.006 | 0.959008 |
| Multi-Face vs. Single-Face | 16744.0 | +0.329 | 0.000200 | 14362.0 | +0.140 | 0.047391 |

### 3.2 Diachronic Evolution (`Protopalatial` vs. `LM IA` vs. `LM IB`)

Primary dataset combines `navarre_corpus.json` period labels with `kaphtor_sigla_db.json` fallback where `navarre_corpus.json` is blank/unknown (capturing Protopalatial `MM IIB`/`MM IIIB` Phaistos & Knossos archives). Size-controlled subsampling draws `20` matched samples of `N = 31` documents per era.

| Era | Docs | Mean Word Len (Full / N-Matched) | Frac Tok Rate (Full / N-Matched) | Lig Tok Rate (Full / N-Matched) | `KU-RO` Doc % (Tab %) | `KI-RO` Doc % | Sign Inv. (Full / N-Matched) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Protopalatial (`MM II–III`) | 91 | 3.02 / 2.99 | 8.23% / 7.62% | 15.64% / 15.54% | 0.00% (0.0%) | 0.00% | 86 / 48.5 |
| Neopalatial Early (`LM IA`) | 31 | 4.09 / 4.09 | 0.00% / 0.00% | 8.96% / 8.96% | 0.00% (0.0%) | 0.00% | 50 / 50.0 |
| Neopalatial Peak (`LM IB`) | 1383 | 2.76 / 2.72 | 7.47% / 7.67% | 8.93% / 7.57% | 2.39% (9.3%) | 0.80% | 197 / 48.0 |

**Support-Type Mix by Era:**

| Era | Tablet | Nodule | Roundel | Stone Vessel | Clay Vessel | Metal | Other |
|---|---:|---:|---:|---:|---:|---:|---:|
| Protopalatial (`MM II–III`) | 61 (67.0%) | 9 (9.9%) | 13 (14.3%) | 3 (3.3%) | 5 (5.5%) | 0 (0.0%) | 0 (0.0%) |
| Neopalatial Early (`LM IA`) | 14 (45.2%) | 0 (0.0%) | 0 (0.0%) | 10 (32.3%) | 7 (22.6%) | 0 (0.0%) | 0 (0.0%) |
| Neopalatial Peak (`LM IB`) | 356 (25.7%) | 880 (63.6%) | 119 (8.6%) | 5 (0.4%) | 13 (0.9%) | 8 (0.6%) | 2 (0.1%) |

**Sign-Inventory Jaccard Overlap:**

| Era Pair | Full-Stratum Jaccard | N-Matched Jaccard (Mean ± SD, 20 draws) |
|---|---:|---:|
| `Protopalatial vs. Neopalatial_Early_LMIA` | 0.3737 | 0.3815 ± 0.0523 |
| `Protopalatial vs. Neopalatial_Peak_LMIB` | 0.2805 | 0.2843 ± 0.0748 |
| `Neopalatial_Early_LMIA vs. Neopalatial_Peak_LMIB` | 0.2350 | 0.4176 ± 0.0845 |

**Protopalatial vs. Neopalatial (`LM IA + LM IB`) Shift Tests:**

| Metric | Protopalatial | Neopalatial | Effect / OR | p-value |
|---|---:|---:|---:|---:|
| Mean Word Length (signs, perm) | 3.023 | 2.797 | Δ = +0.226 (Z=+1.56) | 0.128574 |
| Fraction Token Rate (Fisher) | 20/243 (8.23%) | 333/4526 (7.36%) | OR = 1.129 | 0.614124 |
| Ligature Token Rate (Fisher) | 38/243 (15.64%) | 404/4526 (8.93%) | OR = 1.891 | 0.001310 |
| `KU-RO` Doc Prevalence (Fisher) | 0/91 (0.00%) | 33/1414 (2.33%) | OR = 0.0 | 0.258903 |
| `KU-RO` Tablet-Only Prevalence (Fisher) | 0/61 (0.00%) | 33/370 (8.92%) | OR = 0.0 | 0.008181 |
| `KI-RO` Doc Prevalence (Fisher) | 0/91 (0.00%) | 11/1414 (0.78%) | OR = 0.0 | 1.000000 |
| Tablet Support Share (Fisher) | 61/91 (67.03%) | 370/1414 (26.17%) | OR = 5.737 | 0.000000 |

**Sensitivity Check (`navarre_corpus.json` periods only):** Protopalatial `N = 28`, `LM IA` `N = 24`, `LM IB` `N = 1375`; fraction token rate `9.52%` → `7.23%` (`p = 0.543295`), ligature token rate `2.38%` → `8.86%` (`p = 0.175566`), `KU-RO` doc rate `0.00%` → `2.36%` (`p = 1.000000`).
