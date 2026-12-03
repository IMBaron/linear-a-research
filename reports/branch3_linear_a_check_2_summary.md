# Linear-A-Check 2.0 — Symmetric Adversarial Audit of Plasma AI's `kaphtor` v1.3.2 Suite (Tests D, J, K, and I)

- **Audit Date (UTC):** `2026-12-03`
- **Target Snapshot:** `plasma-ai/kaphtor` commit `4bab6316c2955a9bab967d970425eaf7aa7e5aa0` (`v1.3.2`, 37 vendored files, 119.64 MB, SHA-256 verified in `branch3_kaphtor_audit/VENDOR_MANIFEST.json`)
- **Anti-Leakage Firewall:** `lexicon.json`, `translations.json`, and `onomasticon.json` were never downloaded or read.
- **Fairness Gold Standard:** Every single methodological fix was run side-by-side on **Mycenaean Linear B (Greek positive control)** and **Linear A**. Across every cleaned instrument in Tests D, J, and K, **Linear B remained decisively identified as Greek** (and `R2_accounting_fair` *strengthened* Linear B Greek!).
- **Detailed Technical Ledgers:**
  - [branch3_audit_djk.md](branch3_audit_djk.md) / [branch3_audit_djk.json](branch3_audit_djk.json)
  - [branch3_audit_i.md](branch3_audit_i.md) / [branch3_audit_i.json](branch3_audit_i.json)

---

## 1. Executive Verdict: What Survives vs. What Breaks

Plasma AI's `kaphtor` v1.3.2 is a substantial engineering advance over the September 2026 *Ya Diktu* preprint critiqued by `kbennett2000/linear-a-check`. Its verbatim baselines reproduce cleanly from shipped open files. However, our symmetric audit shows that **its headline Semitic language-identification claim does not survive fair controls**—while revealing two specific, genuinely interesting signals that merit further study:

### What Genuinely Holds Up
1. **Test I (`omission` mode only) is resilient to corpus/edge/register ablations:** Contrary to the hypothesis that Test I was merely an artifact of broken word edges (Issue #373 Trap #1), static polarity (`ll_pol`), or libation formulas, Semitic in `omission` mode **survives**:
   - Strict edge-intact SigLA filtering (`447` types; `5/5` seeds, mean `M = +28.94`, mean `p_M = 0.00710`).
   - Removing static polarity (`cv_only` `M = +31.71, p_M = 0.00333`).
   - Dropping all 6 strict-LB libation-formula words (`M = +30.10, p_M = 0.00450`).
   - Splitting Haghia Triada (`p_M = 0.045`) vs. non-HT (`p_M = 0.033`), and uncapping training corpora (`M = +17.33, p_M = 0.00100`).
2. **A genuine Bronze Age East Mediterranean loanword/contact signal exists on 3 commodity/vessel terms (`KU-NI-SU`, `SU-PU`, `KA-DI`):** When those three terms are retained, Semitic continues to lead Test D and Test J even after fixing `DEFICIT` and removing non-standalone `A-KA-NU` and tablet-header `KA-PA`.

### Five Reproducible Failures Under Symmetric Controls

| Test | Control / Fix Applied | Linear B → Greek Control | Linear A → Semitic Result | Verdict |
|---|---|---|---|---|
| **Test K** (`fractions_k.py`) | Remove antonymous `finished\|complete\|end` from `DEFICIT` regex (`R2_accounting_fair`) | **Strengthens 5.6×:** `ΔLL = +0.280 → +1.583` (`p = 0.0178`) | **Collapses to statistical tie:** `LA_PAIR` `ΔLL = +1.190 → +0.316` (vs Sumerian `p = 0.0134`); `LA_TRIAD` `ΔLL = +0.551 → +0.027` (3-way tie) | **FAILS** |
| **Test J** (`auto_anchors_j.py`) | Equalize synset sizes (`M_c = min(\|C_lang\|)`) + `R2_accounting_fair` | **Passes 20/20 draws:** `LB_EXT9` `ΔLL = +7.397` (`p_perm = 0.0002`, `p_concept = 0.0150`) | **Loses semantic specificity (`p_concept > 0.05`) across all tiers:** `LA_DEDUP_7 / 9 / 12` `p_concept = 0.157 / 0.134 / 0.057` (`rand20` mean `0.144 / 0.119 / 0.111`) | **FAILS dual null** |
| **Test J** (`auto_anchors_j.py`) | Strict pre-linguistic hygiene (drop `A-KA-NU`, `KA-PA`, `PO-TO-KU-RO`) + drop 3 trade Wanderwörter (`KU-NI-SU`, `SU-PU`, `KA-DI`) under `R2 + eq_top` | **Passes decisively:** `LB_ANCHORS +5.323`, `LB_EXT9 +7.397` | **Flips to Greek on both tiers:** `NON_WANDERWORT_4` (`Greek +0.663`, Sem `p_c = 0.583`); `NON_WANDERWORT_7_PA3` (`Greek +0.394`, Sem `p_c = 0.129`) | **COLLAPSES** |
| **Test J** (Negative Control) | **Trade-loan contamination on real Linear B Greek:** swap 3 Greek words for `KA-DI`, `KU-NI-SU`, `SU-PU` | Real Greek is **misclassified**! | Under `R0`, Sumerian wins & Semitic beats Greek (`p_perm = 0.0018`); under `R2`, **Semitic wins outright on real Greek (`+0.078, Z = +2.99, p_perm = 0.0012`)** | **Cannot distinguish language family from 3 trade loans** |
| **Test D** (`anchors_d.py`) | Fix unattested `kilu (k-i-l-u)` → attested Akk. `kalû (k-a-l-u)` + drop `A-KA-NU`, `PA-RA`, & 3 trade loans (`D4_clean_combined_3`) | **Passes decisively:** `ΔLL = +13.155, ΔZ = +4.70, p = 0.0002` | Drops to **`ΔLL = +2.317, ΔZ = +1.44, p = 0.0018`** — fails Kaphtor's own Test D calibration gates (`ΔLL >= 5.0, ΔZ >= 2.0, p <= 0.001`) | **FAILS gates** |
| **Test I** (`morphology_i.py`) | Switch spelling rendering from `omission` to **`plene`** (10 seeds raw; 5 seeds edge-intact) | **Still wins `10/10` (`7/10` at `p_M <= 0.05`)** | **Collapses:** `1/10` seeds raw (`corpus.json`), **`0/5` seeds edge-intact (`sigla_db.json`)** (mean `p_M = 0.241`). Even in `omission`, >100% of Semitic's edge-intact prefix advantage is pure vowels (`I`, `A`) | **Rendering-fragile** |

---

## 2. V3R1T4S `linear-a-language-identification` Status Scorecard

Against the four required criteria of [`linear-a-language-identification.md`](https://github.com/elder-plinius/V3R1T4S/blob/main/known-unknowns/undeciphered-scripts/linear-a-language-identification.md):
1. **Frozen lexicon/grammar derived without logogram-context leakage:** **Not met** — Kaphtor's Tests D/J/K explicitly rely on logogram/vessel/arithmetic anchors (`A-KA-NU`, `KA-PA`, `SU-PU`, `KA-DI`, `KU-NI-SU`) rather than predicting held-out logogram adjacency from an independently derived lexicon.
2. **30% site-stratified held-out document split predicting morphology & `>= 80%` logogram-consistent glosses:** **Not met** — no held-out document split is evaluated in Tests A–L.
3. **Exceeds all controls at `p < 0.001` after phonological-latitude correction:** **Not met** — Test K ties under `R2_accounting_fair`, Test J loses `p_concept` under equalized synsets and flips to Greek without the 3 trade Wanderwörter (and falsely flags real Greek + 3 Semitic loans as Semitic), and Test I collapses under `plene` rendering.
4. **Numerically coherent translations of held-out accounting tablets with `KU-RO` totals:** **Not met.**

**Conclusion:** `linear-a-language-identification` remains **OPEN**. Kaphtor's open data infrastructure (reconciled corpus, decoded native `sigla_db.json`, open ANE/Aegean lexica, and Linear B → Greek calibration framework) is a genuine community asset, and **Test I's `omission`-mode edge-intact morphology signal (`p_M = 0.001–0.007`)** deserves further investigation to understand *why* pure-vowel prefixes (`I-`, `A-`), `WA-`, and `-SE/-RE/-RO/-TI/-TA` endings cluster near Semitic in `omission` yet vanish in `plene`.
