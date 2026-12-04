# V3R1T4S Linear A Research Dossier — Part 2 (Branches 5–13) & Back-Applicability Addendum

> **Companion to Part 1 (`V3R1T4S_LINEAR_A_TECHNICAL_DOSSIER.md`, Branches 1–4).**
> Built for dual ingestion by **(a) AI research agents** (machine-readable JSON provenance, null-calibration protocols, trap updates, and reproduction commands) and **(b) Aegean linguists & epigraphers using AI** (room-level Minoan bureaucracy, `SigLA A5xx/A6xx` ligature decoding, GORILA Vol. 1 visual autopsies, FMV-2021 sign-merger `CH ↔ LA` alignment, roundel metrology & `KI-RO` quotas, Kober 2×2 paradigms, and deep votive/`CH Archanes` grammar).

---

## 0. Machine-Readable Provenance & Back-Applicability Ledger

```json
{
  "schema_version": "2.1.0",
  "date_utc": "2026-12-04",
  "project": "V3R1T4S Linear A Research — Part 2 (Branches 5–13)",
  "issue_url": "https://github.com/elder-plinius/V3R1T4S/issues/373",
  "environment": {
    "branches_5_6_8_9_10_11_12_13": "Pure Python 3.13 standard library (+ Windows System.Drawing.Bitmap for PNG pixel grids in Branch 11)",
    "branch_7": "Read-only import of vendored plasma-ai/kaphtor v1.3.2 morphology_i.py (zero edits to vendor_kaphtor)",
    "deterministic_seed": 20261203
  },
  "epistemic_firewall": {
    "zero_semantic_leakage": true,
    "excluded_files": [
      "plasma-ai/kaphtor: data/linear-a/lexicon.json",
      "plasma-ai/kaphtor: data/linear-a/translations.json",
      "plasma-ai/kaphtor: data/linear-a/onomasticon.json",
      "Any CH or CM lexicons/translations"
    ]
  },
  "pinned_upstream_snapshots": {
    "Navarre-AI/linear-a": "f787aebaefc328be5ae04bc4f53a538a5e7530b4",
    "mwenge/lineara.xyz": "9c81beba669a4ffec3f5b29d4e7748d02c060eff",
    "plasma-ai/kaphtor": "4bab6316c2955a9bab967d970425eaf7aa7e5aa0"
  },
  "back_applicability_updates_to_part1": {
    "branch_3_kaphtor_test_i_omission": "CLOSED — Branch 7 proves 50%-80% false-positive rate on zero-morphology LA-frequency synthetic gibberish, 60% Latin / 30% Greek isolate FP, and 1/5 (p_M=0.0845) failure on same-site edge-intact LA pairs. All 6 audited Kaphtor channels now fail fair calibration.",
    "branch_2_kuro_unlogged_diffs": "REVISED 2 -> 1 — Branch 9 caught that SigLA HT 123b pos 20 already encodes A709 with variant='2' (A709-2 = L2). HT 123+124a Line 3-4 (*308 row 2: GORILA/SigLA '8 E' vs lineara.xyz/Navarre '8 JE') is the single verified unlogged discrepancy; 13/45 baseline closures unchanged.",
    "branch_4a_cms_seal_atlas": "DECODED — Branch 6.1 exact Unicode crosswalk decodes A606 = *301+*311 (cow/calf x8), A568 = VIR+KA (2 goat heads x4), A645 = *337+*188 (lion scratching x2), A624 = CYP+D (archer x1).",
    "branch_8_ch_la_preprocessing": "UPGRADED — Branch 11.3 proves FMV-2021 sign mergers (23 rules) improve all 4 CH<->LA LOOCV suites monotonically (Full 1-to-1 SigLA MRR p: 0.0673 -> 0.0488, MeanRk p: 0.0053 -> 0.0044), rehabilitate CH 037, eliminate CH 094, and prune false pure-V flags on CH 046 & 068.",
    "issue_373_visual_bug": "PROVED AT CORPUS SCALE — Branch 11.1 census of all 3,530 plates / 16,671 boxes in lineara_imagemaps.js proves 70.28% of boxes overlap a neighbor (84.58% of multi-box plates), vs 101/101 clean sigla.phis.me per-sign PNGs (0.0% overlap).",
    "branch_12_metrology_and_roundels": "NEW — Deduplicated 132 SigLA roundels to 115 physical discs; confirms Hallager Receipt Law (circumference r=0.8073, p=0.0002), Minoan GRA:NI ~2:1 ratio (1.91:1 vs Mycenaean 1:1), and KI-RO quinary quota snapping (4/5 multiples of 5, p=0.0068).",
    "branch_13_votive_and_archanes": "NEW — Core_Libation_45 holds 100% of LA's S2-surviving morphology (MDL Z_S2=+3.67, p=0.0050); East-vs-Central Crete sanctuary dialect split (OR=37.33, p=0.00081); A- clause-initial vs JA- clause-medial (p=0.00255, Admin control p=1.0); CH Archanes -> fused KN_S_4_4_001 -> LA S3 bridge (p=8.69e-12)."
  }
}
```

---

## 1. Branch 5 — The Minoan Administrative Network (`branch5_admin_network/admin_network.py`)

### 1.1 Scribe ↔ CMS Seal ↔ Incised Token Coupling (`305` sealed docs, `146` with scribe, `145` with readable token)
- **Coupling strength (`5,000`-draw `(site, support)`-stratified permutations):**
  - `NMI(Scribe; CMS) = 0.7714` (null `0.6284 ± 0.0096`, **`Z = +14.85`, `p = 0.0002`**).
  - Within-scribe same-CMS match: **`71.22%`** (`205` pairs) vs. **`19.37%`** between different scribes in the same `(site, support)` stratum (**`3.68×` lift**, `Z = +14.88, p = 0.0002`).
- **Sphragistic cardinality (NOT 1-to-1):**
  - **Poly-seal scribes:** `14 / 38` multi-doc scribes (**`36.84%`**) stamp with `>= 2` distinct CMS seals (led by `HT Wa Scribe 84` [3 seals / 8 docs], `KH Wc Scribe 59` [3 seals / 3 docs]).
  - **Multi-scribe CMS bureaus:** `14 / 24` multi-doc CMS seals (**`58.33%`**) are countermarked by `>= 2` distinct scribes — led by **`CMS II,6 no. 11`** (*man in kilt and man in robe walking left*, `44` total docs / `34` attributed) countermarked by **`14` distinct scribes**, followed by `CMS II,6 no. 110` (`7` scribes) and `CMS II,6 no. 117` (`6` scribes).
- **Scribe vs. CMS conditional screening (`N = 145`, `H(Token) = 4.3841` bits):**
  - `H(Token | Scribe) = 0.3503` bits (`NMI = 0.8142, Z = +20.13, p = 0.0002`, within-scribe match `75.00%`) vs. `H(Token | CMS) = 1.5990` bits (`NMI = 0.6605, Z = +10.83, p = 0.0002`, within-CMS match `21.41%`).
  - `I(Token; Scribe | CMS) = 1.2790` bits (`Z = +13.90, p = 0.0002`), whereas `I(Token; CMS | Scribe) = 0.0303` bits (`Z = -0.99, p = 1.0000`) — noting the transparent paleographic caveat that single-sign nodule hand attributions rely partly on sign ductus.

### 1.2 Haghia Triada Room Specialization & Multi-Room Scribe Natural Experiment (`152` physical tablets)
- **Room specialization (`141` tablets across 4 major rooms: `Villa Magazine` 71, `Casa Room 7` 29, `Casa del Lebete` 30, `Casa Room 9` 11):**
  - Omnibus commodity/header segregation is **non-significant** (`NMI(Room; Primary Commodity) = 0.0877, Z = +0.17, p = 0.3977`; commodity `χ² = 18.15, p = 0.2270`; header `χ² = 11.58, p = 0.6175`), because all 4 rooms archive mixed agricultural ledgers.
  - **1 specific room–feature pair survives Benjamini-Hochberg FDR `q < 0.05`:** **`Casa Room 7` enrichment in `A-DU`** (`6/29 = 20.7%` vs. `1/112 = 0.9%`, **`OR = 28.96`, `p = 0.00029`, `q = 0.0162`**).
- **Multi-Room Scribe Natural Experiment (`79` scribe+room physical tablets, `12` multi-room scribes):**
  - **Individual scribe portfolio beats room findspot for commodities:** `Same-Scribe / Diff-Room` (`43` pairs: Jaccard **`0.2764`**, Cosine **`0.3603`**) significantly exceeds `Diff-Scribe / Same-Room` (`460` pairs: Jaccard **`0.1796`**, Cosine **`0.2635`**, Jaccard `Δ = +0.0968`, **`p = 0.0134`**; Cosine `p = 0.0650`), while `Diff-Scribe / Same-Room` sits slightly below `Diff-Scribe / Diff-Room` (`0.1978` / `0.2750`).
  - For **word inventories**, `Same-Scribe / Same-Room` (`Cosine = 0.0967`, `Jaccard = 0.0569`) spikes far above all other strata (`0.0272–0.0380`), showing vocabulary clusters specifically at the `(scribe × room)` transaction-batch level.
- **Cross-Support Bridge (`Portico 11` `857` nodules ↔ HT tablets):** Top multi-sign nodule words (`I-RA2` [8], `SI-KA` [6], `DA-KA` [5]) have **`0` occurrences across all HT tablets**, proving a strictly nodule-exclusive sealing register.

### 1.3 Physical Ergonomics (`634/802` parsed, `349` unique tablets) & Diachronic Evolution
- **Tablet size hierarchy (`5,000`-draw Mann-Whitney U):**
  - `KU-RO` totaling (`N = 28`, median **`41.87 cm²`**, portrait aspect **`1.361`**) > non-`KU-RO` (`17.00 cm²`, `r = +0.576, p = 0.0002`; aspect `1.041, p = 0.0020`) and > commodity-only (`21.14 cm²`, `p = 0.0002`).
  - `VIR` rosters (`N = 35`, median **`39.96 cm²`**) > non-`VIR` (`17.55 cm²`, `p = 0.0002`) and > commodity-only (`p = 0.0028`).
  - Multi-face (`a+b`, `N = 102`, median **`31.45 cm²`**) > single-face (`14.85 cm²`, `p = 0.0002`).
- **Diachronic shift (Protopalatial `MM II–III` `N = 91` → `LM IA` `N = 31` → `LM IB` `N = 1,383`):**
  - Fraction token rate is **stable** (`8.23% → 7.36%`, `p = 0.6141`).
  - **Ligature token rate drops sharply** (`15.64% → 8.93%`, **`p = 0.00131`**; N-matched `15.54% → 7.57%`).
  - **Tablet `KU-RO` totaling emerges in `LM IB`** (`0/61 = 0.00% → 33/370 = 8.92%`, **`p = 0.00818`**).
  - N-matched (`N = 31`, 20 draws) sign-inventory Jaccard follows a textbook chronological gradient: `LM IA vs. LM IB` (**`0.4176`**) > `Proto vs. LM IA` (**`0.3815`**) > `Proto vs. LM IB` (**`0.2843`**).

---

## 2. Branch 6 — Minoan Ligature Anatomy, Acrophony & Metrology (`branch6_ligatures/ligature_acrophony.py`)

### 2.1 4-Class Taxonomy (`464` occs, `229` docs, `130` canonical forms) & `SigLA A5xx/A6xx ↔ CMS Seal` Crosswalk

| Class | Occs | Share | Canonical Forms | Top Forms |
|---|---:|---:|---:|---|
| **Class 1** (Phonetic/Syllabogram-Modified Commodity) | 202 | 43.53% | 46 | `OLE+U` (22), `GRA+PA` (22), `OLE+KI` (21), `OLE+MI` (20), `OLE+DI` (12), `VIR+KA` (10) |
| **Class 2** (Fraction/Metrological-Modified Commodity) | 77 | 16.59% | 24 | `CYP+D` (23), `CYP+E` (14), `GRA+F` (4), `OLE+E` (4), `GRA+K+L` (3), `*418+L2` (3) |
| **Class 3** (Composite Sign+Sign Monogram/Compound) | 105 | 22.63% | 44 | `*86+*188` (11), `*301+*311` (10), `MA+RU` (8), `MI+JA+RU` (8), `SI+SE` (4), `VIR+*313b` (4) |
| **Class 4** (Damaged/Uncertain) | 80 | 17.24% | 16 | `VIR+[?]` (37), `HIDE+[?]` (10), `QA2+[?]+PU` (9), `QA2+[?]+RE` (6) |

- **Automated `SigLA A5xx/A6xx` Crosswalk:** **`124 / 162`** attested `A5xx/A6xx` codes decoded via exact Unicode glyph match (`12` linked directly to CMS seals), decoding our Branch 4A.2 CMS Seal Atlas hits: **`A606 = *301+*311`** (*cow licking calf* ×8), **`A568 = VIR+KA`** (*two facing goat heads* ×4), **`A645 = *337+*188`** (*lion scratching* ×2), **`A624 = CYP+D`** (*archer* ×1), **`A629 = *304+PA`** (*dog/archer* ×2), plus `A610 = OLE+U`, `A618 = OLE+KI`, `A622 = OLE+MI`, `A574 = GRA+PA`.

### 2.2 High-Power Acrophony Test (`10,000` perms, Monte Carlo Calibrated)
- **Transparency:** `kaphtor_linear_b_tokens.jsonl` ships `13,254` syllabic-only rows (`0` ideograms/ligatures), so calibration used `200`-trial planted-acrophony Monte Carlo on exact Linear A tablet geometry (**FPR `0.045–0.055` at `0%`**, **`87.5%` power at `15%`**, **`100.0%` power at `30%` & `50%`**) plus internal `initial` vs. `medial`/`final` positional controls.
- **Empirical Result (Clean Class 1, `n >= 2`):** **Clean null on corpus-wide tablet-local acrophony** — `same_tablet` `initial` hit `19/133` (`14.29%`): Null 1 (modifier perm) `1.651×` (`p = 0.1044`), Null 2 (stratified doc shuffle) `1.176×` (`p = 0.3081`), `window_pm3` `p = 0.1839`, edge-intact SigLA only `1.153×` (`p = 0.3804`). Rules out widespread same-tablet acrophonic glossing.

### 2.3 Metrology, `OLE` Bundles & Spatial Localization (`100%` qty parse, `501/501`)
- **Unexpected Metrological Discovery:** **Class 1 phonetic ligatures carry significantly FEWER attached fractions (`27.0%`, `43/159`) than Bare Core Commodities (`41.8%`, `69/165`, Fisher `p = 0.00708`)**, while Class 2 fraction ligatures (`CYP+D`, `CYP+E`) freely take fractions (`39.7%`, `p = 0.8805` vs. bare). Phonetic ligatures behave as **discrete whole-unit commodity grades/containers**.
- **Tight `OLE` bundles & localization:** `OLE+MI : OLE+U` (`n = 8`, `PMI = 6.246, p = 1.54e-15`), `OLE+KI : OLE+MI` & `OLE+KI : OLE+U` (`p = 7.64e-15`), `OLE+DI : OLE+MI` (`p = 3.06e-10`). Strong spatial localization: **`NMI(ligature; site) = 0.438` (`p = 0.0005`)** (`GRA+PA` Zakros `p = 2.06e-8`; `CYP+D`/`*301+*311` Khania `p <= 4.3e-4`) and **`NMI(ligature; HT room) = 0.3414` (`p = 0.0005`)** (`MA+RU` Corridor 9/Vestibule 26 `5/6, p = 1.69e-8`; `GRA+KU` Casa del Lebete `6/7, p = 1.30e-5`).

---

## 3. Branch 7 — Closing `kaphtor` v1.3.2 Test I (`omission` vs. `plene`) (`branch7_test_i_diagnostic/diagnose_test_i.py`)

### 3.1 Orthographic Autopsy & Fairness-Controlled Ablations
- **Greek mode-invariance bug:** `morphology_i.load_family_splits()` calls `lid.diodorus_docs(signs)` without `mode`, making Greek **100% byte-for-byte identical** across `omission` and `plene` (`40,540` train / `19,377` dev tokens, `max_diff = 0.0`), while Semitic's pure-vowel suffix mass collapses ~3× (`0.1126 → 0.0390`) and Latin flattens (`JSD_suf = 0.2967` bits).
- **Same-site vs. cross-site split (edge-intact SigLA, `omission`, 5 seeds, `n_perm = 2,000`):**
  - **Same-site pairs (`36 pre / 23 suf`):** Semitic **FAILS significance (`1/5` `p_M <= 0.05`, mean `p_M = 0.08446`, mean `M = +8.77`)** — sitting inside S3's zero-morphology null (`+9.93`).
  - **Cross-site pairs (`25 pre / 44 suf`):** Drive `~70%` of LA's margin (`M = +20.17`, `5/5`, mean `p_M = 0.00300`).
- **Pure-vowel removal & permutation geometry (Fairness Gold Standard):**
  - Stripping pure-vowel prefixes (`no_pure_vowel_pre`) leaves **Linear B → Greek `5/5` intact (`M = +429.00`)** while cutting edge-intact LA's margin by **57%** (`+28.94 → +12.34`).
  - Permuting vowels alongside consonants (`pure_vowel_plus_cons` / `full_cv_uniform`) **rescues Linear B Greek in `plene` (`2/5 → 5/5`) and lifts `omission` LB Greek (`Z_M: +2.00 → +3.92, p_M = 0.00050`)**, while weakening LA Semitic (`p_M: 0.0071 → 0.0161`).

### 3.2 LOFO Real-Language Isolate & Synthetic Zero-Morphology Stress Tests (`N <= 447`, `n_perm = 1,000`)

| Stress Test (`omission`) | Replicates | Semitic Wins | Semitic FP (`winner == semitic` & `p_M <= 0.05`) | Mean `M_sem` | Mean `p_M_sem` |
|---|---:|---:|---:|---:|---:|
| **LOFO Real Non-Semitic Isolates** (all 6 arms) | 60 | 16/60 (26.7%) | **`9/60` (`15.0%` — 3× nominal)** | — | — |
| └ Held-out **Latin** (`N = 447`) | 10 | 8/10 | **`6/10` (`60.0%` FP)** | — | — |
| └ Held-out **Greek** (`N = 447`) | 10 | 5/10 | **`3/10` (`30.0%` FP)** | — | — |
| **Synthetic S1** (LA Positional Unigram, 0 morph) | 20 | 12/20 | **`11/20` (`55.0%` FP)** | `+2.89` | `0.072` |
| **Synthetic S2** (LA Bigram Markov, 0 morph) | 20 | 10/20 | **`10/20` (`50.0%` FP)** | `+1.81` | `0.0342` |
| **Synthetic S3** (Branch 4B.3 Same-Slot Null, 0 Semitic) | 20 | 16/20 | **`16/20` (`80.0%` FP)** | `+9.93` | `0.0164` |

- **Back-Applicable Verdict for Branch 3 & Issue #373:** **All 6 audited `kaphtor` v1.3.2 channels (Tests D, J, K, and Test I in both `omission` and `plene`) now fail fair calibration.** Test I's consonant-series permutation tests only whether edge signs match Semitic's CV inventory better than shuffled consonants—a threshold cleared 50%–80% of the time by zero-morphology Linear A gibberish.

---

## 4. Branches 8 & 11.3 — `LA ↔ LB`-Calibrated Frozen-Weight `CH ↔ LA` LOOCV & FMV-2021 Mergers

- **Linear B–Calibrated Positive Control (`LA SigLA ↔ LB DAMOS`, `k = 51`, `10,000` perms):**
  - Positive-signal features: `F_entropy` (`MRR = 0.1839, Z = +4.471, p = 0.0003`), `F_pos` (`0.1398, Z = +2.493, p = 0.0138`), `F_anchor_nb` [PPMI] (`0.1330, Z = +2.029, p = 0.0369`); `F_len` excluded (`Z = +0.887, p = 0.181`).
  - `F_joint_equal`: **`MRR = 0.2176` (`Z = +6.011, p = 0.0001`, Top-1 `11.8%`, Top-5 `29.4%`)**; frozen calibrated weights (`0.2692 F_pos + 0.2319 F_anchor_nb + 0.4990 F_entropy`): **`MRR = 0.2037` (`Z = +5.415, p = 0.0001`)**.
- **Strict Frozen-Weight `CH ↔ LA` LOOCV (Zero Tuning) — Raw vs. FMV-2021-Merged (`23` `merged_from` rules):**

| `CH ↔ LA` Suite (`F_joint_calibrated`) | Raw Branch 8 (`k`) | Raw `MRR` (`p`) | Raw `MeanRk` (`p`) | FMV-2021 Merged (`k`) | Merged `MRR` (`p`) | Merged `MeanRk` (`p`) |
|---|---:|---:|---:|---:|---:|---:|
| **`Full 1-to-1` (`LA_SigLA`)** | 29 | `0.1942` (`0.0673`) | `11.17` (`0.0053`) | **30** | **`0.1961` (`0.0488`)** | **`11.27` (`0.0044`)** |
| **`FMV 2022 HIGH` (`LA_SigLA`)** | 16 | `0.2711` (`0.1519`) | `6.25` (`0.0230`) | **17** | `0.2775` (`0.1015`) | **`6.24` (`0.0140`)** |
| **`Full 1-to-1` (`LA_Kaphtor`)** | 29 | `0.1876` (`0.0866`) | `11.52` (`0.0097`) | **30** | `0.1916` (`0.0639`) | **`11.40` (`0.0061`)** |
| **`FMV 2022 HIGH` (`LA_Kaphtor`)** | 16 | `0.2179` (`0.4037`) | `7.31` (`0.1482`) | **17** | `0.2385` (`0.2442`) | `7.24` (`0.0666`) |

- **Archanes-formula convergence:** In `Full 1-to-1`, **3 of 4 Archanes signs + `031=re` land in Top 4**: `042 ↔ AB08(a)` #1, `031 ↔ AB27(re)` #1, `095 ↔ AB60(ra)` #1, `052 ↔ AB24(ne)` #4.
- **Disputes & Meta-Validation:**
  - `CH 007`: Davis `AB73 (mi)` (`Rank 16/70`, `F_pos = 0.932`) beats Ferrara `AB09 (se)` (`Rank 34/70`).
  - `AB54 (wa)`: Under FMV-2021 mergers, `CH 037_merged` (`n: 2 → 6`, SigLA `0.316 → 0.451`) overtakes Davis `CH 041` (`0.365`), while unmapped **`CH 060` (`0.798`, Rank #1)** remains the strongest structural candidate.
  - `AB38 (e)`: FMV-2021 absorbs `CH 094` into `037`, leaving Ferrara `CH 028` (`0.349–0.362`) ahead of `037_merged` (`0.303–0.310`), though both are weak because `LA AB38(e)` is unusually word-final (`0.455–0.500`).
  - **Goal 26 independent correlation (`n = 26`):** `r = +0.5053` (**`p = 0.0040`**), `Spearman rho = +0.4680` (**`p = 0.0084`**).
  - **Chronological continuity (Branch 5.3 bridge):** CH aligns closer to **Protopalatial LA (`MM II–III`)** than `LM IB` (`0.809 vs. 0.774`, `76.5%–78.5%` win rate over 200 size-equalized draws) and **Mallia/Phaistos > HT/ZA/KH** (`67.0%`). Support transfer is null (`all p >= 0.247`).
  - **Unmapped CH pure-V screening (post-FMV-2021):** Prunes false flags on `CH 046` & `068`, leaving **`CH 044`** (`n = 134, P_init = 0.888`) and **`CH 036`** (`n = 30, P_init = 0.800`) as the two clean high-frequency initial-dominant unmapped CH signs; `CH 029_merged ↔ AB69 (tu)` (`0.726–0.810`) and `CH 077_merged ↔ AB60 (ra)/AB73 (mi)` (`0.686–0.694`) remain top non-initial candidates.

---

## 5. Branch 9 — Physical GORILA Plate Autopsy (`HT 9a`, `HT 123+124a`, `HT 123+124b`)

- **`HT 9a` (GORILA Vol. 1, p. 18, `sp=54`):** 100% intact tablet, zero damage/erasures/unrecorded marks across both facsimile and photo. Confirms **`Δ = +3/4` (`31` vs. `31+JE`) is a genuine ancient Minoan scribal arithmetic error**.
- **`HT 123+124a` (GORILA Vol. 1, `sp=246`):** Line 3–4 right edge (`*308` col row 2) visibly shows **only a single `7`-shaped `E` (`𐝃`, `A704`)** touching the horizontal fracture under `8` with no visible `J` stroke — **supporting `SigLA` pos 16 (`8 E`)** over unbroken `8 JE` in `lineara.xyz`/`Navarre-AI`/`Kaphtor` (see `public_release/UPSTREAM_ERRATA_HT123_124a.md`). Central through-hole cuts `4 A[` and right break cuts `]25 H`; `13/45` closures unchanged.
- **`HT 123+124b` (GORILA Vol. 1, `sp=248`):** Visually confirms intact `J + L2` (`𐝆𐝉`) after `TU-PA-DI-DA` AND catches that `SigLA HT 123b` pos 20 **already encodes `A709` with `variant: '2'` (`sign_id: 'A709-2'`)** — revising Branch 2's genuine unlogged discrepancy count from **`2` down to `1`**.

---

## 6. Branch 10 — Null-Calibrated Unsupervised Morphological Segmentation (`branch10_morph_segmentation/morph_segmentation.py`)

Calibrated against `200` **S1 (Positional-Unigram)** and `200` **S2 (entropy-matched Bigram-Markov)** zero-morphology nulls:

| Corpus (`N` types) | Harris `H_pred(2)` (`Z_S2`) | Harris `FwdPeak%` (`Z_S2`) | 2-Part MDL `b/w` (`Z_S1` / `Z_S2`, `p_S2`) | Kober 2×2 Squares (`2+2`, `Z_S2`, `p_S2`) |
|---|---:|---:|---:|---:|
| **`LB_ctrl_N620`** *(Positive Control)* | `0.908` (**`+7.62`**) | `6.90%` (**`+4.06`**) | **`2.501`** (`+9.60` / **`+3.76`**, **`0.0050`**) | **`75`** (`20` `2+2`, **`+6.70`**, **`0.0050`**) |
| **`LB_ctrl_N447`** *(Positive Control)* | `0.718` (**`+6.34`**) | `6.17%` (**`+3.53`**) | **`1.568`** (`+5.80` / `+1.42`) | **`41`** (`10` `2+2`, **`+7.53`**, **`0.0050`**) |
| `LA_SigLA_All` (`519`) | `0.351` (`-0.24`) | `3.23%` (`+0.80`) | `1.895` (`+5.63` / `+0.83`, `0.2289`) | `14` (`1` `2+2`, `-1.77`, `0.9900`) |
| `LA_Kaphtor_Admin` (`578`) | `0.394` (`+0.83`) | — | `2.009` (`+6.42` / `+0.98`, `0.1642`) | `39` (`1` `2+2`, `+0.03`, `0.4428`) |
| **`LA_Kaphtor_Votive`** (`79`) | — | **`25.00%` (`+2.84`)** | **`1.715`** (`+8.63` / **`+1.88`**, **`0.0398`**) | **`1`** (`{a/ja} × {sa-sa-ra/sa-sa-ra-me}`, `Z_S1=+3.02`) |
| `CH` (`357`) | `0.212` (`-1.74`) | `2.79%` (`-0.13`) | `1.066` (`+2.03` / `-0.87`, `0.8109`) | `7` (`0` `2+2`, `-0.83`) |

- **Takeaway:** Administrative Linear A and Cretan Hieroglyphic collapse completely to **S2 bigram phonotactics** on Harris, 2-part MDL, and Kober 2×2 squares—explaining why Branches 1B, 3, and 7 found no productive inflectional paradigms in admin tablets—whereas **Votive/Libation Linear A** (`{a-/ja-} + sa-sa-ra + {∅/-me/-ma}`) is the sole LA register with S2-surviving morphology (`p_S2 = 0.0398`).

---

## 7. Branch 11.1–11.2 — Corpus-Scale `imagemaps.js` Census & Clean SigLA Paleography (`branch11_clean_paleography/clean_paleography.py`)

- **Corpus-scale proof of `lineara_imagemaps.js` overlap bug:** Across **`3,530` plates** (`16,671` boxes), **`1,075` plates (`84.58%` of the `1,271` multi-box plates)** contain overlapping boxes, and **`11,716 / 16,671` boxes (`70.28%`)** overlap at least one neighbor (`76.75%` on `Inscription.jpg`, `64.14%` on `Facsimile.jpg`, `13,345` overlapping pairs).
- **Clean alternative verified:** **`101 / 101`** `sigla.phis.me` per-sign PNGs downloaded (`64` core `AB`, `13` unmapped `A3xx`/`AB188`, `8` Branch 6 ligatures, `16` Branch 2 fractions) with **`0.0%` neighbor overlap** (`branch11_clean_paleography/SIGN_MANIFEST.json`).
- **Visual confusability & graphic arbitrariness (`101` signs / `5,050` pairs):**
  - 5,000-draw Mantel test (`n = 56` core syllabograms): visual `24×24` cosine vs. positional `(P_init, P_med, P_final)` cosine is **`r = -0.0172, p = 0.75945`** (confirming graphic arbitrariness).
  - Fractions are mutually visually anti-confusable (`1` frac–frac pair in Top 5%: `L ↔ L4`).
  - **SigLA data-hygiene catch:** `A311` and `A606` serve an **identical exemplar tracing** (`cos = 1.0000, IoU = 1.0000`) from `KH Wc 2047`. Highest distinct-sign confusability: `AB59 (ta) ↔ AB77 (ka)` (`0.6036`), `AB59 (ta) ↔ AB70 (ko)` (`0.5948`), `AB24 (ne) ↔ AB38 (e)` (`0.5915`).

---

## 8. Branch 12 — Roundel Receipt Law, Non-`KU-RO` Metrology & `KI-RO` Quotas (`branch12_roundels_and_ratios/roundels_and_ratios.py`)

### 8.1 Hallager's Minoan Roundel Receipt Law (`132` SigLA Records → `115` Unique Physical Roundels)
- **Deduplication:** All `132` CMS-counted roundels in `kaphtor_sigla_db.json` join `100%` to `kaphtor_corpus.json` and carry `dimensions_cm`. Deduplicating `17` two-sided (`a/b`) roundels yields **`115` unique physical roundels**.
- **Direct check on the `4` numeral-bearing roundels:** `GO Wc 1` (`seal_count = 5` vs. incised `*23M 5`: **exact 1:1 match**); `MA Wc <5>` (`1` vs. damaged `GRA+E 4`); `PH Wc 41` (`4` vs. fractional `VIN 1 1/2`); `HT Wc 3024` (`*22F 6`, absent from `sigla_db.json`).
- **Rim-impression circumference scaling (`5,000` perms):**
  - `N = 115` physical roundels: **Spearman `rho = 0.7295`, Pearson `r = 0.8073` (`p = 0.0002`)**, median rim spacing **`2.43 cm/impression`** (IQR `1.47 cm`).
  - **Within Khania alone (`N = 81`):** **`rho = 0.7848, r = 0.8170` (`p = 0.0002`)** — proving scribes shaped larger clay discs to fit larger rim unit counts (not a site artifact).
- **Stratification (`N = 115`):** Site (`H = 27.25, p = 0.0002`: `KH` median `5.0`, `HT` `3.0`, `PH` `1.0`); Branch 6 decoded ligatures (`H = 17.40, p = 0.0066`: `O` & `*86+*188` `7.5`, `VIR+KA` `6.0`, `*301+*311` `5.0`, `*411-VS` `4.0`, `AB164` `2.0`); CMS motif (`H = 26.30, p = 0.0002`: `two lions couchants` `7.5` vs. `butterfly` `2.0`). Multi-seal audit identifies **`1` genuine multi-seal roundel (`KN Wc 3`**, `CMS II,8 nos. 116, 121`, `seal_count = 3`).

### 8.2 Non-`KU-RO` Accounting Metrology & Multi-Commodity Ratios (`99.57%` Parse Rate, `1,616/1,623`)
- **Scope:** `347` quantified tablet faces → `273` physical tablets (`243` non-`KU-RO`, `30` `KU-RO`).
- **Numeral granularity (`N = 1,167` clean integers):** `=1` (`24.68%`), `2–4` (`25.19%`), multiples of `5` (**`51.62%` among `>=5`** vs. `20%` uniform), multiples of `10` (**`48.26%` among `>=10`** vs. `10%` uniform); strongly rejects Benford's Law (`χ² = 102.97, p = 0.0002`).
- **3-Tier Commodity Lot-Size Hierarchy (`H = 114.34, p = 0.0002`):**
  - Bulk/personnel: `VIR` (median `14.5`, `5.26%` frac), `GRA` (`12.5`, `18.63%` frac).
  - Mid-tier liquids/produce: `OLE` (`3.0`, `34.82%`), `OLIV` (`3.0`, `28.0%`), `VIN` (`3.0`, `37.84%`), `*304` (`3.0`, `26.67%`), `NI`/`FIC` (`2.1875`, `44.07%`).
  - High-precision fractional: `CYP`/`*303` (median **`0.5`**, **`72.0%` fraction attachment**).
- **Multi-Commodity Co-Scaling & Falsification of Mycenaean `1:1` `GRA:FIC`:**
  - **`GRA : NI (FIC)`** (`N = 15` physical tablets): **Spearman `rho = 0.8415` (`p = 0.0004`)**, median **`1.91:1`** (closest canonical **`2:1`**; only `1/15 = 6.7%` within ±15% of Linear B's `1:1` ration!).
  - **`GRA : OLE`** (`N = 19`): `rho = 0.7030` (`p = 0.0020`, median `4.64:1`, closest `5:1`); **`GRA : *304`** (`N = 16`): `rho = 0.7816` (`p = 0.0014`, `7.23:1`); **`GRA : VIN`** (`N = 9`): `r = 0.9217` (`p = 0.0180`, `2.21:1`); **`CYP : NI`** (`N = 18`): `r = 0.8257` (`p = 0.0012`, `1.36:1`).

### 8.3 Complete `KI-RO` Deficit Audit (`11` Physical HT Tablets + `ARKH 4b` `A-KI-RO 3`)
- Median deficit fraction `KI-RO / (Delivered + KI-RO)` across `7` quantifiable tablets is **`23.65%`** (IQR `11.91%`, range `4.35%–41.24%`).
- **Quinary Round-Target Snapping (`5,000` random-shift perms):** Among `5` strict integer `(Delivered/KU-RO, KI-RO)` pairs (`HT 15: 570+400=970`, `HT 34: 70+30=100`, `HT 88: 20+6=26`, `HT 94: 110+5=115`, `HT 123+124b: 20+5=25`), **`4/5` (`80.0%`) sum to an exact multiple of `5` (`p = 0.0068`)**; extended `7` pairs: **`4/7` (`57.1%, p = 0.0326`)**.

---

## 9. Branch 13 — Deep Votive Grammar, Sanctuary Dialects & `CH Archanes ↔ LA S3` Bridge (`branch13_votive_and_archanes/votive_and_archanes.py`)

### 9.1 `202`-Doc Z-Series Admin-vs.-Votive Spectrum & `S2` Morphology Localization
- **Clean Partition (`1,719` docs = `1,517` Admin + `202` Z-series):** `45` Core Libation (`37 Za, 2 Zb, 2 Zc, 3 Zf, 1 Zg`) vs. `157` Non-Core Z (`22 Za, 77 Zb, 7 Zc, 3 Zd, 6 Ze, 19 Zf, 23 Zg`).
- **Admin ↔ Votive Log-Odds Spectrum** (`Admin_NonZ = +0.504`, `Core_Libation_45 = -0.391`): Admin-leaning `Zd` (`+1.287`) & `Zg` (`+0.177`); bimodal `Zb` (`-0.106`) splits cleanly into **`14` (`17.7%`) admin wine/oil/grain pithoi**, **`39` (`49.4%`) dedicatory vessels**, and `26` fragmentary; pure votive `Zc`/`Ze`/`Zf` (`-0.567`, `0%` accounting) & `All_Za` (`-0.444`, `80.8%` Core lexical overlap, `Z = +20.41, p = 0.0002`).
- **Branch 10 `S2`-Calibrated MDL & Kober 2×2:** **Zero non-core Z-series beats `S2`** (`All_Zb_79` `Z_S2 = -1.56, p = 0.9303`, Kober `0`; `NonCore_Zb_77` `Z_S2 = -1.41, p = 0.9403`, Kober `0`; `NonCore_Z_157` `Z_S2 = +1.59, p = 0.0647`, Kober `0`), whereas **`Core_Libation_45` crushes `S2`** (**`MDL = 3.323 vs. 1.653, Z_S2 = +3.67, p = 0.0050`**; `Kober Z_S2 = +4.89, p = 0.0448`). Secondary formula mining across all `157` non-core Z records finds only `3` recurring multi-sign words (`pi-mi-ti-ta-ra2`, `ja-si`, `nu-ro`) and `0` recurring word bigrams.

### 9.2 Systematic `CH Archanes ↔ LA S3` Cross-Script Bridge
- **Deduplicated Witness Inventory (`ARCHANES_FORMULA` & `ARKALOCHORI_AXE` excluded):** **`16` unique `CHIC_*` witnesses** (`8` complete 2-segment `042-019 | 019-095-052`, `8` `042-019` only; invariant under FMV-2021) + **`2` post-CHIC seals**, including the **fused single-face Neopalatial Knossos seal `KN_S_4_4_001` (`042-019-019-095-052`)**.
- **Internal CH Collocation (`10,000` perms):** `042-019` (`PMI = +3.302, Z = +11.52`), `019-095` (`+5.346, Z = +19.17`), `095-052` (`+7.498, Z = +35.81`), `019-095-052` (`+13.511, Z = +326.66`, all `p = 0.0001`); cross-face co-occurrence (`042-019 × 019-095-052`) Fisher **`p = 8.690e-12`**.
- **Support & Geography Shift:** `16/16` CH portable seals/impressions (reaching off-Crete **Samothrace** on `CHIC_135/136/137`) → `19/19` LA `S3` ritual vessels/tables (Fisher **`p = 2.463e-10`**).

### 9.3 Sanctuary Dialect Geography & Resolution of `A- ~ JA-` (`45` Core Libation Vessels)
- **Sanctuary Dialect Geography (`5,000` perms):** Overall `NMI(sanctuary; slot_variant) = 0.4726` (`Z = +2.07`, **`p = 0.02080`**). Sharp **East Crete (Palaikastro) vs. Central/West Crete** split: `S5` `I-PI-NA-MI-NA` vs. `I-PI-NA-MA` (Fisher **`p = 0.03571`**); pooled East Crete `S2+S4+S5` (**`OR = 37.33, p = 0.000810`**); `S7` (`NMI = 0.7995, p = 0.01520`).
- **Resolution of `A- ~ JA-` (`n = 37` `S1/S2/S3` witnesses: `21 A-`, `16 JA-`):**
  - **Clause position (`H_hiatus`):** `A-` is `15` initial / `6` non-initial vs. `JA-` `3` initial / `13` non-initial (Fisher **`p = 0.002550, OR = 10.83`**; strictly left-intact `12/6` vs. `2/13`, **`p = 0.003989, OR = 13.0`**; zero `JA- → A-` reversals on multi-slot vessels).
  - **Falsification of blind phonological hiatus:** Preceding-vowel stratification (`-i/-e` vs. `-a/-u/-o`) is **null (`p = 1.000`)**, and the **corpus-wide administrative control (`kaphtor_sigla_db.json`) is completely null (`A-` `26/46` vs. `JA-` `5/9`, Fisher `p = 1.00000, OR = 1.017`)**. Confirms `A- ~ JA-` is a **votive-formula-specific syntactic/morphological alternation**, not a blind sandhi glide.

---

## 10. Reproducibility Runbook (Branches 5–13)

```bash
python branch5_admin_network/admin_network.py
python branch6_ligatures/ligature_acrophony.py
python branch7_test_i_diagnostic/diagnose_test_i.py
python branch8_ch_la_alignment/ch_la_loocv.py
python branch9_gorila_autopsy/fetch_plates.py
python branch10_morph_segmentation/morph_segmentation.py
python branch11_clean_paleography/clean_paleography.py
python branch12_roundels_and_ratios/roundels_and_ratios.py
python branch13_votive_and_archanes/votive_and_archanes.py
```
