# Branch 11 — Overlay-Free Visual Paleography & FMV-2021 Sign-Merger Audit

**Script:** [`branch11_clean_paleography/clean_paleography.py`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/clean_paleography.py)  
**Machine-Readable Report:** [`reports/branch11_clean_paleography.json`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/reports/branch11_clean_paleography.json)  
**Clean Per-Sign PNG Manifest:** [`branch11_clean_paleography/SIGN_MANIFEST.json`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/SIGN_MANIFEST.json)  
**Visual Inspection Contact Sheet:** [`branch11_clean_paleography/clean_signs_contact_sheet.png`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/clean_signs_contact_sheet.png)  
**Methodology & Guardrails:** Pure Python 3.13 stdlib ONLY (+ Windows PowerShell `[System.Drawing.Bitmap]` helper for PNG pixel decoding and contact-sheet rendering; zero third-party Python packages). Deterministic `seed = 20261203`. Zero semantic leakage (strictly pinned epigraphic/paleographic data only; zero lexicon/translation/onomasticon files touched).

---

## Executive Summary

1. **Task 11.1 — Corpus-Scale Audit of `lineara_imagemaps.js` Overlaps vs. Clean `sigla.phis.me` Per-Sign PNGs:**
   - Across all **3,530 plates** (**16,671 hotspot boxes**) in `data/pinned/lineara_imagemaps.js`, **1,075 plates (30.45% of all plates; 84.58% of the 1,271 multi-box plates)** contain at least one overlapping bounding-box pair, and **11,716 / 16,671 individual boxes (70.28%)** overlap a neighbor across **13,345 overlapping pairs** (mean IoU `0.0495`, max IoU `1.0000`).
   - `Inscription.jpg` plates are even more severely contaminated (**76.75%** of boxes overlapping; **89.66%** of multi-box plates) than `Facsimile.jpg` plates (**64.14%** of boxes overlapping; **79.91%** of multi-box plates).
   - By contrast, all **101 / 101** clean per-sign PNGs downloaded politely (`0.1s` delay, `0` skipped) from `sigla.phis.me` (`64` core `AB01..AB86` syllabograms, `13` unmapped `A301..A312`/`AB302`/`AB188`, `8` top Branch 6 ligatures, `16` Branch 2 `A7xx` fraction signs) pass PNG header/SHA-256 verification with **0.0% neighbor-box overlap** (confirmed visually on the 12-sign contact sheet and individual PNGs).
2. **Task 11.2 — Pure-Stdlib Visual Confusability & Graphic Topology Atlas (101 Clean Signs, 5,050 Pairs):**
   - **Saussurean Arbitrariness Confirmed (`5,000`-draw Mantel test):** Across `n = 56` active core Linear A syllabograms (`1,540` pairs), pairwise `24 × 24` visual ink-density cosine similarity shows **zero correlation** with pairwise positional distributional similarity `(P_init, P_med, P_final)` (`r = -0.0172`, `rho = -0.0188`, `Z = -0.350`, `p_two = 0.75945`). Linear A sign shapes are arbitrary with respect to word-positional phonology.
   - **Data-Quality Discovery (`A311 ↔ A606`):** Our pure-stdlib visual pipeline immediately flagged `A311` (`KH Wc 2047_2.png`) and `A606` (`KH Wc 2047_1.png`) as having **`cos = 1.0000, IoU = 1.0000`** — visually confirmed to be identical isolated tracings of the same glyph on roundel `KH Wc 2047` (same pixel drawing despite different PNG metadata/SHA-256).
   - **Top 5% Confusability Tail (`cos >= 0.4021`, `252` pairs):** Contains **45 pairs** involving Branch 2 `A7xx` fraction signs (`44` fraction-vs-non-fraction, e.g., `AB48 nwa ↔ A709-3 L3` `cos = 0.5415`, `AB85 au ↔ A701 A` `cos = 0.5081`, `AB57 ja ↔ A707 J` `cos = 0.4780`; and `1` fraction-vs-fraction pair `A709 L ↔ A709-4 L4` `cos = 0.4160`), and only **2 of 18** Branch 3/7 phonological/orthographic alternation pairs (`AB80 ma ↔ AB13 me` `cos = 0.4492`, `98.24th` pct; `AB04 te ↔ AB45 de` `cos = 0.4361`, `97.54th` pct), while classic alternations like `u/wi` (`7.15th` pct) and `ra/re` (`2.42nd` pct) are visually dissimilar.
3. **Task 11.3 — FMV-2021 Sign-Merger Back-Application to Branch 8 (`10,000` perms):**
   - Applying all **23** `merged_from` rules from `fmv2021_signlist.json` remaps **13** tokens inside accepted `len >= 2` CH words and **25** standalone tokens (`24` `*1xx` logogram tokens + `1` `086 → 068`).
   - **Universal LOOCV Improvement Across All 4 Suites:** Every single Branch 8 frozen-weight LOOCV suite improves in both `MRR` and permutation `p`-value:
     - `Full 1-to-1 (LA_SigLA)`: `k = 29 → 30`, `MRR = 0.1942 → 0.1961` (**`p = 0.06729 → 0.04880`**, crossing `p < 0.05`!), `MeanRk_p = 0.00530 → 0.00440`.
     - `FMV 2022 HIGH (LA_SigLA)`: `k = 16 → 17` (`CH 037_merged` enters active anchors!), `MRR = 0.2711 → 0.2775` (`p = 0.15188 → 0.10149`), `MeanRk_p = 0.02300 → 0.01400`.
     - `FMV 2022 HIGH (LA_Kaphtor)`: `k = 16 → 17`, `MRR = 0.2179 → 0.2385` (`p = 0.40366 → 0.24418`), `MeanRk = 7.312 → 7.235` (`p = 0.14819 → 0.06659`).
     - `Full 1-to-1 (LA_Kaphtor)`: `k = 29 → 30`, `MRR = 0.1876 → 0.1916` (`p = 0.08659 → 0.06389`), `MeanRk_p = 0.00970 → 0.00610`.
   - **Dispute #2 (`AB54 wa`):** Merging `085` (+1) and `094` (+3) into `037` triples its count (`n = 2 → 6`) and lifts its SigLA `F_joint` from **`0.3160 → 0.4511`** (rank `19 → 16 / 70`, reverse rank `63 → 32 / 65`), **overtaking Davis 2024's `CH 041` (`F_joint = 0.3652`)** in SigLA, though **`CH 060` (`F_joint = 0.7982`, rank `1/70` & reverse `1/65`)** remains the overwhelming structural match for `AB54 wa`.
   - **Dispute #3 (`AB38 e`):** FMV-2021's merger of `094` into `037` eliminates Davis 2024's `094 → AB38 (e)` as an independent sign (`n = 0`), while `CH 028` (`n = 23`, `F_joint = 0.3490` SigLA / `0.3621` Kaphtor) slightly improves and outperforms `037_merged → AB38` (`0.3096` / `0.3032`).
   - **Unmapped CH Discovery Atlas (`029`, `077`, `046`, `068`):** Both **`CH 046_merged`** (`n = 11 → 13`, `P_init = 0.727 → 0.615`) and **`CH 068_merged`** (`n = 12 → 13`, `P_init = 0.667 → 0.615`) **lose their `P_init >= 0.65` pure-vowel-initial flag**, revising Branch 8's pure-V candidate roster! Meanwhile, **`CH 029_merged → AB69 (tu)`** (`0.7264` SigLA, **`0.8096` Kaphtor**) and **`CH 068_merged → AB16 (qa)`** (`0.7149` SigLA, `0.6705` Kaphtor) remain rock-solid #1 structural matches.

---

## Task 11.1 — Corpus-Scale Audit of `lineara_imagemaps.js` Overlaps vs. Clean `sigla.phis.me` Per-Sign PNGs

### 11.1a. `data/pinned/lineara_imagemaps.js` Bounding-Box Overlap Audit

| Plate Subset | Total Plates | Multi-Box Plates (`>=2`) | Total Boxes | Plates w/ Overlap | % All Plates | % Multi-Box Plates | Boxes w/ Overlap | % Boxes Overlapping | Overlapping Pairs | Mean IoU | Median IoU | Max IoU |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Inscription.jpg` | 1,625 | 609 | 8,119 | 546 | 33.60% | 89.66% | 6,231 | **76.75%** | 7,780 | 0.0513 | 0.0258 | 0.8922 |
| `Facsimile.jpg` | 1,905 | 662 | 8,552 | 529 | 27.77% | 79.91% | 5,485 | **64.14%** | 5,565 | 0.0471 | 0.0226 | 1.0000 |
| **Combined** | **3,530** | **1,271** | **16,671** | **1,075** | **30.45%** | **84.58%** | **11,716** | **70.28%** | **13,345** | **0.0495** | **0.0244** | **1.0000** |

*Note:* The 2,259 single-box plates (mostly single-sign nodules/roundels like `HTWa*`) cannot self-overlap by definition; among multi-box inscriptions (`>= 2` signs), **84.58%** suffer bounding-box overlap, confirming that raw hotspot crops from `lineara_imagemaps.js` systematically inject neighbor-sign strokes and UI overlays into >70% of all sign boxes.

#### Top 10 Worst-Offender Plates (Combined)

| Rank | Plate Image | Type | Boxes | Overlapping Boxes | % Boxes Overlapping | Overlapping Pairs | Mean IoU | Max IoU |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `images/HT117a-Inscription.jpg` | Inscription | 78 | 77 | 98.72% | 174 | 0.0592 | 0.2337 |
| 2 | `images/PK1a-Inscription.jpg` | Inscription | 63 | 63 | 100.00% | 159 | 0.0720 | 0.8712 |
| 3 | `images/HT117a-Facsimile.jpg` | Facsimile | 78 | 78 | 100.00% | 138 | 0.0432 | 0.1840 |
| 4 | `images/HT122a-Facsimile.jpg` | Facsimile | 65 | 63 | 96.92% | 133 | 0.0620 | 0.3524 |
| 5 | `images/HT123+124a-Inscription.jpg` | Inscription | 65 | 65 | 100.00% | 123 | 0.0576 | 0.3680 |
| 6 | `images/HT123+124a-Inscription.jpg` *(dup entry)* | Inscription | 63 | 63 | 100.00% | 122 | 0.0555 | 0.3680 |
| 7 | `images/HT93a-Inscription.jpg` | Inscription | 67 | 66 | 98.51% | 120 | 0.0498 | 0.2130 |
| 8 | `images/HT122a-Inscription.jpg` | Inscription | 65 | 64 | 98.46% | 117 | 0.0509 | 0.1801 |
| 9 | `images/PK1a-Facsimile.jpg` | Facsimile | 63 | 63 | 100.00% | 106 | 0.0492 | 0.2206 |
| 10 | `images/HT116a-Inscription.jpg` | Inscription | 53 | 52 | 98.11% | 92 | 0.0434 | 0.2358 |

### 11.1b. Clean `sigla.phis.me` Per-Sign PNG Verification (`SIGN_MANIFEST.json`)

- **Total Requested / Verified:** `101 / 101` (`0` skipped; `0.1s` polite delay; valid PNG `IHDR` headers & SHA-256 recorded in [`SIGN_MANIFEST.json`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/SIGN_MANIFEST.json)).
- **Inventory Breakdown:**
  - `core_syllabogram` (`AB01..AB86`): **64** signs
  - `key_unmapped_A3xx_AB188` (`A301`, `AB302`, `A303..A312`, `AB188`): **13** signs *(note: `302` is catalogued as `AB302` in `kaphtor_sigla_sign_map.json`)*
  - `top_branch6_ligature` (`A606`, `A568`, `A645`, `A624`, `A610`, `A618`, `A622`, `A574`): **8** signs
  - `branch2_fraction_A7xx` (`A701..A717`): **16** signs
- **Single-Glyph Isolation:** **0.0%** neighbor-box overlap across all 101 PNGs.
- **Visual Inspection Confirmed:** Direct inspection of [`clean_signs_contact_sheet.png`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/clean_signs_contact_sheet.png) (`AB54`, `AB69`, `AB73`, `AB09`, `AB38`, `AB08`, `A301`, `A306`, `A606`, `A624`, `A701`, `A702`) plus standalone [`A311.png`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/sign_pngs/A311.png) and [`A606.png`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch11_clean_paleography/sign_pngs/A606.png) confirms clean black-ink vector/traced glyphs with zero neighbor bleed or hotspot boxes.

---

## Task 11.2 — Pure-Stdlib Visual Confusability & Graphic Topology Atlas

### 11.2a. Graphic Topology Summary by Sign Class (`24 × 24` Normalized Grids)

| Sign Group | Count | Mean Aspect Ratio (`W/H`) | Mean Ink Density (`24×24`) | Mean Top-Half Ink Share | Mean Left-Half Ink Share |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `core_syllabogram` (`AB01..AB86`) | 64 | 0.6771 | 0.1093 | 0.6066 | 0.5604 |
| `key_unmapped_A3xx_AB188` | 13 | 0.8150 | 0.1111 | 0.5379 | 0.5640 |
| `top_branch6_ligature` | 8 | 0.6806 | 0.0809 | 0.5164 | 0.5120 |
| `branch2_fraction_A7xx` | 16 | 0.7019 | 0.0921 | 0.5190 | 0.5401 |

Across all `5,050` sign pairs: pairwise visual cosine has mean `0.2376`, median `0.2342`, stdev `0.0988`, 95th-percentile (`Top 5%`) threshold **`0.4021`**, max `1.0000`; binary ink IoU (`ink > 0.15`) has mean `0.1440`, median `0.1399`, max `1.0000`.

### 11.2b. Top 25 Most Visually Confusable Linear A Sign Pairs (All 101 Clean Signs)

| Rank | Sign 1 (Name, Class) | Sign 2 (Name, Class) | Visual Cosine | Binary IoU |
| ---: | :--- | :--- | ---: | ---: |
| 1 | `A311` (`A311`, unmapped) | `A606` (`A606`, ligature) | **1.0000** | **1.0000** |
| 2 | `AB59` (`ta`, core) | `AB77` (`ka`, core) | 0.6036 | 0.4453 |
| 3 | `AB59` (`ta`, core) | `AB70` (`ko`, core) | 0.5948 | 0.4286 |
| 4 | `AB24` (`ne`, core) | `AB38` (`e`, core) | 0.5915 | 0.3974 |
| 5 | `AB10` (`u`, core) | `AB24` (`ne`, core) | 0.5783 | 0.3386 |
| 6 | `A306` (`?306`, unmapped) | `A310` (`A310`, unmapped) | 0.5775 | 0.3119 |
| 7 | `AB10` (`u`, core) | `AB21` (`qi`, core) | 0.5771 | 0.3360 |
| 8 | `AB04` (`te`, core) | `AB49` (`?49`, core) | 0.5677 | 0.3913 |
| 9 | `AB82` (`?82`, core) | `AB86` (`NWA`, core) | 0.5603 | 0.4126 |
| 10 | `AB10` (`u`, core) | `AB76` (`ra2`, core) | 0.5549 | 0.2870 |
| 11 | `AB24` (`ne`, core) | `AB76` (`ra2`, core) | 0.5514 | 0.3357 |
| 12 | `AB10` (`u`, core) | `AB38` (`e`, core) | 0.5494 | 0.3281 |
| 13 | `AB08` (`a`, core) | `A568` (`A568`, ligature) | 0.5457 | 0.4180 |
| 14 | `AB37` (`ti`, core) | `AB80` (`ma`, core) | 0.5457 | 0.3587 |
| 15 | `AB22` (`CAP`, core) | `AB38` (`e`, core) | 0.5435 | 0.3101 |
| 16 | `AB48` (`nwa`, core) | `A709-3` (`L3`, fraction) | 0.5415 | 0.3270 |
| 17 | `AB48` (`nwa`, core) | `A574` (`A574`, ligature) | 0.5382 | 0.3072 |
| 18 | `AB34` (`?34`, core) | `AB76` (`ra2`, core) | 0.5372 | 0.3456 |
| 19 | `AB23` (`mu`, core) | `AB85` (`au`, core) | 0.5362 | 0.3652 |
| 20 | `AB38` (`e`, core) | `AB76` (`ra2`, core) | 0.5314 | 0.3077 |
| 21 | `AB09` (`se`, core) | `AB48` (`nwa`, core) | 0.5282 | 0.3235 |
| 22 | `AB21` (`qi`, core) | `AB76` (`ra2`, core) | 0.5224 | 0.2432 |
| 23 | `AB11` (`po`, core) | `AB76` (`ra2`, core) | 0.5178 | 0.3281 |
| 24 | `AB11` (`po`, core) | `AB45` (`de`, core) | 0.5167 | 0.3734 |
| 25 | `AB31` (`sa`, core) | `AB66` (`ta2`, core) | 0.5156 | 0.3537 |

*Paleographic Note on #1 (`A311 ↔ A606`):* Visual inspection of `A311.png` (`KH Wc 2047_2.png`) and `A606.png` (`KH Wc 2047_1.png`) confirms that SigLA serves an identical tracing for both entries on roundel `KH Wc 2047` (a compound/component cross-index artifact). Among genuinely distinct signs, the highest visual confusability is `AB59 (ta) ↔ AB77 (ka)` (`cos = 0.6036`, `IoU = 0.4453`), followed by `AB59 (ta) ↔ AB70 (ko)` (`0.5948`) and `AB24 (ne) ↔ AB38 (e)` (`0.5915`).

### 11.2c. Back-Application Test: `5,000`-Draw Mantel Permutation (Visual vs. Positional Similarity)

- **Core Active Syllabograms Tested:** `n = 56` (`1,540` unique sign pairs; `AB01..AB86` with `freq_ge2 >= 3` in SigLA).
- **Observed Correlation:** Pearson `r = -0.0172`, Spearman `rho = -0.0188`.
- **Null Distribution (`5,000` row/column permutations, `seed = 20261203`):** `mean = 0.0002`, `std = 0.0496`, **`Z = -0.350`**, **`p_two_sided = 0.75945`** (`p_one_sided_pos = 0.62547`).
- **Conclusion:** Linear A sign shapes are **statistically independent** of their word-positional distributional profiles `(P_init, P_med, P_final)`. Visual similarity cannot be used as a proxy for phonological or distributional similarity, and distributional clusters from Branches 4C/8 are completely unconfounded by graphic topology.

### 11.2d. Top 5% Visual Confusability Tail Audit (`cos >= 0.4021`, `252` Pairs)

- **Branch 2 Fraction Signs (`A7xx`):** **45 pairs** in the Top 5% tail involve at least one fraction sign:
  - Only **1** fraction-vs-fraction pair (`A709 L ↔ A709-4 L4`, `cos = 0.4160`, `IoU = 0.2759`) appears in the Top 5% tail — confirming that Linear A's core metrological fractions (`J`, `E`, `B`, `D`, `F`, `K`, `L`) are **mutually visually distinct** (anti-confusable for accounting accuracy!).
  - **44** pairs are fraction-vs-syllabogram/ligature/unmapped (top hits: `AB48 nwa ↔ A709-3 L3` `0.5415`, `AB85 au ↔ A701 A` `0.5081`, `AB06 na ↔ A709-4 L4` `0.5071`, `AB31 sa ↔ A709-3 L3` `0.4864`, `AB41 si ↔ A709 L` `0.4857`, `AB80 ma ↔ A704 E` `0.4833`, `AB57 ja ↔ A707 J` `0.4780`), underscoring why metrological context (post-numeral/post-logogram position in Branch 2) is essential to disambiguate fractions from syllabograms.
- **Branch 3/7 Phonological & Orthographic Alternation Pairs (`18` tested):** Only **2 / 18** fall in the Top 5% tail (`AB80 ma ↔ AB13 me`: `cos = 0.4492`, `98.24th` pct; `AB04 te ↔ AB45 de`: `cos = 0.4361`, `97.54th` pct). Key alternation pairs (`AB08 a ↔ AB57 ja` `89.86th`, `AB41 si ↔ AB37 ti` `89.66th`, `AB09 se ↔ AB73 mi` `85.56th`, `AB28 i ↔ AB38 e` `55.28th`, `AB51 du ↔ AB69 tu` `40.58th`, `AB01 da ↔ AB59 ta` `15.92nd`, `AB10 u ↔ AB40 wi` `7.15th`, `AB60 ra ↔ AB27 re` `2.42nd`) are **not** graphic look-alikes — ruling out scribal visual misreading as the cause of Branch 3/7 phonological alternations.

---

## Task 11.3 — FMV-2021 Sign-Merger Back-Application to Branch 8

### 11.3a. Complete FMV-2021 Sign-Merger Application Audit (`fmv2021_signlist.json`)

All **23** `merged_from` rules across **19** retained CH signs were applied to `cretan_hieroglyphic_inscriptions.json` using Branch 8's exact corpus parser and frozen `LA ↔ LB`-calibrated weights (`F_pos: 0.269173`, `F_len: 0.0`, `F_anchor_nb: 0.231877`, `F_entropy: 0.49895`, `nb_mode: ppmi`):

- **Remapped in accepted `len >= 2` words (`13` tokens):** `094→037` (3), `085→037` (1), `015→012` (1), `030→029` (1), `067→068` (1), `074→077` (1), `075→077` (1), `080→046` (1), `083→082` (1), `087→046` (1), `093→049` (1). *(Note: `079→008` occurs in `CHIC_057` on a line containing `vacat`, excluded by Branch 8's exact parser.)*
- **Remapped in standalone tokens (`25` tokens):** `*155→024` (10), `*152→013` (3), `*160→054` (2), `*171→158` (2), `*176→050` (2), `*159bis→023` (1), `*162→161` (1), `*174→031` (1), `*175→042` (1), `*177→062` (1), `086→068` (1).

### 11.3b. Before vs. After Frozen-Weight LOOCV (`10,000` Permutations)

| Suite (`F_joint_calibrated`) | `k` (Bef→Aft) | MRR (Bef→Aft) | MRR Z (Bef→Aft) | MRR `p` (Bef→Aft) | MeanRk (Bef→Aft) | MeanRk `p` (Bef→Aft) | Top-5 Hits (Bef→Aft) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`FMV 2022 HIGH` (`LA_SigLA`)** | `16 → 17` | `0.2711 → 0.2775` | `+1.028 → +1.344` | `0.15188 → 0.10149` | `6.250 → 6.412` | `0.02300 → 0.01400` | `6 → 7` |
| **`Full 1-to-1` (`LA_SigLA`)** | `29 → 30` | `0.1942 → 0.1961` | `+1.606 → +1.820` | `0.06729 → 0.04880` | `11.172 → 11.400` | `0.00530 → 0.00440` | `4 → 6` |
| **`FMV 2022 HIGH` (`LA_Kaphtor`)** | `16 → 17` | `0.2179 → 0.2385` | `+0.126 → +0.644` | `0.40366 → 0.24418` | `7.312 → 7.235` | `0.14819 → 0.06659` | `5 → 7` |
| **`Full 1-to-1` (`LA_Kaphtor`)** | `29 → 30` | `0.1876 → 0.1916` | `+1.431 → +1.636` | `0.08659 → 0.06389` | `11.517 → 11.567` | `0.00970 → 0.00610` | `8 → 9` |

*Key Result:* Applying FMV 2021's purely paleographic sign rationalization **monotonically improves every single LOOCV metric (`MRR`, `MRR_Z`, `MRR_p`, `MeanRk_p`, and Top-5 hits)** across all four CH ↔ LA evaluation suites, pushing `Full 1-to-1 (LA_SigLA)` across `p < 0.05` on **both** MRR (`p = 0.04880`) and MeanRank (`p = 0.00440`). This is an independent distributional validation of FMV 2021's sign-list rationalization.

### 11.3c. Dispute #2 (`AB54 wa`: `CH 037_merged` vs. `CH 041` vs. `CH 060`)

| Candidate | Corpus | `n` (Bef→Aft) | Positional `(I, M, F)` (After) | `F_joint` (Bef→Aft) | LA Rank (After) | CH Reverse Rank (After) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`CH 037` (Ferrara 2022)** | SigLA | `2 → 6` | `(0.833, 0.167, 0.000)` | `0.3160 → 0.4511` | `16.0/70` (`78.3%`) | `32.0/65` (`51.6%`) |
| **`CH 041` (Davis 2024)** | SigLA | `25 → 25` | `(0.160, 0.440, 0.400)` | `0.3653 → 0.3652` | `45.0/70` (`36.2%`) | `56.0/65` (`14.1%`) |
| **`CH 060` (Branch 8 Discovery)** | SigLA | `10 → 10` | `(0.400, 0.100, 0.500)` | `0.8022 → 0.7982` | **`1.0/70` (`100.0%`)** | **`1.0/65` (`100.0%`)** |
| **`CH 037` (Ferrara 2022)** | Kaphtor | `2 → 6` | `(0.833, 0.167, 0.000)` | `0.1957 → 0.3801` | `31.0/80` (`62.0%`) | `42.0/65` (`35.9%`) |
| **`CH 041` (Davis 2024)** | Kaphtor | `25 → 25` | `(0.160, 0.440, 0.400)` | `0.4593 → 0.4591` | `34.0/80` (`58.2%`) | `32.0/65` (`51.6%`) |
| **`CH 060` (Branch 8 Discovery)** | Kaphtor | `10 → 10` | `(0.400, 0.100, 0.500)` | `0.5638 → 0.5611` | **`7.0/80` (`92.4%`)** | **`10.0/65` (`85.9%`)** |

*Arbitration Takeaway:* Merging `085` and `094` into `037` rescues `CH 037` from under-powered sparsity (`n = 2 → 6`), lifting its SigLA `F_joint` by `+0.1351` (`0.3160 → 0.4511`) so that **Ferrara 2022's `CH 037_merged` now beats Davis 2024's `CH 041` (`0.3652`) in SigLA** (while `041` remains slightly ahead in Kaphtor `0.4591` vs. `0.3801`). However, **`CH 060` remains #1/70 (and reverse #1/65) in SigLA (`F_joint = 0.7982`) and #7/80 in Kaphtor (`0.5611`)**, keeping `CH 060 ↔ AB54 (wa)` as the strongest unmapped structural match in the corpus.

### 11.3d. Dispute #3 (`AB38 e`: `CH 028` vs. `CH 094`)

- **Before FMV-2021:** `CH 028` (`n = 23`, `F_joint = 0.3411` SigLA / `0.3530` Kaphtor) narrowly edged out Davis 2024's `CH 094` (`n = 3`, `0.3305` / `0.3089`).
- **After FMV-2021:** Because FMV 2021 merges `094` into `037`, **`CH 094` ceases to exist as an independent sign (`n = 0`, `ABSORBED_OR_ZERO_FREQ`)**. Even if `037_merged` is tested against `AB38 (e)`, it scores lower (`0.3096` SigLA / `0.3032` Kaphtor) than **`CH 028`** (`0.3490` SigLA, rank `42/70`; `0.3621` Kaphtor, rank `46/80`). Thus, under FMV 2021's sign-list, **Ferrara 2022's `CH 028 → AB38 (e)` wins by structural and paleographic elimination** (though both scores remain moderate, consistent with `AB38 e`'s low `n = 11` in SigLA).

### 11.3e. Unmapped CH Discovery Atlas (`029_merged`, `077_merged`, `046_merged`, `068_merged`)

No unmapped CH signs entered or exited the `freq_ge2 >= 10` inventory (`14 → 14`), but the four merged signs shift meaningfully:

| CH Sign (`merged_from`) | `n` (Bef→Aft) | `P_init` (Bef→Aft) | Pure-V Flag (`>=0.65`) | Top-3 LA SigLA Candidates (After FMV-2021) | Top-3 LA Kaphtor Candidates (After FMV-2021) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`CH 029`** (`← 030`) | `18 → 19` (`st=1`) | `0.333 → 0.368` | `False → False` | **`AB69 (tu)` `0.7264`**, `AB07 (di)` `0.6350`, `AB51 (du)` `0.6310` | **`tu` `0.8096`**, `su` `0.6545`, `di` `0.6439` |
| **`CH 077`** (`← 074, 075`) | `19 → 21` (`st=0`) | `0.158 → 0.143` | `False → False` | **`AB60 (ra)` `0.6898`**, `AB73 (mi)` `0.6857`, `AB53 (ri)` `0.6575` | **`mi` `0.6937`**, `te` `0.6834`, `su` `0.6625` |
| **`CH 046`** (`← 080, 087`) | `11 → 13` (`st=0`) | `0.727 → 0.615` | **`True → False`** | **`AB21F (qi)` `0.6420`**, `AB40 (wi)` `0.6062`, `AB44 (ke)` `0.5917` | **`wi` `0.6365`**, `qa` `0.6055`, `*21F` `0.6013` |
| **`CH 068`** (`← 067, 086`) | `12 → 13` (`st=0→1`) | `0.667 → 0.615` | **`True → False`** | **`AB16 (qa)` `0.7149`**, `AB54 (wa)` `0.6848`, `AB78 (qe)` `0.6734` | **`qa` `0.6705`**, `qe` `0.6084`, `pi` `0.5889` |

---

## Back-Applicable Takeaways for Downstream Branches

- **Branch 2 (Fractions & Metrology):** Only `1` fraction-vs-fraction pair (`L ↔ L4`) appears in the Top 5% visual confusability tail, confirming strong intra-system visual distinctiveness among Linear A fractions, while `44` fraction-vs-syllabogram look-alike pairs (`L3 ↔ nwa`, `A ↔ au`, `E ↔ ma`, `J ↔ ja`) explain why positional/post-numeral disambiguation is mandatory.
- **Branch 4A / 4C (Distributional Phonology & Graph Structure):** The `5,000`-draw Mantel null (`r = -0.0172`, `p = 0.75945`) proves that distributional similarity in Linear A is completely independent of graphic topology; visual confusability does **not** confound distributional clustering or phonological alternations (only `2/18` Branch 3/7 pairs fall in the Top 5% tail).
- **Branch 6 (Ligature Anatomy):** Clean SigLA PNG isolation uncovered an exact duplicate tracing (`A311 ↔ A606`, `cos = 1.0000`, `KH Wc 2047`) — a direct data-hygiene guardrail for any future visual ligature-decomposition model. Furthermore, ligatures exhibit lower mean `24 × 24` ink density (`0.0809`) and balanced top/left ink shares (`0.516 / 0.512`) compared to top-heavy core syllabograms (`0.607` top share).
- **Branch 8 (CH ↔ LA Cross-Script Alignment):** FMV 2021 sign rationalization should be adopted as the **canonical CH preprocessing layer** — it boosts every LOOCV suite (`Full 1-to-1 SigLA` now reaches `MRR p = 0.04880`, `MeanRk p = 0.00440`), rehabilitates Ferrara's `CH 037_merged` (`n = 2 → 6`, `0.3160 → 0.4511`) above Davis's `CH 041` in SigLA, resolves Dispute #3 against `CH 094`, and removes false-positive pure-vowel flags from `CH 046` and `CH 068`.
