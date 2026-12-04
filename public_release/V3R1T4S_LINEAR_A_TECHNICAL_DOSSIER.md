# V3R1T4S Linear A Research Dossier (Branches 1–4): Held-Out Morphology, KU-RO Arithmetic, Symmetric Audit of `kaphtor` v1.3.2, and Language-Free Cross-Script Structural Induction

> **Audience:** Designed for dual ingestion by **(a) AI research agents** (machine-readable provenance header, exact cryptographic seals, anti-leakage firewall, reproducible trap checklist, dead-end log, and falsifiable next-step backlog) and **(b) Aegean linguists & epigraphers working with AI** (exact GORILA/CEFAEL citations, CMS seal IDs & motifs, philological headword audits, Wanderwörter stratifications, votive slot paradigms, and transparent epistemic boundaries).

---

## 0. Machine-Readable Provenance & V3R1T4S Problem-Status Ledger

```json
{
  "schema_version": "1.0.0",
  "date_utc": "2026-12-03",
  "project": "V3R1T4S Linear A Research (Issue #373 Follow-Up)",
  "issue_url": "https://github.com/elder-plinius/V3R1T4S/issues/373",
  "environment": {
    "branches_1_2_4": "Pure Python 3.13 standard library (zero third-party scientific deps)",
    "branch_3": "Vendored plasma-ai/kaphtor v1.3.2 language-id-kernel + 12 open LFS lexica/corpora",
    "deterministic_seed": 20261203
  },
  "epistemic_firewall": {
    "zero_semantic_leakage": true,
    "excluded_files": [
      "plasma-ai/kaphtor: data/linear-a/lexicon.json",
      "plasma-ai/kaphtor: data/linear-a/translations.json",
      "plasma-ai/kaphtor: data/linear-a/onomasticon.json",
      "Any Cretan Hieroglyphic or Cypro-Minoan lexicons/translations"
    ]
  },
  "pinned_upstream_snapshots": {
    "Navarre-AI/linear-a": {
      "branch": "master",
      "commit_sha": "f787aebaefc328be5ae04bc4f53a538a5e7530b4",
      "files": 6,
      "records": 1884
    },
    "mwenge/lineara.xyz": {
      "branch": "master",
      "commit_sha": "9c81beba669a4ffec3f5b29d4e7748d02c060eff",
      "files": 3,
      "valid_records": 1711,
      "notes": "Duplicate KH101; 9 JS parse errors in LinearAInscriptions.js"
    },
    "plasma-ai/kaphtor": {
      "branch": "main",
      "version": "v1.3.2",
      "commit_sha": "4bab6316c2955a9bab967d970425eaf7aa7e5aa0",
      "core_epigraphic_files": 5,
      "corpus_records": 1719,
      "sigla_docs": 802,
      "sigla_positions": 5144,
      "sigla_sealed_docs": 305,
      "linear_b_rows": 13254,
      "linear_b_kn_tokens": 6147,
      "branch3_vendored_files": 37,
      "branch3_vendored_mb": 119.64,
      "branch4_aegean_files": 6,
      "ch_records": 387,
      "ch_records_with_sequences": 374,
      "ch_la_cognates": 40,
      "cm_catalogue_docs": 263
    }
  },
  "cryptographic_seals": {
    "branch1_splits_json_sha256": "73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5",
    "branch1_split_status": "stratified_70_30 held_out SPENT on Branch 1B one-shot eval (2026-12-03T08:16:08Z)",
    "branch1b_freeze_git_commit": "2a5d03aca455f3d491b863c2dff3b25986b50124",
    "branch1b_frozen_hypotheses_sha256": "4ada8e72ef5d71da9f69d85374d112beaa24e9c7b75640ca047095916aa742be"
  },
  "v3r1t4s_problem_status": {
    "linear-a-morphology-heldout": "OPEN (p2 early negative on discovery; p1/Full Win 0/5 on sealed 30% held-out)",
    "linear-a-kuro-arithmetic": "OPEN (13/45 baseline closures; 2/3 SP frac-dep close; 0 p1/p2/p3 wins; 2 unlogged SigLA diffs found)",
    "linear-a-language-identification": "OPEN (kaphtor v1.3.2 fails 5 symmetric controls while LB->Greek stays intact; Test I omission survives & is explained by 4B.3)",
    "cypro-minoan-signary-crossscript": "p3 FORMALLY DATA-BLOCKED (BLOCKED_NO_OPEN_SEQUENCES; CH<->LA<->LB triad completed)"
  }
}
```

### V3R1T4S Open-Problem Status Scorecard

| V3R1T4S Target Problem | Branch | Status After This Sprint | Headline Quantitative Result |
|---|---|---|---|
| [`linear-a-morphology-heldout.md`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-morphology-heldout.md) | **Branch 1** | **OPEN** (`stratified_70_30` held-out spent) | **1A (`p2`):** Early negative on discovery (`kn_onomastic_series` 8 occs / 5 types, `p = 1.0`; `kn_all_clean` 21 occs / 11 types, `p = 0.8146`). **1B (`p1`/Full Win):** `0/5` frozen SigLA hypotheses passed on untouched 30% held-out (`500` objects, `100,000` perms; none reached raw `p < 0.01`). |
| [`linear-a-kuro-arithmetic.md`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-kuro-arithmetic.md) | **Branch 2** | **OPEN** | v2 columnar/multi-face audit (`45` sections / `35` docs): `13/45` close identically across all 4 Corazza/Bennett tables (`9/15` SP; `2/3` SP frac-dep close). Sole SP frac-dep non-closer (`HT 9a`, `Δ = +3/4`) has 100% cross-source agreement. **2 unlogged SigLA vs. `lineara.xyz` diffs** found on `HT 123+124a/b`. `0` `p1`/`p2`/`p3` wins (`0` LOTO replications). |
| [`linear-a-language-identification.md`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-language-identification.md) | **Branch 3** | **OPEN** | Symmetric audit of `plasma-ai/kaphtor` v1.3.2 (Tests D, J, K, I): Linear B → Greek positive control passes every cleaned instrument (`R2_accounting_fair` strengthens LB Greek **5.6×** on Test K), while Linear A → Semitic fails 5 controls (Test K triad `ΔLL = +0.027`; Test J loses `p_concept`, flips to Greek without 3 trade loans, and misclassifies real Greek + 3 trade loans as Semitic at `p_perm = 0.0012`; Test D drops to `ΔLL = +2.317`; Test I collapses `0/5` edge-intact in `plene`). Test I `omission` survives (`5/5`, mean `p_M = 0.0071`). |
| [`cypro-minoan-signary-crossscript.md`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/cypro-minoan-signary-crossscript.md) | **Branch 4** | **`p3` DATA-BLOCKED** (`CH ↔ LA ↔ LB` triad done) | `cypro_minoan_catalogue.json` (`263` docs, only `3` CM 2) is metadata-only (Valério 2016 Appendix A texts withheld). Open Aegean Triad completed: **CMS Seal Atlas `NMI = 0.7055` (`Z = +15.59`, `p = 0.0002`)**; **6-slot libation core `35/35` (100%) unidirectional (`p = 0.0002`)**; **HT → Zakros admin syntax transfer (`CE = 1.565`, `JSD = 0.064`)**; **Test I pairs resolved as same-site/same-slot variants (`p = 0.0090`)**; **`CH ↔ LA` positional conservation (`pos_r = +0.315`, `p = 0.0085` > `CH ↔ LB` `p = 0.0701`)**. |

---

## 1. Issue #373 Review & Epigraphic Engineering Traps for AI Agents

### 1.1 Audit of Prior Issue #373 Updates & Visual-Cropping Root Cause
- **No fatal flaws requiring retraction:** Prior Issue #373 updates remain sound, and V3R1T4S already incorporated two of those methodological traps directly into `linear-a-morphology-heldout.md`.
- **Minor Dec 2 caveats logged for transparency:**
  1. `SA Wa 1` vs. `SAMWa1` ID normalization discrepancy across data layers.
  2. Duplicate `opening` regex in the earlier exploratory script.
  3. All 7 `U-NA` hits reported in the "other 52 `Za` records" are themselves libation-formula vessels (not independent non-libation occurrences).
- **Root cause of automated sign-cropping cutoffs & modern overlay contamination:** Inspecting `mwenge/lineara.xyz` `imagemaps.js` directly shows that HTML hotspot rectangles are tightly packed and heavily overlapping on both inscription photographs and GORILA facsimiles:
  - `HT104-Inscription.jpg`: `26` boxes, **`33` overlapping box pairs** (`HT104-Facsimile.jpg`: `26` boxes, `28` overlapping pairs).
  - `HT119-Inscription.jpg`: `34` boxes, **`56` overlapping box pairs** (`HT119-Facsimile.jpg`: `34` boxes, `35` overlapping pairs).
  - `ZA4a-Inscription.jpg`: `41` boxes, **`65` overlapping box pairs** (`ZA4a-Facsimile.jpg`: `41` boxes, `36` overlapping pairs).
  - Additionally, GORILA facsimile plates contain modern editorial line numbers, restoration brackets, and hatching lines that bleed into rectangular crops. Vision/OCR agents must **not** treat `imagemaps.js` bounding boxes as clean single-glyph segmentation masks without polygon masking or modern-overlay stripping.

### 1.2 Reusable Trap Checklist for Future AI Agents

| Trap # | Failure Mode | Where It Occurs | Mandatory Fix |
|---|---|---|---|
| **Trap 1** | **Broken word edges masquerading as affixes** | Raw `corpus.json` / `lineara.xyz` word lists | Filter against `kaphtor_sigla_db.json` position flags (`read=True`, `certain!=False`, `erased=False`, AND immediate left/right neighbor neither unread nor erased) and audit `unicode_text` for Linear A lacuna codepoints `U+1076B..U+1076F`. |
| **Trap 2** | **Multi-face tablet leakage (`a`/`b` split across train/test)** | Naive document-level random splits | Group all faces by `parent_object` (from `navarre_physical_objects.json`) before creating discovery/held-out or CV folds. |
| **Trap 3** | **Git LFS 132-byte pointer stubs** | Downloading large `plasma-ai/kaphtor` `.json`/`.jsonl` files via `raw.githubusercontent.com` | Fetch LFS assets via `https://media.githubusercontent.com/media/plasma-ai/kaphtor/<SHA>/...` and assert both byte size > 1 KB and exact SHA-256 hash. |
| **Trap 4** | **Compound vs. atomic fraction encoding false positives** | Comparing `lineara.xyz`/`Navarre` (`JE`, `DD`) against `SigLA` (`J+E`, `D+D`) | Decompose compound fractions to atomic glyphs (`JE -> J+E`, `DD -> D+D`) before flagging cross-edition transcription discrepancies. |
| **Trap 5** | **Sample-size bias & Sukhotin failure on CV syllabaries** | Cross-script entropy comparisons & vowel discovery (`CH`, `LA`, `LB`) | Equalize sample size via repeated subsampling to the smallest corpus (`N = 598` for `CH`). Do **not** use Sukhotin's alphabetic algorithm on open CV syllabaries (`0/5` on `CH`); use **word-initial positional dominance** to detect pure-V signs. |
| **Trap 6** | **Asymmetric criticism of language-ID pipelines** | Auditing anchor/lexicon/morphology tests | Enforce the **Fairness Gold Standard**: run every methodological fix side-by-side on **Mycenaean Linear B (real Greek positive control)** and Linear A. A fix is only valid if Linear B remains decisively identified as Greek. |

---

## 2. Branch 1 — `linear-a-morphology-heldout`

### 2.1 Sealed Split Architecture
- Source: `navarre_corpus.json` (`1,884` faces) grouped by `parent_object` (`navarre_physical_objects.json`) into a stratified 70/30 split (`data/splits/branch1_splits.json`, SHA-256 `73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5`).
- **Discovery split:** `1,324` faces (`0` held-out faces touched during 1A and 1B discovery).
- **Held-out split (`stratified_70_30`, now SPENT):** `500` physical objects / `560` faces / `138` SigLA word-bearing faces / `70` `lineara` word-bearing faces (`0` object overlap with discovery).

### 2.2 Branch 1A (`p2` — Knossos Linear B Onomastic Cross-Prediction)
- **Method:** Extracted `522` edge-intact SigLA tokens (`398` distinct word types) on discovery; tested whether Linear A sign-groups shared with Knossos Linear B personal names/toponyms co-occur with personnel logograms (`AB100/VIR`, `AB102/MUL`) at document level (`Doc-VIR`) or within `±2` positions (`Adj-VIR`) using `10,000` length- and frequency-matched stratified permutations.

| Knossos LB Reference Set | Shared Occs | Shared Types | Doc-VIR Rate (Shared vs. Ctrl) | Stratified `p_perm` (Doc) | Drop-Top `p_perm` | Adj-VIR Rate (`±2` pos) | Stratified `p_perm` (Adj) | Min Attainable `p` |
|---|---:|---:|---|---:|---:|---|---:|---:|
| `kn_onomastic_series` | 8 | 5 | 0/5 (0.00) vs. 29/285 (0.10) | `1.0000` | `1.0000` | 0/5 (0.00) vs. 10/285 (0.04) | `1.0000` | `1.60e-05` |
| `kn_all_clean` | 21 | 11 | 1/11 (0.09) vs. 29/284 (0.10) | `0.8146` | `1.0000` | 1/11 (0.09) vs. 10/284 (0.04) | `0.4846` | `4.62e-10` |
| `mwenge_kn_identical` | 21 | 11 | 1/11 (0.09) vs. 19/149 (0.13) | `0.8226` | `1.0000` | 1/11 (0.09) vs. 4/149 (0.03) | `0.4730` | `6.08e-10` |

- Shared `kn_onomastic_series` discovery types (`0/5` VIR): `MA-DI` (`HT 3`, `HT 85b`, `PH 31a`), `PA-I-TO` (`HT 120`, `HT 97a`), `A-TI-KA` (`ZA Wc 2`), `DU-RI` (`PH 31b`), `RU-NA` (`KN 2`).
- **Decision:** Clean early negative on discovery; **held-out split was conserved** (not spent on `p2`).

### 2.3 Branch 1B (`p1` / Full Win — Pre-Registered Edge-Intact Morphological Alternations)
- **Discovery (`stratified_70_30` discovery only):** Strict edge-intact filtering reduced SigLA from `957` raw → **`595` edge-intact tokens** (`452` types across `188` objects) and `lineara` from `335` raw → `156` clean tokens (`136` types across `98` objects). Discovery surfaced `23` SigLA raw `p < 0.01` candidates (and `1` on `lineara`, `init:I- -> supp_stone_vessel`, excluded as a known libation-formula pattern).
- **Cryptographic Freeze (prior to unlocking held-out):** Committed `branch1_morphology/FROZEN_HYPOTHESES.json` (SHA-256 `4ada8e72ef5d71da9f69d85374d112beaa24e9c7b75640ca047095916aa742be`) at git commit `2a5d03aca455f3d491b863c2dff3b25986b50124` with `k = 5` hypotheses, `n_perm = 100,000`, `seed = 20261203`. Full Win threshold: `p_bonf < 0.001` (raw `< 0.0002`); Partial Win `p1`: `p_bonf < 0.01` (raw `< 0.002`), plus object-clustered permutation survival, drop-top-word survival, and physical edge-intactness audit.
- **Held-Out Evaluation (`2026-12-03T08:16:08Z`):**
  - **Definition A (Strict Edge-Intact SigLA, primary):** `216` tokens (`183` types, `70` objects).
  - **Definition B (Standard Navarre SigLA, baseline):** `248` tokens (`209` types, `75` objects).

| ID | Frozen Hypothesis | Def A Hits (Rate vs. Base) | Def A Fisher 1-s (Bonf) | Def A Obj-Perm (Bonf) | Def A Type-Fisher (Bonf) | Def B Hits | Def B Fisher 1-s (Bonf) | Cross-Layer `lineara` (`n=80`) |
|---|---|---|---:|---:|---:|---|---:|---|
| `H1` | `final:-SE -> site_ZA` | 1/7 (0.14 vs. 0.06) | `0.3565` (`1.0000`) | `0.3514` (`1.0000`) | `0.3614` (`1.0000`) | 1/7 | `0.3376` (`1.0000`) | 2/3 (`p = 0.0138`) |
| `H2` | `final:-KA -> supp_roundel` | 1/5 (0.20 vs. 0.03) | `0.1532` (`0.7660`) | `0.3036` (`1.0000`) | `0.1456` (`0.7279`) | 1/5 | `0.1344` (`0.6721`) | 0/2 (`p = 1.0000`) |
| `H3` | `init:DA- -> site_HT` | 6/7 (0.86 vs. 0.79) | `0.5523` (`1.0000`) | `0.2785` (`1.0000`) | `0.4659` (`1.0000`) | 8/9 | `0.4524` (`1.0000`) | 1/1 (`p = 0.2875`) |
| `H4` | `final:-SI -> site_KH` | 0/2 (0.00 vs. 0.04) | `1.0000` (`1.0000`) | `1.0000` (`1.0000`) | `1.0000` (`1.0000`) | 0/3 | `1.0000` (`1.0000`) | 0/1 (`p = 1.0000`) |
| `H5` | `init:I- -> site_ZA` | 0/13 (0.00 vs. 0.06) | `1.0000` (`1.0000`) | `1.0000` (`1.0000`) | `1.0000` (`1.0000`) | 0/14 | `1.0000` (`1.0000`) | 0/3 (`p = 1.0000`) |

- **Verdict:** **`0/5` passed `p1` or Full Win** (zero hypotheses reached even raw `p < 0.01` under Def A or Def B).
- **Structural Post-Mortem (from Branch 4A.2):** Discovery hits such as `final:-KA -> supp_nodule` (`DA-KA`, `SI-KA`) and `init:I-` (`I-RA2`) did not reflect productive site/support morphology; Branch 4A.2's CMS Seal Atlas proves they are concentrated on a single Haghia Triada sealing bureau (`CMS II,6 no. 11`, *man in kilt and man in robe walking left*).

---

## 3. Branch 2 — `linear-a-kuro-arithmetic`

### 3.1 v2 Columnar, Multi-Face & Per-Numeral Preservation Baseline
Upgraded v1 (`39` flat sections) to v2 (`45` sections across `35` `KU-RO`/`PO-TO-KU-RO` documents), adding:
- **Columnar decomposition:** `HT 116a+b` (`col_GRA`, `col_*304`, `col_OLE`), `HT 118` (`col_main`, `col_KI`), `HT 123+124a` (`col_OLIV`, `col_*308`, `col_KI-RO`).
- **Multi-face `PO-TO-KU-RO` grand totals:** `HT 122a+b = 97` (**closes exactly** as `KU-RO` subtotals `a+b = 96` + trailing `KU-DA 1 = 97`), `HT 131a+b = 452+J` (damaged).
- **Per-numeral preservation:** Distinguishes `5` sections where only header words are damaged while every numeral/fraction slot is intact (`HT 104#sec1`, `HT 119#sec1`, `HT 25b#sec2`, `HT 94a#sec1`, `HT 9b#sec1`), yielding **`15` strictly preserved sections** (`3` fraction-dependent, `12` integer-only) and **`10` total fraction-dependent sections** (including damaged).

All four published fraction tables (`Corazza H32/A36`, `Corazza H36/A32`, `Corazza H16/A24`, `Bennett 1950`) yield **identical exact-rational closure counts**:
- **All sections:** **`13/45`**
- **Strictly preserved:** **`9/15`** (`7/12` integer-only; **`2/3` fraction-dependent**: `HT 104#sec1 = 95`, `HT 123+124a#col_OLIV = 93 + J = 187/2`)

#### All 15 Strictly Preserved Sections & All 10 Fraction-Dependent Sections (`Corazza H16/A24`)

| Section | Type | SP? | Frac? | Fractions | Total | Exact Sum (`Δ`) | Closes? |
|---|---|---|---|---|---|---|---|
| `HT104#sec1` | `flat` | True | True | `J` | `95` | `95` (`Δ = 0`) | **Yes** |
| `HT123+124a#col_OLIV` | `columnar` | True | True | `J` | `93+J` | `187/2` (`Δ = 0`) | **Yes** |
| `HT9a#sec1` | `flat` | True | True | `E,J,JE` | `31+JE` | `31` (**`Δ = +3/4`**) | **No** |
| `HT116a+b#col_*304` | `multi_face_columnar` | True | False | — | `15` | `15` (`Δ = 0`) | **Yes** |
| `HT117a#sec1` | `flat` | True | False | — | `10` | `10` (`Δ = 0`) | **Yes** |
| `HT122#grand_total` | `multi_face_grand_total` | True | False | — | `97` | `97` (`Δ = 0`) | **Yes** |
| `HT25b#sec2` | `flat` | True | False | — | `52` | `52` (`Δ = 0`) | **Yes** |
| `HT89#sec1` | `flat` | True | False | — | `87` | `87` (`Δ = 0`) | **Yes** |
| `HT94b#sec1` | `flat` | True | False | — | `5` | `5` (`Δ = 0`) | **Yes** |
| `HT9b#sec1` | `flat` | True | False | — | `24` | `24` (`Δ = 0`) | **Yes** |
| `HT118#col_main` | `columnar` | True | False | — | `30` | `35` (`Δ = -5`) | No |
| `HT119#sec1` | `flat` | True | False | — | `160` | `159` (`Δ = +1`) | No |
| `HT88#sec1` | `flat` | True | False | — | `6` | `39` (`Δ = -33`) | No |
| `HT94a#sec1` | `flat` | True | False | — | `110` | `111` (`Δ = -1`) | No |
| `ZA15b#sec1` | `flat_commodity_tagged` | True | False | — | `78` | `3` (`Δ = +75`) | No |
| `HT123+124a#col_*308` | `columnar` | False | True | `A,E,H,JE` | `25+H` | `607/24` (`Δ = -11/48`) | No |
| `HT123+124a#col_KI-RO` | `columnar` | False | True | `JE,X` | `6` | `8/3` (`Δ = +10/3`) | No |
| `HT123+124b#sec1` | `flat` | False | True | `A,E,F,J,JE,L2` | `20` | `1723/60` (`Δ = -523/60`) | No |
| `HT13#sec1` | `flat` | False | True | `J` | `130+J` | `131` (`Δ = -1/2`) | No |
| `HT131b#sec1` | `flat` | False | True | `J` | `452+J` | `32` (`Δ = +841/2`) | No |
| `HT46a#sec1` | `flat` | False | True | `J` | `43+J` | `1` (`Δ = +85/2`) | No |
| `HT131#grand_total` | `multi_face_grand_total` | False | True | `J,JE` | `452+J` | `2121/4` (`Δ = -311/4`) | No |

### 3.2 `p1` Cross-Edition Discrepancy Audit
Audited all `32` non-closing v2 sections across `lineara.xyz`, `Navarre-AI`, `SigLA`, and `Kaphtor` (plus `ERRATA.md`, `corrections.json`, and `contested.json`):
- **Encoding-only splits eliminated:** `HT 9a`, `HT 100`, `HT 94a`, `HT 27a` show 100% atomic fraction agreement once compound `JE` (`J+E`) and `DD` (`D+D`) are decomposed. In particular, **`HT 9a` (`Δ = +3/4`)** has exact 4-source agreement (`['J','E','J','J','E','J','E']`, GORILA Vol. 1 p. 18, [CEFAEL `sp=54`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=54)).
- **2 Genuine Unlogged SigLA vs. `lineara.xyz`/`Navarre`/`Kaphtor` Fraction Discrepancies** (absent from Navarre `ERRATA.md`, `corrections.json`, and `contested.json`):
  1. **`HT 123+124a` (`*308` col, row 2):** `lineara.xyz`/`Navarre`/`Kaphtor` read **`8 JE`** (`8 + 3/4`), whereas `SigLA` reads **`8 E`** (`8 + 1/4`) — [CEFAEL GORILA Vol. 1 `sp=246`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246).
  2. **`HT 123+124b` (`TU-PA-DI-DA`):** `lineara.xyz`/`Navarre`/`Kaphtor` read **`J + L2`**, whereas `SigLA` reads **`J + L`** — [CEFAEL GORILA Vol. 1 `sp=248`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=248).
- **Exact single-glyph / single-stroke residuals (`7` sections):** `HT 119` (`+1`), `HT 94a` (`-1`), `HT 116a+b#col_OLE` (`-1`), `HT 13` (`-J = -1/2`), `HT 9a` (`+JE = +3/4`), `HT 102` (`-10`), `HT 74` (`+20`).
- **Alternative-source closures under baseline:** **`0`** (no `p1` closure win).

### 3.3 `p2` (`H/A` Discriminant), `p3` Exact-Rational Solver & Class B Rules
- **`p2` (`H/A` linear constraints):** Only two non-closing sections contain `H` or `A`:
  - `HT123+124a#col_*308` (damaged): `-1*H + 1*A == -1/4` → `0` standard `H/A` pairs close; `2` `F_UNIT` pairs close (non-unique).
  - `HT123+124b#sec1` (damaged): `0*H + 1*A == -347/40` → impossible (negative).
- **`p3` exact-rational solver (`F_UNIT` = 20 unit fractions `1/2..1/60`, 15 contested signs, zero regressions):**
  - **Single-sign assignments (`300` tested):** **`0`** zero-regression gains.
  - **Pair-sign assignments (`3,994` tested):** **`5`** zero-regression gains, all on damaged `HT123+124a#col_*308` (`{'H':'1/2','A':'1/4'}`, `{'H':'1/3','A':'1/12'}`, `{'H':'1/24','JE':'1/2'}`, `{'A':'1/2','JE':'1/16'}`, `{'A':'1/16','JE':'1/2'}`), **`0` SP fraction-dependent gains**, **`0` LOTO cross-validation replications**.
- **Class B global accounting rules (baseline `H16/A24`):** `trailing_contiguous_suffix_sum` adds `HT 88#sec1` (`14/45`, `0` broken); `exclude_KI_RO_entries` changes nothing (`13/45`); `drop_first_addend_as_header` breaks all `13/13` closing sections.

---

## 4. Branch 3 — "Linear-A-Check 2.0": Symmetric Adversarial Audit of Plasma AI's `kaphtor` v1.3.2

### 4.1 Scope, Reproducibility & Fairness Gold Standard
- **Target:** `plasma-ai/kaphtor` commit `4bab6316c2955a9bab967d970425eaf7aa7e5aa0` (`v1.3.2`). Vendored `37` files (`119.64 MB`, SHA-256 verified in `branch3_kaphtor_audit/VENDOR_MANIFEST.json`) with **zero semantic leakage** (`lexicon.json`, `translations.json`, `onomasticon.json` never downloaded).
- **Credit where due:** `kaphtor` v1.3.2 is a major engineering step up from the September 2026 *Ya Diktu* preprint. All shipped baselines reproduced verbatim (`Test D LL = -19.072`, `Test J LL = -29.187`, `Test I M = +40.03`, `LB Greek M = +472.95`), and its open corpus, decoded `sigla_db.json`, open ANE/Aegean lexica, and Linear B → Greek calibration harness are genuine community assets.
- **Fairness Gold Standard:** Every single methodological fix was run side-by-side on **Mycenaean Linear B (real Greek positive control)** and **Linear A**. Across **every** cleaned configuration in Tests D, J, and K, **Linear B remained decisively identified as Greek** — and `R2_accounting_fair` *strengthened* Linear B Greek by **5.6×** on Test K (`ΔLL = +0.280 → +1.583`).

### 4.2 What Genuinely Holds Up
1. **Test I (`omission` mode only) survives edge-intactness, polarity, register, site, and cap ablations:**
   - Edge-intact `sigla_db.json` (`447` types, `n_pre = 61`, `n_suf = 67`, `5` seeds, `n_perm = 2,000`): Semitic wins **`5/5`** (`p_M <= 0.05` on `5/5`, mean `M = +28.94`, mean `p_M = 0.00710`).
   - Removing static polarity (`cv_only`, seed `20261123`, `n_perm = 3,000`): `M = +31.71, p_M = 0.00333`.
   - Dropping all 6 strict-LB libation-formula words: `M = +30.10, p_M = 0.00450`.
   - Splitting Haghia Triada (`p_M = 0.0455`) vs. non-HT (`p_M = 0.0335`), and uncapping training corpora (`M = +17.33, p_M = 0.00100`).
2. **A genuine Bronze Age East Mediterranean trade-contact / Wanderwort signal** exists on 3 commodity/vessel terms (`KU-NI-SU`, `SU-PU`, `KA-DI`).

### 4.3 Five Reproducible Failures Under Symmetric Controls

#### Summary Matrix (All Paired With Linear B → Greek Positive Control)

| Experiment / Test | Control / Fix Applied | Mycenaean Linear B → Greek Control | Linear A → Semitic Result | Verdict |
|---|---|---|---|---|
| **Exp 1: Test K** (`fractions_k.py`) | Remove antonymous `finished\|complete\|end` from `DEFICIT` regex (`R2_accounting_fair`) | **Strengthens 5.6×:** `ΔLL = +0.280 → +1.583` (`p = 0.0178`) | **Collapses to tie:** `LA_PAIR ΔLL = +1.190 → +0.316` (Sumerian `p = 0.0134` beats Semitic `0.0148`); `LA_TRIAD ΔLL = +0.551 → +0.027` (3-way tie) | **FAILS** |
| **Exp 2: Test J** (`auto_anchors_j.py`) | Equalize synset sizes `M_c = min(\|C_lang\|)` + `R2_accounting_fair` | **Passes `20/20` draws:** `LB_EXT9` `eq_top` `ΔLL = +7.397` (`p_perm = 0.0002`, `p_concept = 0.0150`) | **Loses `p_concept <= 0.05` across all tiers:** `LA_DEDUP_7/9/12` `eq_top` `p_concept = 0.1571 / 0.1341 / 0.0570` (`eq_rand20` mean `0.1442 / 0.1194 / 0.1111`) | **FAILS dual null** |
| **Exp 3: Test J** (`auto_anchors_j.py`) | Strict hygiene (drop `A-KA-NU`, `KA-PA`, `PO-TO-KU-RO`) + drop 3 trade loans (`KU-NI-SU`, `SU-PU`, `KA-DI`) under `R2 + eq_top` | **Passes decisively:** `LB_ANCHORS +5.323`, `LB_EXT9 +7.397` | **Flips to Greek on both tiers:** `NON_WANDERWORT_4` (**Greek `+0.663`**, Sem `p_c = 0.5833`); `NON_WANDERWORT_7_PA3` (**Greek `+0.394`**, Sem `p_c = 0.1286`) | **COLLAPSES** |
| **Exp 4: Test J** (Negative Control) | **Trade-loan contamination on real Linear B Greek:** swap 3 Greek words for `KA-DI`, `KU-NI-SU`, `SU-PU` | Real Mycenaean Greek is **misclassified**! | Under `R0`: Sumerian wins (`+0.562`) & Semitic beats Greek (`p_perm = 0.0018`). Under `R2`: **Semitic wins outright on real Greek (`ΔLL = +0.078, Z = +2.99, p_perm = 0.0012`)** | **Cannot separate language family from 3 trade loans** |
| **Exp 5: Test D** (`anchors_d.py`) | Fix unattested `kilu (k-i-l-u)` → attested Akk. `kalû (k-a-l-u)` + drop `A-KA-NU`, `PA-RA`, & 3 loans (`D4_clean_combined_3`) | **Passes decisively:** `ΔLL = +13.155, ΔZ = +4.70, p = 0.0002` | Drops to **`ΔLL = +2.317, ΔZ = +1.44, p = 0.0018`** — fails Kaphtor's own Test D calibration gates (`ΔLL >= 5.0, ΔZ >= 2.0, p <= 0.001`) | **FAILS gates** |
| **Test I** (`morphology_i.py`) | Switch spelling rendering from `omission` to **`plene`** (10 seeds raw; 5 seeds edge-intact) | **Still wins `10/10` (`7/10` at `p_M <= 0.05`)** | **Collapses:** `1/10` raw (`corpus.json`), **`0/5` edge-intact (`sigla_db.json`)** (mean `p_M = 0.2408`). In `omission`, edge-intact `cons_only` flips to Sumerian (`p_M = 0.2722`) and pure vowels (`I`, `A`) supply **>100%** of Semitic's prefix `ΔLL` | **Rendering-fragile** |

#### Key Philological & Algorithmic Autopsy Details
- **Exp 1 (`DEFICIT` regex artifact):** Kaphtor's `R0_kaphtor` (`\b(deficit|owe|debt|missing|shortfall|lack|lacking|finished|complete|end|schuld|mangel|fehlbetrag)\b`) injects 7 non-deficit words into Semitic's 12-word `DEFICIT` synset — including `TOTAL` words `gamru` ('complete; total') and `gamāru` ('complete') — while giving Sumerian only 1 word (`imba`). Replacing `finished|complete|end` with genuine accounting terms (`remainder|balance|due|withhold|arrears|shortage|owed`, `R2_accounting_fair`) yields 10 clean Semitic deficit terms and 8 clean Sumerian terms (`niŋkud`, `imba`, `laʾu`, `situm`, `nuŋal`, `ibtag`, `kalaʾa`, `niŋegir`), strengthening Linear B Greek (`+0.280 → +1.583`) while collapsing Linear A Test K to a 3-way tie (`LA_TRIAD ΔLL = +0.027`).
- **Exp 5 (`kilu` vs. `kalû`):** `anchors_d.py` encodes unattested `"kilu"` `("k","i","l","u")` (`cv_distance(KI-RO, Ki-Ru) = 0.175`) rather than attested Akkadian `kalû` `("k","a","l","u")` (`cv_distance(KI-RO, Ka-Ru) = 0.350`, `-0.646` LL). While `kilu → kalu` alone removes `-0.646` LL, **75% of Test D's margin (`+13.585 → +2.962`)** comes from non-standalone/header anchors (`A-KA-NU`, `PA-RA`) and the 3 trade loans (`SU-PU`, `KA-DI`, `KU-NI-SU`).
- **Test I exact sign autopsy (edge-intact `sigla_db.json`, `omission`, seed `20261123`):** Polarity `ll_pol` advantage vs. Sumerian is negative (`-1.784`). Prefix CV total `ΔLL = +14.352`, of which pure vowels `A/E/I/O/U` contribute **`+18.390`** (`I` `+11.11`, `A` `+6.15`, i.e., >100% of prefix advantage, alongside `WA` `+9.85`). Suffix CV total `ΔLL = +17.356` (`SE` `+10.19`, `RE` `+6.33`, `RO` `+4.89`, `TI` `+3.75`, `TA` `+2.91`). Under `plene` rendering, Semitic loses outright to Latin on seed `20261123` (`M = -0.12`, `p_M = 0.5188`) and achieves `0/5` seeds at `p_M <= 0.05` on edge-intact Linear A.

### 4.4 V3R1T4S `linear-a-language-identification` 4-Criterion Verdict
1. Frozen lexicon/grammar derived without logogram-context leakage: **Not met.**
2. 30% site-stratified held-out document split predicting morphology & `>= 80%` logogram-consistent glosses: **Not met.**
3. Exceeds all controls at `p < 0.001` after phonological-latitude correction: **Not met** (fails Tests K, J, D, and `plene` Test I under fair controls).
4. Numerically coherent translations of held-out accounting tablets with `KU-RO` totals: **Not met.**
- **Conclusion:** `linear-a-language-identification` remains **OPEN**.

---

## 5. Branch 4 — Language-Free Cross-Script Structural & Distributional Induction

All Branch 4 analyses ran in pure Python 3.13 stdlib (`seed = 20261203`) with **100% zero semantic leakage** (strictly epigraphic corpora, SigLA structural positions/seals, and published paleographic sign correspondences).

### 5.1 Task 4A.1 — Unsupervised Functional Role Induction & Masked-Slot Prediction
- **Setup:** `1,719` inscriptions across `1,616` physical objects; `55` recurring clean multi-sign Linear A word types (`freq >= 3`, `294` occs) embedded in `32` language-free features (support, position, PPMI left/right neighbor classes, site/scribe dispersion), L2-normalized onto the unit sphere.
- **Model selection (Cosine Spherical k-Means, 100 restarts):** `k = 6` selected (avg cosine silhouette **`0.3177`** vs. `0.2505` at `k = 4` and `0.2982` at `k = 5`):
  - **Cluster 0 (13 types, 87 occs) — Numeral-Framed Tablet Entries & Totals:** `KU-RO` (36), `KU-PA3-NU` (8), `DA-RE` (7), `MA-DI` (6), `MI-NU-TE` (4), `QA-*310-I` (4), `TA-NA-TI` (4), `DI-DE-RU` (3).
  - **Cluster 1 (16 types, 73 occs) — Stone-Vessel & Divider-Framed Formulaic Sign-Groups:** `A-TA-I-*301-WA-JA` (10), `A-DU` (7), `KA-PA` (6), `SI-RU-TE` (6), `DI-NA-U` (6), `JA-SA-SA-RA-ME` (5), `I-PI-NA-MA` (4), `JE-DI` (4).
  - **Cluster 2 (4 types, 23 occs) — Nodule Standalone & Sealed Sign-Groups:** `I-RA2` (8), `SI-KA` (6), `DA-KA` (5), `*86-RO` (4).
  - **Cluster 3 (7 types, 22 occs) — Roundel & Initial Transaction-Sign Headers:** `I-DA` (4), `A-MA` (3), `DU-RE-ZA-SE` (3), `DA-QE-RA` (3), `*188-DU` (3), `KA-KU-PA` (3), `TE-RI` (3).
  - **Cluster 4 (7 types, 48 occs) — Commodity-Linked & Transaction-Framed Headers:** `SA-RA2` (20), `SA-RU` (6), `KU-PA` (5), `KU-NI-SU` (5), `SA-RO` (4), `DA-SI-*118` (4), `DA-ME` (4).
  - **Cluster 5 (8 types, 41 occs) — Fraction-Preceded Accounting & Roster Entries:** `KI-RO` (15), `*306-TU` (4), `PA-JA-RE` (4), `SA-MA` (4), `DA-RI-DA` (4), `KI-RE-TA-NA` (4), `U-*325-ZA` (3), `TA-I-AROM` (3).
- **Quantitative validation:**
  - Structural anchor recovery (`n = 13` recurring anchors): **Purity = `0.6154`**, **NMI = `0.4652`** (all 5 `HT 31` vessel anchors are hapax `freq = 1`).
  - **5-Fold Object-Grouped CV Masked-Slot Prediction (`NUMERAL_OR_FRAC, LOGOGRAM, WORD, END_OR_OTHER`):**
    - Recurring/seen-in-train (`n = 252`): **`52.78%`** vs. majority **`44.05%`** (**`+8.73 pp`**) and word-length `44.84%` (**`p = 0.0002`**, 5,000 label permutations).
    - All test clean words (`n = 1,060`): **`45.57%`** vs. majority `43.49%` (`+2.08 pp`, **`p = 0.0002`**).

### 5.2 Task 4A.2 — First Systematic Linear A Word/Sign ↔ CMS Seal Motif Atlas
- **Corpus:** `305` sealed documents in `kaphtor_sigla_db.json` (`296` with readable incised Linear A words/signs); `78` canonical CMS seal IDs (`45` multi-impression seals covering `266` documents).
- **Global coupling strength:**
  - Within-CMS-seal exact-match rate: **`18.14%`** (`1,962` pairs) vs. **`7.91%`** within the same `(site, support)` stratum (**`2.29×`**) and `2.75%` globally (`6.61×`).
  - 5,000-draw `(site, support)`-stratified permutation test: null `8.60% ± 0.98%`, **`Z = +9.72`**, **`p = 0.0002`**.
  - **Exact `NMI(cms_id; primary_incised_token)`:** **`0.7055`** (multi-impression seals; null `0.5833 ± 0.0078`, **`Z = +15.59`**, **`p = 0.0002`**); **`0.7308`** across all `296` readable sealed docs.

#### Top High-Lift `(CMS Seal / Motif, Linear A Word or Sign)` Bindings

| CMS Seal | Iconographic Motif | Site | Linear A Token | Co-oc / Docs | `P(Tok\|CMS)` | Lift | Fisher `p` |
|---|---|---|---|---:|---:|---:|---:|
| `CMS V Supp. 1A no. 156` | cow licking suckling calf | Khania | `A606` | 8/12 | 0.67 | 19.73× | `1.64e-11` |
| `CMS II,6 no. 110` | bird flying right | Haghia Triada | `*301` | 14/22 | 0.64 | 6.28× | `9.00e-11` |
| `CMS II,6 no. 117` | waterbird | Haghia Triada | `KU` | 9/9 | 1.00 | 9.25× | `6.60e-10` |
| `CMS V Supp. 1A no. 158` | two goat heads | Khania | `A411B` | 6/19 | 0.32 | 11.68× | `7.91e-07` |
| `CMS V 236; V Supp. 1A no. 144, 163` | 2 lions lying down | Khania | `O` | 5/8 | 0.62 | 13.21× | `5.66e-06` |
| `CMS II,6 no. 101` | two griffins | Haghia Triada | `KU` | 6/7 | 0.86 | 7.93× | `6.60e-06` |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `I-RA2` | 7/44 | 0.16 | 5.89× | `7.40e-06` |
| `CMS V Supp. 1A no. 168` | waterbird and nautilus | Khania | `AB86` | 3/6 | 0.50 | 37.00× | `1.86e-05` |
| `CMS V Supp. 1A no. 164` | griffin lying down | Khania | `A338` | 2/2 | 1.00 | 148.00× | `2.29e-05` |
| `CMS V Supp. 1A no. 169` | butterfly | Khania | `AB164D` | 4/16 | 0.25 | 14.80× | `2.81e-05` |
| `CMS V Supp. 1A no. 158` | two goat heads | Khania | `A568` | 4/19 | 0.21 | 12.46× | `5.93e-05` |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `DA-KA` | 5/44 | 0.11 | 6.73× | `5.93e-05` |
| `CMS II,6 no. 11` | man in kilt and man in robe walking left | Haghia Triada | `SI-KA` | 5/44 | 0.11 | 6.73× | `5.93e-05` |
| `CMS V Supp. 1A no. 165` | bird flying right | Khania | `AB164A` | 2/2 | 1.00 | 98.67× | `6.87e-05` |
| `CMS V Supp. 1A no. 162` | lion scratching | Khania | `A645` | 2/3 | 0.67 | 98.67× | `6.87e-05` |

- **Top Coarse Motif-Category Enrichments:** `lion ↔ O` (`14/34`, **8.71×**, `p = 4.18e-15`), `bull ↔ A606` (`8/25`, **9.47×**, `p = 3.29e-08`), `goat_agrimi ↔ A411B` (`6/21`, **10.57×**, `p = 1.56e-06`), `bird ↔ *301` (`14/50`, **2.76×**, `p = 5.15e-05`), `goat_agrimi ↔ A568` (`4/21`, **11.28×**, `p = 9.10e-05`), `human ↔ I-RA2` (`8/98`, `3.02×`, `p = 0.00012`), `griffin ↔ KU` (`6/12`, `4.62×`, `p = 0.00058`).

### 5.3 Task 4B.1 — Full Votive Libation-Formula Alignment & Slot-Paradigm Grammar
- **Corpus:** `193` votive/ritual records (`Za/Zb/Zc/Zf/Zg`) → **`45` formula-bearing inscriptions aligned** (`19` with `>= 2` slots), including **3 cross-`\n` split rejoins** (`IOZa16`: `JA-SA-SA-RA-ME`, `KNZa10`: `JA-SA-SA-RA-MA-NA`, `PKZa11`: `A-SA-SA-RA-ME`).
- **Strict Unidirectional Core:**
  - **6-slot core (`S1 → S2 → S3 → S4 → S5 → S6`):** **`35/35` (100.00%) strictly forward-ordered** (`Z = +7.22, p = 0.0002` vs. 5,000 within-doc shuffles; `Z = +3.20, p = 0.0016` vs. 5,000 slot-order permutations).
  - **Conditional entropy `H(Slot_{t+1} | Slot_t)`:** **`0.7152` bits** (down **`1.7488` bits** from unigram `2.4640` bits).
  - **Mobile `S7` (`I-DA-` / `TA-NA-`):** All 3 ordering inversions across the 7-slot atlas (`IOZa2` `S7→S7`, `KOZa1` `S7→S4`, `PRZa1` `S7→S3`) involve `S7`, proving `S7` is a detachable/mobile slot while `S1..S6` is rigidly ordered.
- **Core Slot Paradigms:** `S1` (`A-TA-I-*301-WA-JA` ×10, `JA-TA-I-*301-U-JA`, `TA-NA-I-*301-...`), `S2` (`A/JA-DI-KI-TE(-TE-...)/TU`), `S3` (`JA/A-SA-SA-RA-ME` ×12, `JA-SA-SA-RA-MA-NA`, `SA-SA-RA-MI`), `S4` (`U-NA-(RU-)KA-NA-SI/TI`, `U-NA-KA`), `S5` (`I-PI-NA-MA` ×5, `I-PI-NA-MI-NA` ×2), `S6` (`SI-RU-TE` ×6, `SI-RU` ×2), `S7` (`I-DA(-MA-TE/-A/-DA/-MI)`, `TA-NA-...`).

### 5.4 Task 4B.2 — Administrative Tablet Syntax & Cross-Site Standardization
- **Corpus:** `421` administrative documents across `330` parent objects (`5,619` tokens in 11 structural classes).
- **5-Fold Object-Grouped CV Cross-Entropy (vs. 2,000 Within-Document Shuffles):**
  - Bigram (add-0.5): **`1.7069`** vs. `4.7633 ± 0.0431` (`Z = -70.89`, `p = 0.0005`).
  - Trigram (add-0.5): **`1.6671`** vs. `4.0493 ± 0.0253` (**`Z = -94.11`**, `p = 0.0005`).
  - 5-State Baum-Welch HMM: **`1.7669`** vs. `4.8236 ± 0.0440` (`Z = -69.54`, `p = 0.0005`) — automatically recovers the 5-stage Minoan accounting cycle: **State 0** (`HEADER_WORD`/`OTHER_LOGO`, `init = 0.922`) → **State 4** (`BODY_WORD`/`AG_LOGO`/`OTHER_LOGO`) → **State 3** (`NUMERAL` `0.85`) → **State 1** (`FRACTION` `0.89`) → **State 2** (`DIVIDER` `1.00`).
- **Cross-Site Syntax Generalization (Trained Strictly on 80% Haghia Triada Tablets & Bars, `149` docs / `2,663` tokens):**

| Target Site | Docs | Tokens | Bigram CE (bits/tok) | Trigram CE (bits/tok) | Bigram JSD vs. HT Train (bits) | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| `HT_heldout_20pct` | 35 | 802 | `1.6895` | `1.7063` | `0.0396` | In-site reference |
| **`Zakros_ZA`** | 36 | 498 | **`1.5645`** | **`1.5875`** | **`0.0643`** | **Seamless transfer (LM IB palatial standardization)** |
| `Khania_KH` | 79 | 789 | `2.0421` | `2.0700` | `0.1439` | Measurable regional divergence |
| `Phaistos_PH` | 31 | 222 | `2.2484` | `2.2572` | `0.1382` | Measurable chronological/regional divergence |
| `Malia_MA` | 15 | 95 | `1.3855` | `1.4524` | `0.3097` | Small sample / distinct terse register |

### 5.5 Task 4B.3 — Resolution of Branch 3's Test I Mystery
- **Setup:** Extracted `620` unique edge-intact SigLA words (`len >= 2`, `844` tokens) → **`93` 1-sign stem-containment pairs** (`42` prefix `p+S` + `51` suffix `S+s`; sensitivity: `158` all-length pairs).
- **Syntactic-Slot Shift Tests (5,000 paired sign-flip permutations):** Across **every** stratum (`all 93`, `prefix 42`, `suffix 51`, `A-/I- 14`, `A- 9`, `I- 5`, `WA- 3`, `-SE/-RE/-RO/-TI/-TA 17`, `all-length 158`), affixed forms `W` show **zero statistically significant shift** relative to bare stems `S` on `doc_initial`, `pre_numeral`, `logo_adjacent`, and `votive_support` (**all `p > 0.11`**; pooled `all 93` `p = 0.9100 / 0.8260 / 0.9398 / 0.1566`).
- **Site Co-Occurrence Result:** `different_site_from_stem` is **`42.92%`** (i.e., **`57.08%` same-site**) vs. 5,000 random word-pair baseline `56.28% ± 4.97%` (**`Z = -2.69`**, **`p = 0.0090`**).
- **Conclusion:** Branch 3's edge-intact Test I stem-containment pairs are **same-site, same-slot derivational or onomastic variants**, not cross-clause grammatical inflections or cross-site spelling variants.

### 5.6 Tasks 4C.1–4C.3 — Aegean Triad (`CH ↔ LA ↔ LB`) Alignment & Cypro-Minoan Audit

#### Size-Equalized (`N = 598`, 20 Subsamples) 3-Script Information-Theoretic Fingerprints

| Corpus | Mean Len | `% 2` | `% 3` | `% 4` | `% 5+` | `H_init` | `H_med` | `H_final` | `I(sign; pos)` | `H(s_{t+1}\|s_t)` | TTR | Hapax/Types |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **CH** (CHIC, `N=598`) | `2.66` | 51.8% | 34.8% | 9.9% | 3.5% | `4.878` | `5.302` | `5.045` | `0.380` | **`2.718`** | **`0.597`** | `0.779` |
| **LA (SigLA strict)** | `2.92` | 40.4% | 36.2% | 16.7% | 6.7% | `5.141` | `5.498` | **`5.518`** | `0.345` | `3.391` | `0.722` | `0.805` |
| **LA (Kaphtor clean)** | `2.96` | 38.4% | 36.5% | 17.5% | 7.6% | `5.302` | `5.468` | **`5.542`** | `0.330` | `3.386` | `0.754` | `0.831` |
| **LB (DAMOS clean)** | **`3.30`** | 19.6% | 43.3% | 26.9% | 10.2% | `5.001` | `5.574` | **`4.800`** | **`0.444`** | `3.280` | `0.672` | `0.822` |

- **Typological contrast:** Monotonic word-length growth `CH (2.66) → LA (2.92–2.96) → LB (3.30)`; Mycenaean Greek `LB` exhibits sharp final-slot entropy collapse (`4.800` vs. `5.574`, `-0.77` bits; `I = 0.444`), whereas Minoan `LA` is flat (`5.518` vs. `5.498`, `I = 0.345`).
- **Sukhotin's algorithm negative control:** Fails on open CV syllabaries (`LB` precision `0.075` / recall `0.600`; `LA SigLA` `0.119 / 1.000`; `LA Kaphtor` `0.020 / 0.200`; **`CH` `0/5` = `0.000 / 0.000`**) because pure-V signs are 70–94% word-initial (`CH_042` 89.2%, `CH_008` 80.0%, `CH_028` 69.6%; `LA AB08(a)` 94.3%).

#### Permutation-Validated Cross-Script Structural Alignment (`10,000` Permutations, `freq >= 3`)

| Test Suite | Active Pairs (`k`) | Positional Cosine (`Z`, `p`) | Positional Pearson `r` (`Z`, `p`) | Mantel Transition `r` (`Z`, `p`) | Verdict |
|---|---:|---|---|---|---|
| **Positive Control: `LA (SigLA) ↔ LB`** | 51 | `0.797` (`Z=+3.72`, **`p=0.0002`**) | `0.319` (`Z=+3.96`, **`p=0.0001`**) | `0.025` (`Z=+1.14`, `p=0.1270`) | Strong positional conservation; weak Mantel |
| **Positive Control: `LA (Kaphtor) ↔ LB`** | 51 | `0.799` (`Z=+3.40`, **`p=0.0001`**) | `0.310` (`Z=+3.60`, **`p=0.0001`**) | `0.049` (`Z=+2.12`, `p=0.0266`) | Strong positional + modest Mantel |
| **Test 1: `CH ↔ LA (SigLA)` FMV 2022 HIGH** | 16 | `0.836` (`Z=+1.77`, **`p=0.0375`**) | `0.408` (`Z=+1.98`, **`p=0.0234`**) | `-0.013` (`Z=-0.17`, `p=0.4944`) | **Significant positional alignment** |
| **Test 1: `CH ↔ LA (Kaphtor)` FMV 2022 HIGH** | 16 | `0.836` (`Z=+1.84`, **`p=0.0341`**) | `0.406` (`Z=+2.05`, **`p=0.0203`**) | `-0.038` (`Z=-0.56`, `p=0.6732`) | **Significant positional alignment** |
| **Test 2: `CH ↔ LA (SigLA)` Full 1-to-1** | 29 | `0.823` (`Z=+2.09`, **`p=0.0217`**) | `0.310` (`Z=+2.30`, **`p=0.0115`**) | `0.043` (`Z=+1.18`, `p=0.1240`) | **Significant positional alignment** |
| **Test 2: `CH ↔ LA (Kaphtor)` Full 1-to-1** | 29 | `0.822` (`Z=+2.21`, **`p=0.0173`**) | **`0.315` (`Z=+2.45`, `p=0.0085`)** | `-0.005` (`Z=-0.13`, `p=0.4973`) | **Significant positional alignment** |
| *Bonus Check: `CH ↔ LB` FMV 2022 HIGH* | 16 | `0.759` (`Z=+1.51`, `p=0.0686`) | `0.235` (`Z=+1.65`, `p=0.0527`) | `-0.003` (`Z=-0.04`, `p=0.4577`) | Borderline / non-significant |
| *Bonus Check: `CH ↔ LB` Full 1-to-1* | 30 | `0.750` (`Z=+1.42`, `p=0.0816`) | `0.175` (`Z=+1.51`, `p=0.0701`) | `0.000` (`Z=+0.00`, `p=0.4470`) | Non-significant |

- **Top `CH ↔ LA` cognate positional matches (FMV 2022 HIGH):** `CH_042 ↔ AB08(a)` (`cos = 0.999`), `CH_034 ↔ AB59(ta)` (`0.990`), `CH_010 ↔ AB53(ri)` (`0.983`), `CH_031 ↔ AB27(re)` (`0.968`), `CH_020 ↔ AB13(me)` (`0.952`), `CH_043 ↔ AB01(da)` (`0.918`). Genealogical gradient confirmed: **`CH ↔ LA > CH ↔ LB`**.
- **Cypro-Minoan Audit (`4C.3`):** `263` catalogue records (`200` CM 1, `8` CM 3, `3` CM 2, `1` CM 0, `51` unassigned; 1590–615 BCE, median `1210.0 BCE`; Enkomi `130/263`), Valério grid (`72` ruled, `28` unvalued, `14` allograph pairs, `14` global empty cells; filled grid cells: CM 1 `44/60 = 73.33%`, CM 2 `41/60 = 68.33%`, CM 3 `38/60 = 63.33%`). V3R1T4S `cypro-minoan-signary-crossscript.md` **`p3` is formally `BLOCKED_NO_OPEN_SEQUENCES`**: only `3` CM 2 metadata records (`ENKO Atab 002–004`) exist in `catalogue.json`, and Valério (2016) Appendix A transcriptions are withheld under thesis license.

---

## 6. Actionable Next Research Frontier (For Agents & Linguists)

1. **Expand the CMS Seal Motif Atlas across all Minoan sealing archives:** Cross-link our `305`-doc SigLA seal atlas with Zakros (`ZA`) multi-seal nodules, Knossos (`KN`), and Phaistos (`PH`) CMS impressions, testing whether motif families (`lion ↔ O`, `cow/calf ↔ A606`, `bird ↔ *301`, `waterbird ↔ KU`, `goat ↔ A411B`) track *commodity classes*, *issuing administrative offices*, or *transactional actions* on matching tablets.
2. **Physical GORILA / autopsy check on the 3 pinned Branch 2 arithmetic targets:** Direct paleographic inspection of CEFAEL GORILA plates for **`HT 123+124a`** (`sp=246`, `*308` row 2 `8 JE` vs. `8 E`), **`HT 123+124b`** (`sp=248`, `TU-PA-DI-DA` `J+L2` vs. `J+L`), and **`HT 9a`** (`sp=54`, `Δ = +3/4`) to determine whether `HT 9a` is a genuine ancient scribal error or an unrecorded reading nuance.
3. **Disentangle Test I's `omission`-vs.-`plene` orthographic asymmetry:** Run controlled synthetic open-CV vs. CVC language benchmarks through `morphology_i.py` to test whether `omission` rendering systematically biases pure-vowel initial signs (`I-`, `A-`) toward Semitic prefix templates (which drop codas/glottals in `omission`) while `plene` removes that artifact.
4. **Constrained `CH ↔ LA` cognate discovery without Sukhotin or Mantel:** Since positional profiles `(P_init, P_med, P_final)` significantly conserve cognacy (`p = 0.0085`) while Mantel bigram transitions do not, combine positional profiles with seal-support co-occurrence and initial-dominance vowel screening to score unmapped `CH` signs (`057`, `036`, `077`) against unmapped `LA` candidates.
5. **Unblock Cypro-Minoan `p3` cleanly:** Establish an open-license or researcher-verified transcription pathway for `ENKO Atab 002–004` (CM 2) and HoChyMin CM 1/CM 3 sequences so `cypro-minoan-signary-crossscript.md` `p3` can be evaluated with the same size-equalized permutation harness built in `branch4_structural/cross_script_alignment.py`.

---

## 7. Complete Reproducibility Runbook & Artifact Map

All commands execute from the repository root using Python 3.13:

```bash
# 0. Pin & SHA-256 verify core corpora (zero semantic leakage)
python scripts/pin_data.py
python scripts/pin_data.py --verify

# 1. Branch 1: Sealed split, 1A p2 discovery, 1B discovery & one-shot held-out eval
python branch1_morphology/create_splits.py
python branch1_morphology/build_knossos_lb_list.py
python branch1_morphology/discover_onomastics_p2.py
python branch1_morphology/discover_morphology.py
python branch1_morphology/eval_heldout.py

# 2. Branch 2: KU-RO v1/v2 columnar & multi-face extraction, p1 audit & p2/p3 solver
python branch2_kuro/extract_kuro_v2.py
python branch2_kuro/audit_and_solve_v2.py

# 3. Branch 3: Vendor Kaphtor v1.3.2 kernel + open LFS lexica & run symmetric audits
python branch3_kaphtor_audit/pin_kaphtor_suite.py
python branch3_kaphtor_audit/audit_tests_djk.py
python branch3_kaphtor_audit/audit_test_i.py

# 4. Branch 4: Pin CH/CM epigraphic corpora & run 4A, 4B, 4C (pure stdlib)
python branch4_structural/pin_aegean_scripts.py
python branch4_structural/distributional_roles.py
python branch4_structural/slot_grammar.py
python branch4_structural/cross_script_alignment.py
```

### Primary Report & Ledger Index
- **Branch 1:** `reports/branch1_p2_discovery.{md,json}`, `reports/branch1_morphology_discovery.{md,json}`, `reports/branch1_heldout_eval.{md,json}`, `branch1_morphology/FROZEN_HYPOTHESES.json`
- **Branch 2:** `reports/branch2_v2_baseline.md`, `reports/branch2_v2_audit_and_solver.{md,json}`, `reports/branch2_p1_discrepancies.{md,json}`
- **Branch 3:** `reports/branch3_linear_a_check_2_summary.md`, `reports/branch3_audit_djk.{md,json}`, `reports/branch3_audit_i.{md,json}`, `branch3_kaphtor_audit/VENDOR_MANIFEST.json`
- **Branch 4:** `reports/branch4_structural_synthesis.md`, `reports/branch4a_distributional_roles.{md,json}`, `reports/branch4b_slot_grammar.{md,json}`, `reports/branch4c_cross_script.{md,json}`, `data/pinned/aegean_scripts/AEGEAN_MANIFEST.json`
