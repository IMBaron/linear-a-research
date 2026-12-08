# V3R1T4S Linear A Technical Dossier — Part 2 (Branches 5–16, Statistical Hardening & Discovery)

**Issue:** `elder-plinius/V3R1T4S#373`  
**Date:** 2026-12-06  
**Public Repository:** https://github.com/IMBaron/linear-a-research  
**Codebase & Reproducibility:** Pure Python 3.13 standard library (`SEED = 20261203`), one-command verification via [`run_all.py --verify-only`](https://github.com/IMBaron/linear-a-research/blob/master/run_all.py) (see [`REPRODUCE.md`](https://github.com/IMBaron/linear-a-research/blob/master/REPRODUCE.md)).  
**Epistemic Labels (V3R1T4S Kit):** Every claim is tagged with one of `{PROVED-HERE, SKETCH, NUMERICAL, HEURISTIC, SPECULATION, KNOWN}`. Under Rule 3, all unpanelled positive findings are marked `PROMISING (single-context, unpanelled)`.

---

## 0. Target Status & Pinned Corpus Audit

| V3R1T4S Target | Current Status | Summary Assessment |
|---|---|---|
| `linear-a-language-identification` | **OPEN** | Controlled negative audit of `plasma-ai/kaphtor` (`4bab6316`, verified 0 `.py` diffs in `language-id-kernel/` through `v1.4.0` `2ab2a62e`) + general sample-size qualification curve (`NUMERICAL`). Concludes this instrument cannot classify Linear A; makes no claim about Linear A's genetic affiliation. |
| `linear-a-kuro-arithmetic` | **OPEN** | Exact-rational baseline (`13/45`) + formal attainability proof (`PROVED-HERE` relative to pinned corpora) that Full Win, `p2`, and `p3` cannot be reached by fraction-value fitting alone. |
| `linear-a-morphology-heldout` | **OPEN** (30% split spent) | Pre-registered held-out evaluation (`0/5`; `H3` `MinFloor = 0.1899`, `H4` `n = 2`). Prospective 5-prediction freeze sealed (`SHA-256: 07f0c1ef...`) prior to reading any unseen transcriptions (`KN Zg 58`). |
| `cypro-minoan-signary-crossscript` | **`p3` data-blocked** | Pinned Cypro-Minoan catalogue contains metadata only (`0` sign sequences). |

**Pinned Upstream Commits (Verified in `data/pinned/MANIFEST.json` & `AEGEAN_MANIFEST.json`):**
- `Navarre-AI/linear-a@f787aeba` (2026-12-01, current `master` HEAD; supersedes the 2026-10-15 snapshot; `1,884` faces).
- `mwenge/lineara.xyz@9c81beba` (`1,711` valid records + `1` duplicate `KH101` + `9` JS parse errors; `imagemaps.js` `3,530` plates).
- `plasma-ai/kaphtor@4bab6316` (2026-12-03, untagged post-`v1.3.1` commit — not a `v1.3.2` release tag; verified zero `.py` changes in `models/language-id-kernel/` through `v1.4.0` `2ab2a62e`, 2026-12-06). Zero semantic leakage: `lexicon.json`, `translations.json`, and `onomasticon.json` are excluded and never read.

---

## 1. Strongest Negatives, Formal Proofs & Calibrated Controls

### 1.1 `kaphtor` Test I Orthographic Diagnostic & Qualification Curve (Branches 7 & 16.1 — `NUMERICAL`)
- **Orthographic Asymmetry (Branch 7):** Greek is byte-identical between `omission` and `plene` modes, whereas zero-morphology synthetic Linear A nulls (`S1`/`S2`/`S3`) falsely pass `Test I (omission)` as Semitic `55%`/`50%`/`80%` of the time; leave-one-family-out real isolates falsely pass Semitic `60%` (Latin) / `30%` (Greek); same-site edge-intact LA fails (`1/5`, `p_M = 0.0845`).
- **General Qualification Curve (Branch 16.1, `R = 20` replicates/cell, `N_types = 100..2000`):**

| `N_types` | `LB_Full` Recall (`omission`) | `LB_NameHeavy` Recall (`omission`) | `Hebrew` Recall (`omission`) | `S1` Gibberish FP | `S2` Gibberish FP | `LB_Full` Net Margin | `LB_NameHeavy` Net Margin |
|---:|---:|---:|---:|---:|---:|---:|---:|
| `100` | `20.0%` | `15.0%` | `15.0%` | `60.0%` | `55.0%` | `-40.0%` | `-45.0%` |
| `200` | `15.0%` | `10.0%` | `65.0%` | `55.0%` | `50.0%` | `-40.0%` | `-45.0%` |
| `300` | `40.0%` | `5.0%` | `85.0%` | `55.0%` | `55.0%` | `-15.0%` | `-50.0%` |
| **`447` (LA)** | **`45.0%`** | **`10.0%`** | **`90.0%`** | **`70.0%`** | **`60.0%`** | **`-25.0%`** | **`-60.0%`** |
| `800` | `55.0%` | N/A (`pool=775`) | `90.0%` | `65.0%` | `65.0%` | `-10.0%` | N/A |
| `1200` | `50.0%` | N/A | `90.0%` | `75.0%` | `75.0%` | `-25.0%` | N/A |
| `2000` | `85.0%` | N/A | `95.0%` | `70.0%` | `70.0%` | `+15.0%` | N/A |

- Under `plene` at `N = 447`, `LB_NameHeavy` recall drops to `0.0%` (`LB_Full` `25.0%`, `Gibberish FP` `20.0%`, rising to `70.0%` at `N = 2000`). Broken-edge realism (`30%` 1-sign edge truncation at `N = 447`): `LB_NameHeavy` `15.0%` (`omission`) / `10.0%` (`plene`).
- **Conclusion:** Linear A (`447` edge-intact types, names-and-goods register) sits firmly below the qualification boundary; Test I is not supported under our controls.

### 1.2 Formal `KU-RO` Attainability Proof (Branch 14.2b — `PROVED-HERE`)
Programmatic verification across all `45` extracted `KU-RO` sections (`reports/branch2_v2_audit_and_solver.json`):
- **Preservation Partition:** `15` strictly preserved (`SP`) sections (`12` integer-only + `3` fraction-dependent) + `30` damaged sections.
- **Noisy Integer-Only Baseline:** `7/12` intact integer-only sections close; **`5/12` fail to close** (`HT118#col_main` `-5`, `HT119#sec1` `+1`, `HT88#sec1` `-33`, `HT94a#sec1` `-1`, `ZA15b#sec1` `+75`). Closure is therefore a noisy signal even without fractions.
- **Fraction-Dependent `SP` Sections (`3` total):** `2/3` (`HT104#sec1`, `HT123+124a#col_OLIV`) already close under all four standard fraction tables. The sole non-closer is `HT9a#sec1` (`29 + 3J + 2E = 31 + J + E` -> **`2J + E = 2`**). Exact rational enumeration finds **0 solutions** with `0 < E < J <= 1/2` (den `<= 60`), and even relaxing to `0 < E < J < 1`, intact `HT104#sec1` forces `2J = 1 -> J = 1/2`, implying `E = 1` (**0 joint solutions**).
- **`p2` (`H`/`A`) Sections:** Both `HT123+124a#col_*308` and `HT123+124b#sec1` are damaged (`strictly_preserved = False`).
- **Theorem (`PROVED-HERE` relative to pinned corpora):** Neither Full Win (`+2` SP frac-dep closures), nor `p3` (`+1`), nor `p2` (intact `H`/`A` section) can be won by fraction-value fitting on current pinned data.

### 1.3 Branch 1B Held-Out Power Disclosure & Branch 15.3 / 16.3 Clean Negatives (`NUMERICAL`)
- **Branch 1B (`0/5` on spent 30% held-out):** No rule replicated; several tests had low power on the held-out split (`H3 init:DA- -> site_HT` had `MinFloor = 0.1899`; `H4 final:-SI -> site_KH` had `n = 2` tokens, `MinFloor = 0.00155`).
- **Branch 15.3 Kober Vowel-Tier Search (`N = 500` nulls, floor `p <= 0.0020`):** Size-matched `LB_Full` (`573` types, `len >= 3`) finds **`18` final same-consonant vowel pairs, `31` 2x2 squares, and `75` cross-C pairs**, beating ALL three nulls at the floor (`S1`: `Z = +15.89, best = 6, p <= 0.0020`; `S2`: `Z = +4.77, best = 15, p <= 0.0020`; `S_GridPerm`: `Z = +7.09, best = 12, p <= 0.0020`). By contrast, `LA_SigLA_All` (`372` types) finds `3` pairs, **`0` triplets, `0` 2x2 squares** (`S1 p = 0.2295, S2 p = 0.9082, S_GridPerm p = 0.1896`), and `LA_Kaphtor_All` (`484` types) finds `7` pairs, **`0` triplets, `0` 2x2 squares** (`S1 p = 0.0180, S_GridPerm p = 0.0100`, **fails `S2` Markov `p = 0.5569`**).
- **Branch 16.3a Syllabic Reduplication (`N = 500` nulls):** Edge-intact LA (`All`, `447` types) has `17` `X-X` words (`3.80%`) and `0` `X-Y-X-Y` words vs. `S1` `23.76` (`p = 0.9561`), `S2` `16.51` (`p = 0.4970`), and size-matched LB `11.75` (`p = 0.0719`) — clean null.
- **Branch 16.3c Shared `LA <-> LB` Candidate Toponym Headers (`5,000` within-tablet perms):** Only `3` canonical Crete toponyms occur cleanly in LA (`PA-I-TO`, `SU-KI-RI-TA`, `SE-TO-I-JA`); `0/2` in multi-word Admin tablet headers (`p = 1.000`). Across all `40` shared `LA <-> LB` words: `9/33` (`27.3%`) vs. `157/698` (`22.5%`), perm `p = 0.1822` (drop-top `KA-PA`: `p = 0.6173`) — clean null.

---

## 2. Statistical Hardening & Confound Audit (Branch 14)

| Prior Finding | Branch 14 Control / Stress Test | Hardened Result | Verdict & Kit Label |
|---|---|---|---|
| **Libation core order (`35/35`, Br 4B.1)** | Remove all `4` contextual fallback clauses from `match_libation_slot` (strict lexical identity only) | `31/31` pairs (`100.0%`) across `15/15` core docs (`p <= 0.0002`, `5,000` perms); only `4` fragmentary tokens across `3` docs dropped | **SURVIVED** (`KNOWN` — Davis 2013; Thomas 2020) |
| **`A-` vs. `JA-` clause position (`p = 0.00255`, Br 13.3)** | Audit all `37` witnesses (`6` left-broken fragments excluded -> `N = 31`); exact stratified CMH across word families `S1/S2/S3` | Exact stratified CMH `OR_MH = 2.21, p = 0.5435` (raw `p = 0.5945`); `(family, site)`-controlled `p = 1.0`. Lexical slot identity (`S1`: 11:1 `A-`, `S3`: 10:4 `JA-`) drove the pooled result | **WEAKENED / CONFOUNDED** (`NUMERICAL` — Simpson's paradox) |
| **Votive MDL (`p = 0.0050`, Br 10/13)** | Lift to `500` nulls (`p <= 0.0020`), deduplicate types (`49`), add **`S3_FixedFormula`** random-variant null | Beats `S2` (`obs = 3.3233, best = 3.0029, p <= 0.0020`), **FAILS `S3_FixedFormula`** (`S3 mean = 4.0549, Z = -1.17, p = 0.8703`). Note: `LB_NameHeavy` also loses Kober squares (`3`, `p = 0.8503`) vs. `LB_General` (`50`, `p <= 0.0020`) | **WEAKENED / CONFOUNDED** (`NUMERICAL`) |
| **Seal-sign coupling (`NMI = 0.706`, Br 4A)** | Whole-seal cluster bootstrap (`n = 266` docs, `45` seals) + deposit-cluster perms (`5,000`) + exact `AMI` | Match diff `+10.24%` (95% CI `[+0.53%, +24.78%]`); exact `AMI = 0.3859` (CI `[0.244, 0.422]`); equal-weight per-seal `p <= 0.0002` | **SURVIVED** (`KNOWN` — Hallager 1996; Schoep 2002) |
| **Palaikastro regional variant (`OR = 37.3`, Br 13.3)** | Physical vessel-level deduplication (1 observation per vessel, `n = 17` vessels) | `[[5, 2], [1, 9]]`, exact Fisher `p = 0.0345, OR = 22.5` | **SURVIVED** (`KNOWN` — Thomas 2020; Davis 2026) |
| **HT -> Zakros syntax transfer (Br 4B.2)** | Shared 5-class model on Zakros, CH Archives (`category == "archives"`), and Generic Alternating Ledger Null | Generic Null achieves lower CE (`0.9977` vs. ZA `1.2274`), showing low CE alone is generic ledger rhythm; however, transition JSD separates ZA (`0.0174` bits) from Generic (`0.1151`) and CH (`0.1874`) | **PARTIAL / WEAKENED** (`NUMERICAL`) |
| **`KI-RO` snapping to fives (`p = 0.0067`, Br 12.3)** | Empirical HT round-number-rate null (`10,000` draws; `50.71%` of HT integers `>= 5` are mult-5) | Weakens 3.5x–5.4x: HT `>= 5` analytic `P(>=4/5) = 0.03655`; size-matched HT `0.02348` (CH archival `>= 5` is `70.67%` mult-5) | **WEAKENED** (`NUMERICAL` — suggestive only) |
| **`CH <-> LA` vs. `CH <-> LB` contrast & 1-to-1 matching (Br 4C/8)** | Direct paired sign-pair contrast `Δr = pos_r(CH,LA) - pos_r(CH,LB)` (`10,000` perms) + exact Hungarian 1-to-1 (`5,000` perms) | Direct `Δr` NOT significant (`+0.17..+0.22`, all 95% CIs cross `0`, `p = 0.174..0.422`). Exact Hungarian 1-to-1 **SURVIVES** on `LA <-> LB` (`6/51, p = 0.0008`) and `CH <-> LA Full 1-to-1` (`4/29, p = 0.0152`: `031->re, 042->a, 043->da, 095->ra`) | **MIXED** (`NUMERICAL`, `PROMISING (single-context, unpanelled)` for 1-to-1) |
| **Diachronic shift & `KU-RO` area (Br 5.3)** | Site x Period stratification; OLS `area ~ has_kuro + n_entries` (`n = 349` tablets, `5,000` Freedman-Lane perms) | `71.4%` Protopalatial = Phaistos; `97.0%` dated `KU-RO` = HT (within-site CMH `p = 1.0`). Controlling for `n_entries` reverses `KU-RO` area (`beta = -5.18 cm²`, `p = 0.1516`; log-area `p = 0.6359`) | **WEAKENED / CONFOUNDED** (`NUMERICAL`) |
| **Scribe <-> CMS & token prediction (Br 5.1)** | Headline circularity disclosure | Hands are partially defined by sign shapes; headline reframed with circularity caveat | **CAVEATED** (`HEURISTIC`) |
| **Roundel rim vs. impressions (Br 12.1)** | Geometric rim-length caveat + Hallager (1996) credit | `r = 0.8073` (`p <= 0.0002`, `115` physical roundels), partly geometric; consistent with Hallager's receipt interpretation | **REFRAMED** (`KNOWN`) |
| **Archanes Formula collocation (Br 13.2)** | Ferrara, Montecchi & Valério (2021) novelty check | `p = 8.69e-12` measures internal CHIC collocation ONLY; genetic link to LA `A-SA-SA-RA-ME` is `KNOWN` and contested | **REFRAMED** (`KNOWN` / contested) |

---

## 3. New Discoveries & Community Contributions (Branches 6, 9, 11, 15, 16)

### 3.1 51-Sign `LA <-> LB` Positional & Entropy Stability Atlas (Branch 15.2 — `NUMERICAL`, `PROMISING (single-context, unpanelled)`)
Directly addressing the Steele & Meissner (2017) debate on projecting Linear B sound values backward onto Linear A, we computed `(P_init, P_med, P_final)`, size-equalized Miller-Madow bias-corrected neighbor entropies, and `5,000`-perm positional JSD across `48` shared `AB` signs (`n_LA >= 5`; plus `6` low-count signs) against both `LB_Full` (`7,881` words) and `LB_NameHeavy` (`1,343` words):
- Cross-sign positional correlation: `mean r = 0.3944` (`LA_SigLA` vs. `LB_Full`) and `0.3458` (vs. `LB_NameHeavy`); `34/48` (`LB_Full`) and `29/48` (`LB_NameHeavy`) signs show BH-FDR significant shifts (`q < 0.05`).
- **Systematic Vowel-Row Effect:** Vowel rows differ strongly in LA-to-LB positional stability (Kruskal-Wallis **`H = 15.7938, p = 0.0014`**; ANOVA `F = 3.0065, p = 0.0246`), whereas consonant columns show no systematic effect (`H = 9.8247, p = 0.6825`).
- **`e`-Row Drives the Shift:** `e`-row mean `JSD = 0.2391` (`9/10` FDR-significant; `e vs. non-e` diff `+0.1331`, `p = 0.0084`), whereas `a`-row (`0.0688`) and `o`-row (`0.0387`, `1/4` FDR-sig) are the most stable. `AB38 e` remains significantly shifted even against `LB_NameHeavy` (`JSD = 0.1488, q = 0.0373`; `P_LA = 0.27/0.27/0.45` vs. `P_LB = 0.69/0.21/0.10`, `ΔH_L = +1.887` bits). Top-5 shifted signs: `je (AB46, 0.9107)`, `wi (AB40, 0.4170)`, `me (AB13, 0.3224)`, `ru (AB26, 0.2323)`, `qi (AB21, 0.2318)`.
- **Linear B Name-Heavy Entropy Twin (Branch 14.3c):** Size-equalized (`N = 717` tokens) `LB_NameHeavy` has *lower* Miller-Madow final-sign entropy (`4.4856` bits) than `LB_Full` (`4.8639` bits), confirming that Linear A Admin's high `H_final_MM` (`5.6005` bits) is not merely a personal-name-list artifact.

### 3.2 Whole-Corpus 4-Source Concordance & Epigraphic Errata (Branches 9, 11.1, 15.1 — `NUMERICAL`)
- **4-Source Concordance (`1,807` canonical documents aligned):** `1,084` `EXACT_MATCH`, **`317` `SUBSTANTIVE_SIGN_OR_NUMERAL_DIFF`** (`258` sign, `88` fraction, `21` numeral diffs after line-wrap numeral normalization), `235` `EDITORIAL_ONLY`, `124` `MISSING_OR_UNPUBLISHED`, `20` `DUPLICATE_OR_ID_SPLIT`, `18` `TRAP4_FRACTION_ENCODING` (resolving to identical rational sums), and `9` `JS_PARSE_ERROR` (`KH104`, `KH105`, `THEZg15`, `THEZg16`, `VRYZb2`, `VRYZb3`, `KNZg57a`, `KNZg57b`, `KNZg58`).
- **Plate Inspection & `kit/POLICY.md` Compliance (Branch 9):**
  - `HT 9a` (CEFAEL `sp=54`): All four sources agree on the signs and the published plate shows no surface damage; a scribal slip (`+3/4`) is the simplest reading.
  - `HT 123+124a` (CEFAEL `sp=246`): Verified cross-edition discrepancy between SigLA (`8 E`) and `lineara.xyz`/`Navarre`/`kaphtor` (`8 JE`). Per `kit/POLICY.md`, vision-model plate inspection is not standalone evidence; we quote SigLA's record and GORILA's printed transcription and request human verification of CEFAEL `sp=246`.
  - `HT 123+124b` (CEFAEL `sp=248`): Combining SigLA `sign["name"]` + `sign["variant"]` (`A709-2 = L2`) eliminates the apparent fraction discrepancy corpus-wide (`variant_fix_verified = True`; Branch 2 unlogged diffs revised `2 -> 1`).
- **Clean Paleography & Cross-Line Audit (Branches 6, 11, 16.3b):** `lineara_imagemaps.js` has `70.28%` box overlap across `3,530` plates vs. `0.0%` on `101` SigLA PNGs; SigLA `A311` and `A606` serve identical PNGs from `KH Wc 2047` (`cos = 1.000`); `A606` is identified as `*301+*311` following SigLA; graphic arbitrariness Mantel `p = 0.7595` (`NUMERICAL` null); `91.9%` (`805/876`) of physical line breaks in `kaphtor_corpus.json` occur at word boundaries (`6.6%` mid-word); high-power acrophony test on Class 1 ligatures is null (`p = 0.104..0.380`), while Class 1 ligatures carry fewer fractions than bare ideograms (`27.0%` vs. `41.8%`, `p = 0.0071`).

### 3.3 Prospective Unseen-Text Inventory & Cryptographic Freeze (Branch 16.2 — `SKETCH` / `NUMERICAL`)
Strictly without fetching or reading external transcriptions of `KN Zg 58` (Kanta et al. 2025), we cataloged `4` `unpublished: true` records in `navarre_corpus.json` (`KN Zg 57a`, `KN Zg 57b`, `KN Zg 58`, `THE Zg 16`) and `13` empty-word records in `kaphtor_corpus.json` (full report: [`branch16_qualification_and_prospective.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch16_qualification_and_prospective.md)), and froze `5` falsifiable structural predictions in [`branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json`](https://github.com/IMBaron/linear-a-research/blob/master/branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json) (**SHA-256: `07f0c1ef1b8215b9246856839c8513dad5ef31e66262c12bb91a8f5babe2ffbd`**):
1. `P1_SIGN_POSITION_LLR`: Frozen LA-vs.-LB sign-position LLR `> 0` and `p < 0.01` (`100%` simulated power at `>= 10` words).
2. `P2_LIBATION_SLOT_MONOTONICITY`: `100%` forward order under strict lexical-identity-only matching (`KNOWN` sanity check).
3. `P3_A_JA_LEXICAL_SLOT_CONDITIONING`: Frozen lexical-slot rule (`S1 -> A-`, `S3 -> JA-`, incorporating Branch 14.1b's Simpson's-paradox correction).
4. `P4_REGISTER_LOG_ODDS`: Frozen Branch 13.1 structural log2-odds weights predict votive (`< 0`) vs. administrative (`> 0`) register.
5. `P5_E_ROW_POSITIONAL_PROFILE`: Unseen `e`-row sign occurrences match LA's frozen positional profile better than LB's (`LLR_e_row > 0`).

---

## 4. Master Test Ledger Summary (Branches 1–16)

Full machine-readable ledger: [`reports/master_test_ledger.json`](https://github.com/IMBaron/linear-a-research/blob/master/reports/master_test_ledger.json) & [`reports/master_test_ledger.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/master_test_ledger.md) (detailed Branch 14 hardening report: [`reports/branch14_fable_hardening.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch14_fable_hardening.md); Branch 15 concordance & CV-grid report: [`reports/branch15_concordance_and_grid.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.md)).
- **Total Logged Tests:** `40` (`7` Confirmatory, `4` Positive Controls, `29` Exploratory).
- **Confirmatory Pass Rate:** `0/5` on Branch 1B held-out; `2` confirmatory negatives/proofs (`KU-RO` attainability, Test I qualification curve).
- **Global Benjamini-Hochberg FDR Across All `29` Exploratory Tests:** `17/29` survive `q_global < 0.05` (`12/29` at `q_global < 0.01`); excluding `KNOWN` re-measurements and `WEAKENED` confounded results, **`10` unpanelled `PROMISING` leads** survive `q_global < 0.05` (led by Branch 15.2 vowel-row positional shift `H = 15.79, p = 0.0014`, `e vs non-e p = 0.0084`, Branch 8/14.4b Hungarian 1-to-1 `CH <-> LA` `p = 0.0152`, Branch 4A masked-slot CV `p <= 0.0002`, Branch 6 Class 1 fraction contrast `p = 0.0071` & site localization `p <= 0.0005`, Branch 4B same-site stem containment `p = 0.0090`, and Branch 12 `GRA:NI` co-occurrence `p = 0.0004`).

---

## 5. Sources Verified in This Session (Rule 1)

Full novelty classification table: [`reports/literature_novelty_pass.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/literature_novelty_pass.md).

1. Davis, B. (2013 [2014]). "Syntax in Linear A: The Word-Order of the 'Libation Formula'." *Kadmos* 52(1), 35–52.
2. Davis, B. (2026). *The Undeciphered Aegean Scripts: Linguistic Investigations into the Languages They Encode*, Ch. 5 ("Linear A Syntax and Orthography"). Cambridge University Press. *(Chapter abstract/summary only.)*
3. Ferrara, S., Montecchi, B., & Valério, M. (2021). "What is the 'Archanes Formula'? Deconstructing and Reconstructing the Earliest Attestation of Writing in the Aegean." *Annual of the British School at Athens* 116, 43–62.
4. Hallager, E. (1996). *The Minoan Roundel and Other Sealed Documents in the Neopalatial Linear A Administration.* *Aegaeum* 14.
5. Schoep, I. (2002). *The Administration of Neopalatial Crete: A Critical Assessment of the Linear A Tablets and their Role in the Administrative Process.* *Minos* Supplement 17.
6. Steele, P. M., & Meißner, T. (2017). "From Linear B to Linear A: The problem of the backward projection of sound values." In P. M. Steele (ed.), *Understanding Relations Between Scripts: The Aegean Writing Systems*, Oxbow Books.
7. Thomas, R. (2020). "Some reflections on morphology in the language of the Linear A libation formula." *Kadmos* 59(1–2), 1–23.
