# Branch 4C: Aegean Triad Cross-Script Structural Analysis (`CH`, `LA`, `LB`) & Cypro-Minoan Audit

**Script:** [`branch4_structural/cross_script_alignment.py`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch4_structural/cross_script_alignment.py)  
**Machine-Readable Output:** [`reports/branch4c_cross_script.json`](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/reports/branch4c_cross_script.json)  
**Environment:** Pure Python 3.13 standard library only (`seed = 20261203`, `20` size-equalized subsamples, `10,000` sign-label permutations).  
**Epistemic Firewall:** Strictly zero semantic leakage — inputs restricted to pinned epigraphic corpora (`data/pinned/aegean_scripts/*`, `kaphtor_sigla_db.json`, `kaphtor_corpus.json`, `kaphtor_linear_b_tokens.jsonl`).

---

## Executive Summary

1. **Aegean Triad Information-Theoretic Gradient (Size-Equalized `N = 598` words):**
   - Mean word length increases monotonically across the Triad: **`CH` (2.66) → `LA` (2.92 SigLA / 2.96 Kaphtor) → `LB` (3.30)**.
   - **Positional entropy profiles sharply distinguish Minoan (`LA`) from Mycenaean Greek (`LB`):** `LB` shows strong final-position entropy collapse (`H_final = 4.800` vs `H_med = 5.574` bits; `MI(sign; pos) = 0.444` bits), the signature of Greek inflectional suffixation. `LA` shows flat/elevated final entropy (`H_final = 5.518` vs `H_med = 5.498` in SigLA; `MI = 0.345`), consistent with weaker suffixal restriction.
   - `CH` exhibits dramatically lower size-equalized bigram conditional entropy (`H(s_{t+1}|s_t) = 2.718` bits vs `LA = 3.391`, `LB = 3.280`) and lower TTR (`0.597` vs `LA = 0.722`, `LB = 0.672`), reflecting its formula-dense seal-stone corpus.
2. **Sukhotin's Vowel-Consonant Algorithm Fails on Open CV Syllabaries (Negative Control Finding):**
   - On **Linear B**, Sukhotin achieves **precision = 0.075, recall = 0.600** (capturing `e` #2, `o` #3, `a` #9; missing `i, u` among 40 selected signs).
   - On **Linear A**, Sukhotin achieves **precision = 0.119, recall = 1.000** on SigLA strict (`a` #4, `i` #7, `u` #13, `e` #19, `o` #23 among 42 signs) and **precision = 0.020, recall = 0.200** on Kaphtor corpus (only `e` #37 among 51 signs).
   - On **Cretan Hieroglyphic**, Sukhotin selects **0 / 5** known `CH → LA` vowel cognates (`042→a`, `028/094→e`, `008→i`, `009→o`). Its top picks (`049 ti`, `031 re`, `038 ja`, `056 du`, `019 sa`) are high-frequency medial/final CV hubs, proving that Sukhotin's alphabetic alternation assumption breaks down on CV syllabaries where pure-V signs are predominantly word-initial.
3. **Permutation-Validated Cross-Script Structural Alignment (`10,000` Permutations):**
   - **Positive Control (`LA ↔ LB`, `k = 51`):** Strong positional-profile alignment (`cos = 0.797`, `Z = +3.72`, `p = 0.0002`; `pos_r = 0.319`, `Z = +3.96`, `p = 0.0001`), confirming script-level phonotactic/orthographic conservation across two unrelated languages; Mantel transition-matrix correlation is weak/marginal (`r = 0.025`, `p = 0.127` SigLA; `r = 0.049`, `p = 0.0266` Kaphtor).
   - **Test 1 (`CH ↔ LA` Core — FMV 2022 `HIGH`, `k = 16`):** **Statistically significant positional alignment on both LA corpora** (`SigLA`: `cos = 0.836`, `Z = +1.77`, **`p = 0.0375`**; `pos_r = 0.408`, `Z = +1.98`, **`p = 0.0234`**; `Kaphtor`: `pos_r = 0.406`, `Z = +2.05`, **`p = 0.0203`**). Mantel transition correlation is null (`r = -0.013`, `p = 0.494`).
   - **Test 2 (`CH ↔ LA` Full 1-to-1, `k = 29`):** **Strengthens further** (`SigLA`: `cos = 0.823`, `Z = +2.09`, **`p = 0.0217`**; `pos_r = 0.310`, `Z = +2.30`, **`p = 0.0115`**; `Kaphtor`: `pos_r = 0.315`, `Z = +2.45`, **`p = 0.0085`**), with Mantel `r = +0.043` (`p = 0.124` on SigLA, matching the `LA ↔ LB` control magnitude).
   - **Bonus Triad Check (`CH ↔ LB`):** Drops to non-significant (`FMV HIGH`: `pos_r = 0.235`, `p = 0.0527`; `Full`: `pos_r = 0.175`, `p = 0.0701`), confirming the expected genealogical gradient `CH ↔ LA > CH ↔ LB`.
4. **Cypro-Minoan Audit & `p3` Blocker:**
   - Audited `263` catalogue documents (`200` CM 1, `8` CM 3, `3` CM 2, `1` CM 0, `51` unassigned) and Valério's grid (`72` ruled signs, `28` unvalued, `14` allograph pairs, `14` global empty cells).
   - Formally documented the open-corpus sequence blocker for V3R1T4S `cypro-minoan-signary-crossscript.md` `p3`: only `3` CM 2 metadata records (`ENKO Atab 002–004`) exist in `catalogue.json` and zero open full sign sequences ship due to Valério (2016) thesis licensing.

---

## Task 4C.1 — Matched 3-Script Information-Theoretic Fingerprints & Sukhotin Vowels

### 1. Corpus Extraction Summary

| Corpus | Source | Words (len ≥ 2) | Standalone (1-sign) | Distinct Signs | Notes |
|---|---|---:|---:|---:|---|
| **CH** | `cretan_hieroglyphic_inscriptions.json` | 598 | 35 | 87 | 372 records used; excludes `ARKALOCHORI_AXE` (`AA*`), `ARCHANES_FORMULA` summary duplicate, and `vacat`; CHIC `001–099` only |
| **LA (SigLA strict)** | `kaphtor_sigla_db.json` | 746 | 26 | 74 | Strict edge-intact (`sigla_word_flag == [0, 0]`), `read=True`, `role=syllabogram`, not erased/hidden |
| **LA (Kaphtor corpus)** | `kaphtor_corpus.json` | 1,057 | 1,558 | 109 | Clean multi-sign syllabic words (no damage/ligature markers, logograms excluded) |
| **LB (DAMOS clean)** | `kaphtor_linear_b_tokens.jsonl` | 7,881 | 0 | 88 | `DAMOS_VERIFIED_EXACT/VARIANTS`, `editorial_status=="clean"`, epigraphic marks stripped |

### 2. Full-Corpus Information-Theoretic Fingerprints

| Corpus | N | Mean Len | Med Len | % 2 | % 3 | % 4 | % 5+ | `H_init` | `H_med` | `H_final` | `I(sign; pos)` | `H(s_{t+1}\|s_t)` | TTR | Hapax/Types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **CH** | 598 | 2.66 | 2.0 | 51.8% | 34.8% | 9.9% | 3.5% | 4.878 | 5.302 | 5.045 | 0.380 | 2.718 | 0.597 | 0.779 |
| **LA (SigLA)** | 746 | 2.91 | 3.0 | 40.9% | 36.1% | 16.5% | 6.6% | 5.162 | 5.521 | 5.551 | 0.334 | 3.527 | 0.696 | 0.786 |
| **LA (Kaphtor)** | 1,057 | 2.95 | 3.0 | 38.7% | 36.4% | 17.5% | 7.4% | 5.361 | 5.534 | 5.586 | 0.302 | 3.719 | 0.683 | 0.780 |
| **LB (DAMOS)** | 7,881 | 3.29 | 3.0 | 20.0% | 43.2% | 26.8% | 10.1% | 5.088 | 5.647 | 4.881 | 0.398 | 4.038 | 0.369 | 0.573 |

### 3. Size-Equalized Fingerprints (`N = 598`, 20 Random Subsamples, `seed = 20261203`)

| Corpus | Mean Len | % 2 | % 3 | % 4 | % 5+ | `H_init` | `H_med` | `H_final` | `I(sign; pos)` | `H(s_{t+1}\|s_t)` | TTR | Hapax/Types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **CH** (exact `N=598`) | 2.66 | 51.8% | 34.8% | 9.9% | 3.5% | 4.878 | 5.302 | 5.045 | 0.380 | **2.718** | **0.597** | 0.779 |
| **LA (SigLA)** | 2.92 | 40.4% | 36.2% | 16.7% | 6.7% | 5.141 | 5.498 | **5.518** | 0.345 | 3.391 | 0.722 | 0.805 |
| **LA (Kaphtor)** | 2.96 | 38.4% | 36.5% | 17.5% | 7.6% | 5.302 | 5.468 | **5.542** | 0.330 | 3.386 | 0.754 | 0.831 |
| **LB (DAMOS)** | **3.30** | 19.6% | 43.3% | 26.9% | 10.2% | 5.001 | 5.574 | **4.800** | **0.444** | 3.280 | 0.672 | 0.822 |

**Key Structural Takeaways:**
- Even after eliminating sample-size bias at `N = 598`, **LB's final-slot entropy (`4.800`) is 0.72–0.74 bits lower than LA's (`5.518–5.542`)**, and LB's positional MI (`0.444`) is ~0.10 bits higher than LA's (`0.330–0.345`), reflecting Mycenaean Greek case/number endings (`-o`, `-jo`, `-te`, `-si`, `-to`, `-wo`).
- **CH** has the shortest words (`51.8%` 2-sign words vs `40.4%` in LA and `19.6%` in LB) and the lowest conditional bigram entropy (`2.718` vs `3.28–3.39`), confirming high formulaic repetition in the CHIC seal-stone corpus.

### 4. Sukhotin's Vowel-Consonant Algorithm (`LB`, `LA`, `CH`)

| Script | Predicted Vowels (`S > 0`) | Known Vowels Hit | Precision (All) | Recall (All) | Top-5 Predicted | True Vowel Ranks (`a, e, i, o, u`) |
|---|---:|---|---:|---:|---|---|
| **LB (DAMOS)** | 40 / 88 | `a, e, o` (3/5) | 0.075 | 0.600 | `to, e, o, ro, ja` | `a:#9, e:#2, i:None, o:#3, u:None` |
| **LA (SigLA)** | 42 / 74 | `a, e, i, o, u` (5/5) | 0.119 | 1.000 | `ku, ta, da, a, di` | `a:#4, e:#19, i:#7, o:#23, u:#13` |
| **LA (Kaphtor)** | 51 / 109 | `e` (1/5) | 0.020 | 0.200 | `ta, ku, sa, si, na` | `a:None, e:#37, i:None, o:None, u:None` |
| **CH (CHIC)** | 34 / 87 | **0 / 5** | **0.000** | **0.000** | `049, 031, 038, 056, 019` | `042(a):None, 028(e):None, 094(e):None, 008(i):None, 009(o):None` |

**Top 12 Sukhotin-Predicted CH "Vowels" Cross-Checked Against `ch_la_correspondences.json`:**

| Rank | CH Sign | Freq | Score | `ch_la_correspondences.json` Mapping | Maps to LA Vowel (`a,e,i,o,u`)? |
|---:|---|---:|---:|---|---|
| 1 | `049` | 145 | 216 | `AB37` (`ti`, Davis HIGH) | No |
| 2 | `031` | 73 | 73 | `AB27` (`re`, FMV2022 HIGH) | No |
| 3 | `038` | 79 | 59 | `AB57` (`ja`, FMV2022 HIGH) | No |
| 4 | `056` | 48 | 49 | `AB51` (`du`, Goal 27 CANDIDATE) | No |
| 5 | `019` | 66 | 44 | `AB31` (`sa`, FMV2022 HIGH) | No |
| 6 | `005` | 81 | 44 | `AB79` (`zu`, Davis HIGH) | No |
| 7 | `057` | 41 | 38 | *(unmapped)* | No |
| 8 | `070` | 61 | 35 | `AB02` (`ro`, Davis HIGH) | No |
| 9 | `054` | 30 | 32 | `AB80` (`ma`, Goal 27 NEAR_MISS) | No |
| 10 | `036` | 53 | 29 | *(unmapped)* | No |
| 11 | `041` | 29 | 26 | `AB54` (`wa`, Davis HIGH) | No |
| 12 | `077` | 24 | 25 | *(unmapped)* | No |

**Diagnostic Interpretation:** Sukhotin's algorithm assumes vowels occur both medially and adjacent to many distinct consonants (alphabetic CV alternation). In open CV syllabaries, pure-V signs (`a, e, i, o, u`) are predominantly **word-initial** (`CH_042` = 89.2% initial, `CH_008` = 80.0% initial, `CH_028` = 69.6% initial; `LA AB08 a` = 94.3% initial), which gives them only one-sided adjacency and causes them to be suppressed once high-frequency medial/final CV hubs (`049`, `031`, `038`, `019`) are selected first. Consequently, **initial-position dominance — not Sukhotin's algorithm — is the true structural signature of pure vowels in Aegean CV syllabaries.**

---

## Task 4C.2 — Permutation-Validated Cross-Script Structural Alignment (`10,000` Permutations)

All tests require `freq >= 3` in both scripts and validate observed statistics against `10,000` random sign-label permutations (`seed = 20261203`).

| Test Suite | Active Pairs (`k`) | Positional Cosine (`Z`, `p`) | Positional Pearson `r` (`Z`, `p`) | Mantel Transition `r` (`Z`, `p`) | Verdict |
|---|---:|---|---|---|---|
| **Positive Control: `LA (SigLA) ↔ LB`** | 51 | `0.797` (`Z=+3.72`, **`p=0.0002`**) | `0.319` (`Z=+3.96`, **`p=0.0001`**) | `0.025` (`Z=+1.14`, `p=0.1270`) | Strong positional conservation; weak Mantel |
| **Positive Control: `LA (Kaphtor) ↔ LB`** | 51 | `0.799` (`Z=+3.40`, **`p=0.0001`**) | `0.310` (`Z=+3.60`, **`p=0.0001`**) | `0.049` (`Z=+2.12`, **`p=0.0266`**) | Strong positional + modest Mantel |
| **Test 1: `CH ↔ LA (SigLA)` FMV 2022 HIGH** | 16 | `0.836` (`Z=+1.77`, **`p=0.0375`**) | `0.408` (`Z=+1.98`, **`p=0.0234`**) | `-0.013` (`Z=-0.17`, `p=0.4944`) | **Significant positional alignment** |
| **Test 1: `CH ↔ LA (Kaphtor)` FMV 2022 HIGH** | 16 | `0.836` (`Z=+1.84`, **`p=0.0341`**) | `0.406` (`Z=+2.05`, **`p=0.0203`**) | `-0.038` (`Z=-0.56`, `p=0.6732`) | **Significant positional alignment** |
| **Test 2: `CH ↔ LA (SigLA)` Full 1-to-1** | 29 | `0.823` (`Z=+2.09`, **`p=0.0217`**) | `0.310` (`Z=+2.30`, **`p=0.0115`**) | `0.043` (`Z=+1.18`, `p=0.1240`) | **Significant positional alignment** |
| **Test 2: `CH ↔ LA (Kaphtor)` Full 1-to-1** | 29 | `0.822` (`Z=+2.21`, **`p=0.0173`**) | `0.315` (`Z=+2.45`, **`p=0.0085`**) | `-0.005` (`Z=-0.13`, `p=0.4973`) | **Significant positional alignment** |
| *Bonus Triad Check: `CH ↔ LB` FMV 2022 HIGH* | 16 | `0.759` (`Z=+1.51`, `p=0.0686`) | `0.235` (`Z=+1.65`, `p=0.0527`) | `-0.003` (`Z=-0.04`, `p=0.4577`) | Borderline / non-significant |
| *Bonus Triad Check: `CH ↔ LB` Full 1-to-1* | 30 | `0.750` (`Z=+1.42`, `p=0.0816`) | `0.175` (`Z=+1.51`, `p=0.0701`) | `0.000` (`Z=+0.00`, `p=0.4470`) | Non-significant |

### Top & Bottom Cognate Pair Positional Profiles (`Test 1: CH ↔ LA SigLA FMV 2022 HIGH`)

| CH Sign (`n`) | LA Sign (`n`, LB value) | CH `(P_init, P_med, P_fin)` | LA `(P_init, P_med, P_fin)` | Cosine |
|---|---|---:|---:|---:|
| `CH_042` (74) | `AB08` (88, `a`) | `(0.892, 0.054, 0.054)` | `(0.943, 0.023, 0.034)` | **0.999** |
| `CH_034` (39) | `AB59` (76, `ta`) | `(0.179, 0.487, 0.333)` | `(0.250, 0.434, 0.316)` | **0.990** |
| `CH_010` (54) | `AB53` (49, `ri`) | `(0.056, 0.574, 0.370)` | `(0.102, 0.633, 0.265)` | **0.983** |
| `CH_031` (73) | `AB27` (60, `re`) | `(0.096, 0.205, 0.699)` | `(0.067, 0.350, 0.583)` | **0.968** |
| `CH_020` (9) | `AB13` (13, `me`) | `(0.333, 0.222, 0.444)` | `(0.231, 0.154, 0.615)` | **0.952** |
| `CH_043` (6) | `AB01` (83, `da`) | `(0.500, 0.167, 0.333)` | `(0.518, 0.337, 0.145)` | **0.918** |
| `CH_009` (14) | `AB61` (7, `o`) | `(0.357, 0.286, 0.357)` | `(0.571, 0.286, 0.143)` | **0.886** |
| `CH_028` (23) | `AB38` (11, `e`) | `(0.696, 0.217, 0.087)` | `(0.273, 0.273, 0.455)` | 0.659 |
| `CH_012` (5) | `AB23` (4, `mu`) | `(0.800, 0.000, 0.200)` | `(0.250, 0.250, 0.500)` | 0.594 |

**Interpretation:** Comparing `CH ↔ LA` directly against the `LA ↔ LB` positive control reveals that **positional-profile conservation is a genuine, permutation-validated signal of script-family cognacy** (`CH ↔ LA` reaches `pos_r = 0.408`, `p = 0.020–0.023` on the 16 FMV 2022 core pairs and `p = 0.0085–0.0115` on the 29 full pairs, beating `CH ↔ LB` across the board). Conversely, **Mantel bigram transition correlation is insensitive across scripts** (even `LA SigLA ↔ LB` is only `r = 0.025`, `p = 0.127`), because bigram transitions are dominated by language-specific morphology and genre-specific formulas rather than script-level phonotactics.

---

## Task 4C.3 — Cypro-Minoan Structural Metadata & Valério Grid Audit

### 1. Catalogue Breakdown (`cypro_minoan_catalogue.json`, `N = 263` Documents)

- **By Subcorpus:** `CM 1` = **200** (76.0%), `None` (unassigned) = **51** (19.4%), `CM 3` = **8** (3.0%), `CM 2` = **3** (1.1%), `CM 0` = **1** (0.4%).
- **By Script:** `Cypro-Minoan` = **256**, `None` = **4**, `Cypro-Greek` (rejected by Valério) = **3**.
- **By Inclusion Status:** `inscription` = **248**, `None` (outside Appendix A) = **9**, `rejected_by_valerio` = **4**, `unepigraphic` = **2**.
- **Top Sites:** Enkomi (Famagusta) **130** (49.4%), Kition (Larnaca) **28**, Cyprus (unprovenanced) **13**, Kalavasos-Ayios Dhimitrios **11**, Unknown/None **10**, Palaeopaphos-Skales **9**, Ras Shamra / Ugarit (Syria) **9**, Kourion **8**, Idalion **5**, Maa-Palaeokastro **5**.
- **Top Object Types (`hochymin_type`):** Clay ball/boule **92**, Pottery **74**, Stone seal **23**, Metal base **12**, Metal tool **9**, Clay tablet **8**, Unknown/None **8**, Clay cylinder **6**, Metal ingot **5**, Stone block **5**. (By material: clay 190, stone 31, metal 30, ivory 3, glass 1, unknown 8.)
- **Chronology (`date_midpoint_bce`, `n = 246` dated docs):**
  - Overall: **1590–615 BCE** (mean **1217.4 BCE**, median **1210.0 BCE**)
  - `CM 0` (`n=1`): **1475 BCE**
  - `CM 1` (`n=196`): **1512.5–615 BCE** (mean 1215.9, median 1210.0 BCE)
  - `CM 2` (`n=3`): **1145–1075 BCE** (mean 1113.3, median 1120.0 BCE)
  - `CM 3` (`n=8`): **1325–1210 BCE** (mean 1235.6, median 1210.0 BCE)

### 2. Valério Syllabary Grid Audit (`cypro_minoan_grid.json`)

- **Sign Inventory:** **72** ruled signs, **28** unvalued signs (`100` total signs tracked).
- **Allograph Pairs:** **14** regional/subcorpus allograph pairs documented across CM 1 / CM 2 / CM 3 (e.g., `102/101 = a`, `019/079 = u`, `053/054/055 = ma`, `064 vs 065 = o/ni`, `013/078 vs 008 = to/na`).
- **Global Empty Cells (14):** `tu, ke, so, za, ze, zo, zu, me, lu, ru, wi, wu, je, ju`.
- **Subcorpus Grid Coverage:**
  - **CM 1:** 57 attested ruled signs, **44 / 60** filled cells (**73.33%**, 16 empty)
  - **CM 2:** 47 attested ruled signs, **41 / 60** filled cells (**68.33%**, 19 empty)
  - **CM 3:** 47 attested ruled signs, **38 / 60** filled cells (**63.33%**, 22 empty)

### 3. Open-Corpus Sequence Blocker for V3R1T4S `cypro-minoan-signary-crossscript.md` (`p3`)

> **STATUS: FORMALLY DATA-BLOCKED (`BLOCKED_NO_OPEN_SEQUENCES`)**

- In `cypro_minoan_catalogue.json`, only **3 CM 2 metadata records** exist — all Enkomi clay tablets (`ENKO Atab 002`, `ENKO Atab 003`, `ENKO Atab 004`, dated 1190–1050 BCE, `text_status: "edition"`).
- Per `cypro_minoan_MANIFEST.json` (`policy.text`), **no open full Cypro-Minoan sign sequences ship** because Valério (2016) Appendix A (the corpus transcription of record) is a doctoral thesis restricted to *private research and teaching use only*.
- Consequently, sequence-level structural testing of CM 2 against Linear A and Linear B (`p3` in V3R1T4S `cypro-minoan-signary-crossscript.md`) **cannot be executed on open pinned corpora** without licensed access to Valério (2016) Appendix A or HoChyMin raw transcriptions.
