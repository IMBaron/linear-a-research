# Branch 12 — Roundel Receipt Law & Non-`KU-RO` Accounting Ratios

**Seed:** `20261203` | **Permutations:** `5,000` | **Pure Python 3.13 stdlib** | **Zero semantic leakage**

---

## Executive Summary

1. **Task 12.1 — Hallager's Minoan Roundel Receipt Law:** All `132` CMS-counted roundel records in `kaphtor_sigla_db.json` (representing **`115` unique physical roundels** after deduplicating `17` two-sided `a/b` roundels) join `100%` to `kaphtor_corpus.json` and carry `dimensions_cm`. Rim-impression ergonomics strongly support Hallager's receipt-scaling law: seal-impression count correlates positively and highly significantly with roundel circumference (`N = 132`: Spearman `rho = 0.6888`, `p = 0.0002`; deduplicated `N = 115`: `rho = 0.7295`, `p = 0.0002`), and holds **within Khania alone** (`N = 81`, `rho = 0.7848`, `p = 0.0002`). Median rim spacing on multi-impression roundels is `2.4303 cm/impression` (IQR `1.4726 cm`). Direct numeral verification on the 4 numeral-bearing roundels yields `1/3` exact 1:1 match among CMS-counted roundels (`GO Wc 1`: `5 = 5`), with `MA Wc <5>` damaged (`1` vs `4`), `PH Wc 41` fractional (`4` vs `1 1/2`), and `HT Wc 3024` absent from `sigla_db.json`.
2. **Task 12.2 — Quantitative Metrology & Ration Discovery:** Exact `fractions.Fraction` parsing (Corazza `H16/A24` baseline) achieves a **`99.57%` parse rate** (`1616/1623` quantity-like tokens) across `347` quantified tablet faces (`273` physical tablets: `243` non-`KU-RO`, `30` `KU-RO`). Integer quantities (`N = 1167`) strongly deviate from Benford's Law (`chi2 = 102.969`, `p_mc = 0.0002`) due to heavy `1`-unit dominance (`24.68%`), and remain non-Benford even for integers `>= 2` (`chi2 = 95.2457`, `p_mc = 0.0002`). Commodity lot sizes stratify sharply (Kruskal-Wallis `H = 114.3351`, `p = 0.0002`): medians `VIR` (14.5) > `GRA` (12.5) > `OLE` (3.0) > `OLIV` (3.0) > `VIN` (3.0) > `*304` (3.0) > `NI` (2.1875) > `CYP` (0.5), with `CYP` (`*303`) showing the highest fraction attachment (`72.0%`) and `VIR` the lowest (`5.26%`). Unlike Linear B's famous `1:1` `GRA:FIC` ration, Minoan Linear A `GRA:NI` (`N = 15` physical tablets) has a median ratio of **`1.9091:1`** (IQR `2.0304`, Spearman `rho = 0.8415`, `p = 0.0004`), falsifying a uniform `1:1` Mycenaean-style ration across Linear A.
3. **Task 12.3 — Complete `KI-RO` Deficit Audit:** Across `kaphtor_corpus.json` and `navarre_corpus.json`, there are **`12` standalone `KI-RO` tablet faces on `11` physical tablets** (all from Haghia Triada; plus `ARKH 4b` with prefixed `A-KI-RO 3`). Among the `5` strict integer `(Delivered/KU-RO, KI-RO)` pairs (`HT 15`, `HT 34`, `HT 88`, `HT 94`, `HT 123+124b`), **`4/5` (`80.0%`) sum to an exact multiple of `5`** vs `1.0` expected by chance (`p_perm = 0.0068`), and **`2/5` (`40.0%`) sum to an exact multiple of `10`** (`p_perm = 0.07778`), providing significant quantitative evidence that `KI-RO` represents an assessed deficit/shortfall against round decimal/quinary assessment targets.

---

## Task 12.1 — Quantitative Test of Hallager's Minoan Roundel Receipt Law

### 1. Direct Hallager Check on Numeral-Bearing Roundels

| Roundel | In `sigla_db` | CMS Seal | Motif | `seal_count` | Incised Numeral | Ratio (`seal/num`) | Status | Incised Text |
|---|---|---|---|---:|---:|---:|---|---|
| `GO Wc 1` | Yes | CMS II,6 no. 159 | bull | 5 | `5` | 1.0 | `EXACT_1_TO_1_MATCH` | `GOWc1a: A-SA-SU-MA-I-SE | GOWc1b: *23M 5` |
| `HT Wc 3024` | No | — | — | — | `6` | — | `NO_CMS_COUNT_IN_SIGLA_DB` | `HTWc3024: A-RA-TU-ME *22F 6` |
| `MA Wc <5>` | Yes | CMS II,6 | two birds | 1 | `4` | 0.25 | `MISMATCH` | `MAWc<5>: A-SA-DA-KA GRA+E 4` |
| `PH Wc 41` | Yes | CMS II,5 no. 97 | cross and dot | 4 | `1 1/2` | 2.6667 | `MISMATCH` | `PHWc41: VIN 1 ¹⁄₂` |

Additionally, `5` other roundels in `kaphtor_corpus.json` carry fractional or Aegean-numeral signs (`HT Wc 3001` `¹⁄₂`, `HT Wc 3019` `¹⁄₄`, `KE Wc 2` `¹⁄₅`, `PH Wc 46` `¹⁄₄`, `GO Wc 3` `𐄑,𐄈`); all `4` fraction-only roundels have `1`–`2` seal impressions where preserved in `sigla_db`.

### 2. Rim-Impression Ergonomics (`dimensions_cm`)

| Cohort | `N` | Median `seal_count` (IQR) | Median Circ. `cm` (IQR) | Median Rim Spacing `cm/seal` (Multi-Imp. IQR) | Spearman `rho` (`p_perm`) | Pearson `r` (`p_perm`) |
|---|---:|---:|---:|---:|---:|---:|
| All 132 SigLA roundel records | 132 | 4.0 (4.0) | 9.5819 (5.105) | 2.4609 (1.5316) | 0.6888 (`0.0002`) | 0.798 (`0.0002`) |
| Deduplicated 115 physical roundels | 115 | 4.0 (4.0) | 10.2102 (5.2622) | 2.4303 (1.4726) | 0.7295 (`0.0002`) | 0.8073 (`0.0002`) |
| Khania physical roundels only | 81 | 5.0 (4.0) | 11.4668 (5.1836) | 2.4347 (1.4791) | 0.7848 (`0.0002`) | 0.817 (`0.0002`) |
| Haghia Triada physical roundels only | 19 | 3.0 (1.0) | 7.3827 (1.0996) | 2.906 (1.5708) | 0.1877 (`0.44631`) | 0.1645 (`0.5031`) |

### 3. Site, Incised Token Class & CMS Seal/Motif Stratification (`N = 115` Physical Roundels)

**Site stratification:** Kruskal-Wallis `H = 27.2468`, `p_perm = 0.0002` (on all `132` records: `H = 39.1502`, `p_perm = 0.0002`).

| Site | Records (`132`) | Physical (`115`) | Median `seal_count` (IQR) | Mean `seal_count` | Min–Max |
|---|---:|---:|---:|---:|---:|
| Khania | 83 | 81 | 5.0 (4.0) | 5.2346 | 1–15 |
| Haghia Triada | 27 | 19 | 3.0 (1.0) | 2.6842 | 1–5 |
| Phaistos | 9 | 6 | 1.0 (0.75) | 1.6667 | 1–4 |
| Knossos | 5 | 4 | 4.0 (3.5) | 4.5 | 1–9 |
| Mallia | 3 | 2 | 3.5 (2.5) | 3.5 | 1–6 |
| Gournia | 2 | 1 | 5.0 (0.0) | 5.0 | 5–5 |
| Kea | 2 | 1 | 1.0 (0.0) | 1.0 | 1–1 |
| Zakros | 1 | 1 | 2.0 (0.0) | 2.0 | 2–2 |

**Incised token / Branch 6 ligature stratification:** Kruskal-Wallis `H = 17.4036`, `p_perm = 0.0066`.

| Token / Ligature Class | Physical `N` | Median `seal_count` (IQR) | Mean `seal_count` | Min–Max |
|---|---:|---:|---:|---:|
| `*411-VS (A411B)` | 12 | 4.0 (0.0) | 4.8333 | 2–15 |
| `O (AB61)` | 12 | 7.5 (3.25) | 6.6667 | 2–10 |
| `AB164 (*164)` | 11 | 2.0 (3.5) | 3.0 | 1–6 |
| `*301+*311 (A606)` | 10 | 5.0 (0.75) | 4.9 | 3–7 |
| `*86+*188 (A566)` | 6 | 7.5 (4.5) | 7.0 | 3–11 |
| `VIR+KA (A568)` | 5 | 6.0 (0.0) | 6.2 | 4–9 |
| `*304+PA (A629)` | 2 | 3.0 (2.0) | 3.0 | 1–5 |
| `CYP+D (A624)` | 2 | 3.0 (2.0) | 3.0 | 1–5 |
| `KU (AB81)` | 1 | 5.0 (0.0) | 5.0 | 5–5 |

**CMS seal stratification (`N >= 3` physical roundels):** Kruskal-Wallis `H = 27.8223`, `p_perm = 0.0002`. **CMS motif stratification (`N >= 3`):** `H = 26.297`, `p_perm = 0.0002`.

| Normalized CMS Motif (`N >= 3`) | Physical `N` | Median `seal_count` (IQR) | Mean `seal_count` | Min–Max |
|---|---:|---:|---:|---:|
| two facing goat heads | 19 | 4.0 (2.0) | 4.6842 | 2–9 |
| two lions couchants | 16 | 7.5 (5.25) | 7.375 | 2–15 |
| cow licking suckling calf | 13 | 5.0 (2.0) | 4.5385 | 1–9 |
| talismanic fly | 13 | 3.0 (1.0) | 2.7692 | 2–4 |
| butterfly | 11 | 2.0 (2.5) | 3.0 | 1–9 |
| unknown | 4 | 1.5 (2.0) | 2.5 | 1–6 |
| woman at shrine | 3 | 6.0 (4.5) | 6.3333 | 2–11 |

**Multi-seal roundel audit:** `len(seals) >= 2` in `sigla_db` schema = `0`. Auditing compound CMS strings (`18` physical roundels) reveals **`1` genuine multi-seal roundel (`KN Wc 3`**, `CMS II,8 nos. 116, 121` — `'three rosettes (no. 116), cross and dot (no. 121)'`, `seal_count = 3`); the other `17` are Khania roundels (`KH Wc 2001`, `2002`, `2019`, `2020`, `2034`, `2035`, `2062`, `2084`, `2101–2105`, `2110`, `2115`, `2118`) citing a multi-volume CMS cross-reference (`CMS V no. 236; V Supp. 1A nos. 144, 163`) for a single motif (`two lions couchants`).

---

## Task 12.2 — Quantitative Metrology & Multi-Commodity Ration Discovery

### 1. Corpus Scope, Exact Fraction Parse Rate & Numeral Granularity

- **Quantified tablets (`kaphtor_corpus.json`):** `347` tablet faces (`35` `KU-RO`, `312` non-`KU-RO`) grouping into **`273` physical `parent_object` tablets** (`30` `KU-RO`, `243` non-`KU-RO`).
- **Exact `Fraction` parse rate (Corazza `H16/A24`):** **`99.57%`** (`1616/1623`; unparsed `7`, mostly damaged/uncertain Linear A fraction ligatures).
- **Integer granularity (`N = 1167` clean integers):**
  - `= 1`: `288` (`24.68%`)
  - `2–4`: `294` (`25.19%`)
  - Multiples of `5`: `302` (`25.88%` overall; **`51.62%` among integers `>= 5`** vs `20.0%` uniform baseline)
  - Multiples of `10`: `194` (`16.62%` overall; **`48.26%` among integers `>= 10`** vs `10.0%` uniform baseline)
  - `>= 100`: `68` (`5.83%`)
- **Benford's Law first-digit test:** All integers `chi2 = 102.969` (`df = 8`, `p_mc = 0.0002`); integers `>= 2` `chi2 = 95.2457` (`df = 8`, `p_mc = 0.0002`).

### 2. Commodity Lot-Size & Fraction Hierarchy

Kruskal-Wallis across all 8 commodities: `H = 114.3351`, `p_perm = 0.0002`. (Note: Kaphtor transliterates `FIC` as `NI` and `*303` as `CYP`.)

| Commodity | Physical Tablets | Entries | Median Qty (IQR) | Mean Qty | Fraction Attachment Rate |
|---|---:|---:|---:|---:|---:|
| `GRA` | 56 | 102 | 12.5 (36.0) | 56.5303 | 18.63% (19/102) |
| `OLE` | 39 | 112 | 3.0 (5.125) | 7.2182 | 34.82% (39/112) |
| `OLIV` | 15 | 25 | 3.0 (13.75) | 9.4747 | 28.0% (7/25) |
| `VIN` | 28 | 37 | 3.0 (6.0) | 10.5448 | 37.84% (14/37) |
| `NI` | 46 | 59 | 2.1875 (9.1667) | 15.479 | 44.07% (26/59) |
| `CYP` | 41 | 75 | 0.5 (1.6833) | 1.9426 | 72.0% (54/75) |
| `VIR` | 29 | 38 | 14.5 (53.5) | 40.1102 | 5.26% (2/38) |
| `*304` | 27 | 30 | 3.0 (8.9375) | 5.4997 | 26.67% (8/30) |

### 3. Multi-Commodity Ration & Proportionality Search (All Physical Tablets vs Non-`KU-RO`)

| Pair (`A:B`) | All `N` | Non-`KU-RO` `N` | Median Ratio `Q_A/Q_B` (IQR) [All] | Spearman `rho` (`p_perm`) [All] | Pearson `r` (`p_perm`) [All] | Closest Canonical | Within ±15% of `1:1` |
|---|---:|---:|---:|---:|---:|---|---:|
| `GRA:NI` | 15 | 12 | 1.9091 (2.0304) | 0.8415 (`0.0004`) | 0.6972 (`0.0054`) | `2:1` | 1/15 (6.7%) |
| `VIR:GRA` | 6 | 5 | 0.3154 (1.3406) | -0.4286 (`0.40272`) | -0.163 (`0.70466`) | `1:1` | 0/6 (0.0%) |
| `VIR:NI` | 9 | 4 | 8.0 (20.2476) | 0.5667 (`0.12118`) | 0.3663 (`0.32673`) | `10:1` | 0/9 (0.0%) |
| `OLE:VIN` | 11 | 10 | 2.325 (4.7467) | 0.5877 (`0.06639`) | 0.3664 (`0.16377`) | `2:1` | 1/11 (9.1%) |
| `GRA:OLIV` | 11 | 9 | 7.2 (22.8716) | 0.3364 (`0.31914`) | 0.3677 (`0.31454`) | `10:1` | 0/11 (0.0%) |
| `GRA:OLE` | 19 | 17 | 4.64 (7.718) | 0.703 (`0.002`) | 0.5407 (`0.0178`) | `5:1` | 0/19 (0.0%) |
| `GRA:VIN` | 9 | 8 | 2.205 (5.5333) | 0.6285 (`0.07139`) | 0.9217 (`0.018`) | `2:1` | 1/9 (11.1%) |
| `OLE:NI` | 14 | 12 | 1.4593 (4.5755) | 0.0155 (`0.95801`) | 0.1576 (`0.56229`) | `3:2` | 0/14 (0.0%) |
| `GRA:*304` | 16 | 14 | 7.2333 (12.2943) | 0.7816 (`0.0014`) | 0.3883 (`0.09078`) | `10:1` | 0/16 (0.0%) |
| `CYP:NI` | 18 | 13 | 1.362 (1.8351) | 0.5974 (`0.0074`) | 0.8257 (`0.0012`) | `3:2` | 3/18 (16.7%) |
| `CYP:VIN` | 8 | 5 | 1.6637 (2.2815) | 0.2381 (`0.58128`) | 0.4172 (`0.27235`) | `3:2` | 0/8 (0.0%) |

### 4. Within-Tablet Audit of Classic Multi-Commodity Tablets (`13` Tablets)

| Tablet | `KU-RO` | Commodity Totals | Key Within-Tablet Ratios |
|---|---|---|---|
| `HT 2` | No | OLE=141.0 | — |
| `HT 14` | No | *304=15.0, GRA=77.0, OLE=15.0, OLIV=27.0 | GRA:OLE=5.1333, GRA:OLIV=2.8519, GRA:*304=5.1333 |
| `HT 28` | No | *304=2.0, GRA=30.0, NI=10.0, OLE=25.55, VIN=16.0, VIR=6.0 | GRA:NI=3.0, GRA:OLE=1.1742, GRA:VIN=1.875, GRA:*304=15.0, OLE:VIN=1.5969, VIR:NI=0.6 |
| `HT 30` | No | CYP=22.5, NI=7.6, OLE=0.6, VIN=9.0 | CYP:NI=2.9605, CYP:VIN=2.5, OLE:VIN=0.0667 |
| `HT 90` | No | *304=1.0, GRA=21.0, NI=11.0, OLE=4.0 | GRA:NI=1.9091, GRA:OLE=5.25, GRA:*304=21.0 |
| `HT 91` | No | *304=0.0417, GRA=0.3, NI=0.0417, OLE=0.1667, OLIV=0.0417, VIN=0.0417 | GRA:NI=7.2, GRA:OLE=1.8, GRA:OLIV=7.2, GRA:VIN=7.2, GRA:*304=7.2, OLE:VIN=4.0 |
| `HT 99` | No | CYP=4.0, NI=4.0, VIN=1.0625 | CYP:NI=1.0, CYP:VIN=3.7647 |
| `HT 100` | Yes | *304=12.0, CYP=5.25, NI=2.2, OLE=5.8125, VIN=2.5, VIR=74.0 | CYP:NI=2.3864, CYP:VIN=2.1, OLE:VIN=2.325, VIR:CYP=14.0952, VIR:NI=33.6364 |
| `HT 114` | No | GRA=10.0, NI=1.0, OLE=7.0, VIN=1.0 | GRA:NI=10.0, GRA:OLE=1.4286, GRA:VIN=10.0, OLE:VIN=7.0 |
| `HT 116` | Yes | *304=15.0, GRA=109.0, OLE=18.0, OLIV=5.0 | GRA:OLE=6.0556, GRA:OLIV=21.8, GRA:*304=7.2667 |
| `HT 121` | No | GRA=5.0, NI=2.0, OLE=14.0, VIN=3.0 | GRA:NI=2.5, GRA:OLE=0.3571, GRA:VIN=1.6667, OLE:VIN=4.6667 |
| `HT 125` | No | *304=10.0, GRA=29.5, NI=23.0, OLE=3.6667 | GRA:NI=1.2826, GRA:OLE=8.0455, GRA:*304=2.95 |
| `ZA 10` | No | *(no target ideograms)* | — |

---

## Task 12.3 — Complete `KI-RO` Deficit Audit (`11` Physical Tablets / `12` Faces)

Note: `ARKH 4b` contains prefixed `A-KI-RO 3` (excluded from standalone `KI-RO`). Across the `7` tablets with a quantifiable deficit fraction, median `KI-RO / (Delivered + KI-RO)` is **`0.2365`** (IQR `0.1191`, range `0.0435`–`0.4124`).

| Tablet | Delivered / `KU-RO` | `KI-RO` | Sum | Deficit Fraction | Notes |
|---|---:|---:|---:|---:|---|
| `HT 1` | 336.0 | 197.0 | 533.0 | 37.0% | KI-RO precedes the 4 recipient entries (sum=336); ambiguous whether 197 is a deficit against 336 or an independent entry. |
| `HT 15` | 570.0 | 400.0 | 970.0 | 41.2% | 570 + 400 = 970 (multiple of 10); if combined with 684 -> 1,654. |
| `HT 30` | 31.6 | 10.1 | 41.7 | 24.2% | Classic parallel delivered-vs-KI-RO commodity ledger; VIN 8.5 + 0.5 = 9.0 (exact integer), *23M 1 + 1 = 2. |
| `HT 34` | 70.0 | 30.0 | 100.0 | 30.0% | PA3 70 + KI-RO 30 = 100 (exact multiple of 10; total all integers 200+245+100+70+30 = 645, multiple of 5). |
| `HT 37` | — | 43.0 | — | — | Top delivered section is damaged/fragmentary; KI-RO section lists 3 entries summing to 43. |
| `HT 55` | — | 4.0 | — | — | Fragmentary personnel deficit roster; no delivered total preserved. |
| `HT 88` | 20.0 | 6.0 | 26.0 | 23.1% | Personnel roster: VIR+KA 20 (or 20+6=26; if RE-ZA 6 is separate, 20 vs 6 -> 26). |
| `HT 93` | 165.0 | — | — | — | KI-RO appears at end of face b without a preserved following numeral. |
| `HT 94` | 110.0 | 5.0 | 115.0 | 4.3% | KU-RO 110 (face a) + KI-RO KU-RO 5 (face b) = 115 (exact multiple of 5). |
| `HT 117` | — | 10.0 | — | — | Entire section is a KI-RO personnel roster totaling KU-RO 10 (plus 5 under SA-TA = 15). |
| `HT 123+124a` | 25.0625 | 6.0 | 31.0625 | 19.3% | 4 sub-entries sum exactly to OLIV 93.5 and *308 25+1/16; KI-RO total = 6 (25 + 6 = 31, not mult of 5). |
| `HT 123+124b` | 20.0 | 5.0 | 25.0 | 20.0% | Textbook KU-RO 20 + KI-RO 5 = 25 (exact multiple of 5; exact 20.0% deficit). |

### Round-Target Snapping Permutation Test (`5,000` Random-Shift Draws)

- **Strict `5` exact integer `(Delivered/KU-RO, KI-RO)` pairs (`HT 15`, `HT 34`, `HT 88`, `HT 94`, `HT 123+124b`):**
  - Multiples of `5`: **`4/5` (`80.0%`)** vs `1.0` expected (`p_perm = 0.0068`)
  - Multiples of `10`: **`2/5` (`40.0%`)** vs `0.5` expected (`p_perm = 0.07778`)
- **Extended `7` pairs (adding `HT 123+124a` integer part `25+6=31` and `HT 1` `336+197=533`):**
  - Multiples of `5`: **`4/7` (`57.1%`)** vs `1.4` expected (`p_perm = 0.03259`)
  - Multiples of `10`: **`2/7` (`28.6%`)** vs `0.7` expected (`p_perm = 0.14397`)
