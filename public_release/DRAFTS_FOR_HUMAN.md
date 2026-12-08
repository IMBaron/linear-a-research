# Outward Communication Drafts (For Human Review Only — Rule 7)

> **Important:** Per V3R1T4S Rule 7, none of these drafts have been sent, posted, or pushed externally. They are prepared strictly for human review and copy-paste dispatch. All links point to the public repository at https://github.com/IMBaron/linear-a-research (`master` branch).

---

## Draft 1: Note to V3R1T4S Maintainers (`KU-RO` Attainability & Prospective Held-Out Protocol)

- **Where to post:** Comment on https://github.com/elder-plinius/V3R1T4S/issues/373 *(or open a separate issue at https://github.com/elder-plinius/V3R1T4S/issues)*
- **Subject / Title:** `elder-plinius/V3R1T4S#373` — Formal `KU-RO` attainability finding & prospective held-out question for `linear-a-morphology-heldout`

Hello V3R1T4S maintainers,

While working on the three Linear A targets in Issue #373 (full reproducible repository: https://github.com/IMBaron/linear-a-research, one-command verifier: [`run_all.py`](https://github.com/IMBaron/linear-a-research/blob/master/run_all.py), setup guide: [`REPRODUCE.md`](https://github.com/IMBaron/linear-a-research/blob/master/REPRODUCE.md)), we encountered two structural benchmark questions we wanted to flag for your review:

1. **`linear-a-kuro-arithmetic` Attainability (`PROVED-HERE` on current pinned corpora — see [`branch14_fable_hardening.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch14_fable_hardening.md)):**
   - Across all `45` extracted `KU-RO` sections, `15` are strictly preserved (`SP`) and `30` are damaged.
   - Among the `12` integer-only `SP` sections, `7/12` close and `5/12` fail to close (`HT 118`, `HT 119`, `HT 88`, `HT 94a`, `ZA 15b`), indicating that arithmetic closure has a substantial baseline slip/accounting-rule rate even without fractions.
   - Among the `3` fraction-dependent `SP` sections, `2/3` (`HT 104`, `HT 123+124a` col `OLIV`) already close under all four standard fraction tables. The sole remaining intact candidate (`HT 9a`) yields the exact equation `2J + E = 2`, which has zero rational solutions with `0 < E < J <= 1/2` and zero joint solutions with intact `HT 104` (`2J = 1`).
   - Both `H`/`A`-bearing sections (`p2` candidates) are damaged (`not SP`).
   - Consequently, on the current pinned corpora, neither Full Win (`+2` SP fraction-dependent closures), nor `p3` (`+1`), nor `p2` appears attainable by fraction-value fitting alone. Would you consider either updating the target's partial-win criteria (e.g., probabilistic error-model likelihood over all `45` sections + proportional tablets) or documenting this attainability bound on the problem page?

2. **`linear-a-morphology-heldout` Prospective Evaluation on Newly Published Texts:**
   - Our pre-registered 30% held-out split (`0/5`, SHA-256 sealed) is now spent.
   - Under `kit/POLICY.md`, newly released inscriptions absent from our pinned word-level corpora (such as `KN Zg 58` from the Knossos Anetaki plot, which is currently empty in `lineara.xyz`, `kaphtor`, and marked `unpublished` in `Navarre-AI`) offer a clean prospective held-out route.
   - Before reading any external transcription of `KN Zg 58`, we cryptographically froze `5` pre-registered structural predictions ([`PROSPECTIVE_PREDICTIONS_FROZEN.json`](https://github.com/IMBaron/linear-a-research/blob/master/branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json), SHA-256 `07f0c1ef1b8215b9246856839c8513dad5ef31e66262c12bb91a8f5babe2ffbd`). Would a prospective evaluation on newly published texts (scored strictly against that prior SHA-256 freeze) be accepted as a valid held-out test for `linear-a-morphology-heldout`?

Thank you for maintaining such a rigorous benchmark!

---

## Draft 2: Audit Summary for `plasma-ai/kaphtor` Maintainers

- **Where to post:** Open a Discussion at https://github.com/plasma-ai/kaphtor/discussions *(or an Issue at https://github.com/plasma-ai/kaphtor/issues)*
- **Subject / Title:** Reproducible controlled audit & sample-size qualification curve for `models/language-id-kernel` (pinned `4bab6316`, verified through `v1.4.0`)

Hello `kaphtor` maintainers,

We are sharing a summary of a reproducible, zero-semantic-leakage computational audit we ran on `models/language-id-kernel/` (Tests D, J, K, and especially Test I `morphology_i.py`), pinned at commit `4bab6316` (2026-12-03) and verified unchanged in `models/language-id-kernel/*.py` through release `v1.4.0` (`2ab2a62e`, 2026-12-06). We wanted to invite your feedback and response before wider publication.

All scripts and reports are public in pure Python 3.13 stdlib (deterministic `SEED = 20261203`) at https://github.com/IMBaron/linear-a-research (see [`REPRODUCE.md`](https://github.com/IMBaron/linear-a-research/blob/master/REPRODUCE.md), [`branch7_test_i_diagnostic.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch7_test_i_diagnostic.md), and [`branch16_qualification_and_prospective.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch16_qualification_and_prospective.md)).

**Key findings from our controlled experiments:**
1. **Orthographic asymmetry (`omission` vs. `plene`):** While Greek is byte-identical across modes, zero-morphology synthetic Linear A gibberish (`S1` position-preserving / `S2` bigram Markov / `S3` length-matched) falsely passes `Test I (omission)` as Semitic in `50%–80%` of replicates, and leave-one-family-out real isolates (Latin/Greek) falsely pass as Semitic `60%`/`30%` of the time.
2. **Sample-size qualification curve (`N = 100..2000` types):** At Linear A's strict edge-intact vocabulary size (`N = 447` types, names-and-goods register), `Test I (omission)` achieves `10.0%` recall on name-heavy Linear B (`KN As/V, PY An/Jn/Cn`; `45.0%` on full Linear B) while falsely passing `70.0%` (`S1`) / `60.0%` (`S2`) of gibberish (`-60%` / `-25%` net margin). Even full Linear B only reaches a positive net margin (`+15%`) at `N = 2,000` types.
3. **Scope of conclusion:** Our audit makes no claim about whether Linear A is or is not Semitic; it concludes strictly that `Test I` is not yet calibrated to distinguish real morphology from bigram gibberish at Linear A's corpus size and register.

We would welcome any corrections, methodological clarifications, or updated benchmarks you would like us to note alongside our release.

---

## Draft 3A: Upstream Errata Issue for `mwenge/lineara.xyz`

- **Where to post:** Open an Issue at https://github.com/mwenge/lineara.xyz/issues
- **Subject / Title:** Upstream errata from 4-source concordance: 9 JS syntax errors, `KH101` dup, `imagemaps.js` overlap, and `HT 123+124a`

Hello `lineara.xyz` maintainers,

Thank you for maintaining such an essential open Linear A resource! While running a reproducible 4-source concordance across `lineara.xyz` (commit `9c81beba`), `Navarre-AI/linear-a`, `SigLA`, and `kaphtor` (full repo: https://github.com/IMBaron/linear-a-research), we logged a few concrete technical errata that may be helpful upstream:

1. **9 JavaScript syntax/escape errors in `inscriptions.js`** preventing standard JSON/JS parsing: `KH104`, `KH105`, `THEZg15`, `THEZg16`, `VRYZb2`, `VRYZb3`, `KNZg57a`, `KNZg57b` (invalid `\uXXXX` escape), and `KNZg58` (trailing comma), plus **`1` duplicate key (`KH101`)**.
2. **`imagemaps.js` bounding-box overlap:** `70.28%` of `16,671` sign boxes across `3,530` plates overlap neighboring boxes (affecting downstream automated sign-crop pipelines; see [`branch11_clean_paleography.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch11_clean_paleography.md)).
3. **Cross-edition fraction reading on `HT 123+124a` (GORILA Vol. 1 `sp=246`):** `lineara.xyz`, `Navarre-AI`, and `kaphtor` encode `8 JE`, whereas `SigLA` encodes `8 E`. We are flagging this for human epigraphic verification against GORILA Vol. 1 `sp=246`.
4. **Full machine-readable 4-source diff table (`1,807` aligned documents):** [`branch15_concordance_and_grid.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.md) and [`branch15_concordance_and_grid.json`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.json).

---

## Draft 3B: Upstream Errata Issue for `Navarre-AI/linear-a`

- **Where to post:** Open an Issue at https://github.com/Navarre-AI/linear-a/issues
- **Subject / Title:** 4-source concordance notes (`HT 123+124a` `8 JE` vs. SigLA `8 E` and 317 cross-edition diffs)

Hello `Navarre-AI/linear-a` maintainers,

Thank you for the clean, well-documented corpus at commit `f787aeba`! While running a 4-source concordance across `Navarre-AI/linear-a`, `lineara.xyz`, `SigLA`, and `kaphtor` (`1,807` aligned documents; full repo: https://github.com/IMBaron/linear-a-research), we logged two items that may be useful for your `ERRATA.md` / contested-readings layer:

1. **`HT 123+124a` (GORILA Vol. 1 `sp=246`):** `Navarre-AI`, `lineara.xyz`, and `kaphtor` encode `8 JE`, whereas `SigLA` encodes `8 E`. We flag this for human epigraphic check against GORILA Vol. 1 `sp=246`.
2. **Whole-corpus 4-source diff catalog:** After normalizing compound fraction encodings (e.g., `J+E = 3/4`) and combining SigLA `name` + `variant` (`A709-2 = L2` on `HT 123+124b`), we cataloged `317` substantive sign/fraction/numeral disagreements across sources (`258` sign, `88` fraction, `21` numeral) in [`branch15_concordance_and_grid.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.md) and [`branch15_concordance_and_grid.json`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.json).

---

## Draft 3C: Short Email to `SigLA` Editors (`sigla.phis.me`)

- **Where to send:** Email the editors listed on https://sigla.phis.me/about.html (Ester Salgarella & Simon Castellan)
- **Subject:** Two small data errata notes for SigLA (`A311`/`A606` reference PNG & `HT 123+124a`)

Dear Dr. Salgarella and Dr. Castellan,

Thank you for making SigLA openly available—it has been invaluable for our reproducible computational study of Linear A (https://github.com/IMBaron/linear-a-research). While auditing sign images and cross-edition transcriptions, we noticed two small items we wanted to flag for your attention:

1. **Duplicate reference PNG (`A311` and `A606`):** On `sigla.phis.me`, the canonical sign PNGs served for `A311` and `A606` appear to be byte-identical tracings from `KH Wc 2047` (`cosine = 1.000`; documented in [`branch11_clean_paleography.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch11_clean_paleography.md)).
2. **Cross-edition reading on `HT 123+124a` (GORILA Vol. 1 `sp=246`):** SigLA encodes `8 E`, whereas `lineara.xyz`, `Navarre-AI`, and `kaphtor` encode `8 JE`. We also cataloged cross-edition differences across `1,807` aligned documents (with SigLA `variant` fields combined, e.g., `A709-2 = L2`) in [`branch15_concordance_and_grid.md`](https://github.com/IMBaron/linear-a-research/blob/master/reports/branch15_concordance_and_grid.md).

Thank you again for your work on SigLA!
