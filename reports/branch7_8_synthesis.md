# Branches 7 & 8 Synthesis — Test I Diagnostic Benchmark, `CH ↔ LA` LOOCV Alignment & Back-Applicability Register

- **Completed (UTC):** `2026-12-04`
- **Firewall:** Pure Python 3.13 stdlib (`seed = 20261203`), zero semantic leakage, read-only on `branch3_kaphtor_audit/vendor_kaphtor/`.
- **Detailed Workstream Ledgers:**
  - **Branch 7 (Test I `omission`-vs.-`plene` Diagnostic):** [branch7_test_i_diagnostic.md](branch7_test_i_diagnostic.md) · [branch7_test_i_diagnostic.json](branch7_test_i_diagnostic.json) · Script: `branch7_test_i_diagnostic/diagnose_test_i.py`
  - **Branch 8 (`CH ↔ LA` LOOCV Sign-Value Alignment):** [branch8_ch_la_alignment.md](branch8_ch_la_alignment.md) · [branch8_ch_la_alignment.json](branch8_ch_la_alignment.json) · Script: `branch8_ch_la_alignment/ch_la_loocv.py`

---

## 1. Headline Discoveries

| Workstream | Discovery | Key Statistic | Exact `p`-Value / FP Rate |
|---|---|---|---|
| **7.1** | **Greek Mode-Invariance Bug & Semitic `omission`→`plene` Collapse Mechanism:** `load_family_splits()` keeps Greek (`diodorus`) 100% byte-identical across modes, while Semitic's pure-vowel suffix mass collapses ~3× (`0.1126 → 0.0390`) and Latin flattens (`JSD_suf = 0.2967` bits) | Greek `max_diff = 0.0`; Semitic loses heavy `om - pl` LL on `-E` (`+5.18`), `-RO` (`+3.91`), `-JA` (`+2.30`), `WA-` (`+1.16`) | Exact model autopsy |
| **7.2** | **Same-Site Edge-Intact LA Pairs Fail Test I; Cross-Site Collisions Drive ~70% of Margin:** Plus stripping pure-vowel prefixes cuts LA's margin by **57%** (`+28.94 → +12.34`) while leaving LB Greek `5/5` intact (`+429.00`); permuting vowels strengthens LB Greek (`plene` `2/5 → 5/5`) while weakening LA Semitic | **Same-site:** `M = +8.77`, `1/5` sig (`p_M = 0.0845`) vs. **Cross-site:** `M = +20.17`, `5/5` sig (`p_M = 0.0030`) | `p_M = 0.0845` (same-site) vs. `0.0030` (cross-site) |
| **7.3** | **LOFO Real-Language Isolate Stress Test (`60` draws across 6 non-Semitic families, `N <= 447`):** Test I (`omission`) falsely flags held-out Indo-European isolates as Semitic at **30%–60%** (`Latin 6/10`, `Greek 3/10`) | Aggregate isolate FP = **`9/60` (`15.0%` — 3× nominal)** in `omission` (`2/60 = 3.3%` in `plene`) | `60%` Latin / `30%` Greek FP |
| **7.4** | **Synthetic Zero-Morphology Smoking Gun (`N = 447`, `20` reps each):** Pure synthetic gibberish with **zero Semitic grammar**, matched only to LA's CV sign frequencies, falsely passes Test I (`omission`) at **50%–80%** | **S1 Unigram `11/20` (`55%`)**, **S2 Bigram `10/20` (`50%`)**, **S3 Same-Slot Variant `16/20` (`80%`, mean `M = +9.93`)** | `50%–80%` FP (`p_M <= 0.05`) |
| **8.1–8.2** | **Linear B–Calibrated (`LA ↔ LB`) Frozen-Weight `CH ↔ LA` LOOCV:** Zero-tuning transfer retrieves `CH ↔ LA` cognates significantly above chance (`Full 1-to-1`, `k = 29`) and places **3 of 4 Archanes signs + `031=re` in Top 4** (`042=a` #1, `031=re` #1, `095=ra` #1, `052=ne` #4) | `LA↔LB` `MRR = 0.2176` (`Z = +6.01, p = 0.0001`); `CH↔LA` Full `MeanRk = 11.17` (`Z = +2.66, p = 0.0053`, SigLA) / `11.52` (`p = 0.0097`, Kaphtor) | `p = 0.0053` / `0.0097` (10,000 perms) |
| **8.3** | **Arbitration of 3 Ferrara-2022 vs. Davis-2024 Disputes & Goal 26 Meta-Validation:** Davis wins `CH 007 → AB73 (mi)` & `CH 041 → AB54 (wa)`; `CH 028/094 → AB38 (e)` are both weak (`Rank 44/70`); Goal 27 `056=du` & `013=re` confirmed; strong correlation with `goal26_composite` | Zero-leakage `F_joint` vs. `goal26_composite` (`n = 26`): **`r = +0.5053`**, **`rho = +0.4680`** | `p = 0.0040` / `0.0084` |
| **8.4** | **Unmapped CH Discovery Atlas & Chronological Continuity:** `4` unmapped CH signs trigger pure-V initial dominance (`044` `88.8%`, `036` `80.0%`, `046` `72.7%`, `068` `66.7%`); CH aligns more closely with **Protopalatial LA (`MM II–III`)** than `LM IB` (`76.5%–78.5%` win rate), while administrative genre-to-sign allocation diverged | `CH↔LA` Protopalatial `0.809` vs. `LM IB` `0.774` (`200` size-eq reps); support transfer null (`all p >= 0.247`) | `78.5%` Proto win; support `p >= 0.247` |

---

## 2. Back-Applicability Register (Updates to Branches 1–6 & V3R1T4S Issue #373)

1. **CRITICAL UPDATE to Branch 3 (`kaphtor` v1.3.2 Audit) & Issue #373 Public Write-Up:**
   - In our Branch 3 report and Issue #373 comment, we carefully noted that **Test I (`omission` mode)** was the *one* remaining statistically significant Semitic signal in `kaphtor` v1.3.2 (`5/5` seeds on edge-intact SigLA, `p_M = 0.0071`), flagging it as an unexplained open signal.
   - **Branch 7 now closes that gap decisively:** Test I's `winner == semitic` + `p_M <= 0.05` gate is **severely miscalibrated** for open-CV isolates (`15%` overall real-isolate FP, `60%` on held-out Latin, `30%` on held-out Greek, and **`50%–80%` FP on zero-morphology synthetic gibberish matched only to Linear A's raw CV sign frequencies**). Because Kaphtor's consonant-series permutation holds pure vowels fixed and tests only against shuffled consonants, raw Linear A word-edge phonotactics (`P_init`/`P_final`) already pass Test I with zero grammar.
   - **Actionable note for Issue #373:** Worth posting as a concise addendum once ready — it strengthens Branch 3's conclusion from "5 of 6 tests fail, Test I `omission` remains open" to **"all 6 audited channels fail fair calibration, including Test I `omission`."**

2. **Direct Back-Application to Branch 4B.3 (Same-Site vs. Cross-Site Pairs):**
   - Branch 4B.3 proved that Linear A's edge-intact stem-containment pairs co-occur at the **same site** (`57.1%` vs. `43.7%`, `p = 0.0090`) without shifting syntactic slot.
   - Branch 7.2(d) now reveals the flip side: when you restrict Test I to those **genuine same-site pairs**, Semitic **fails significance (`1/5` seeds, `p_M = 0.0845`, `M = +8.77`)** — sitting squarely inside the S3 zero-morphology null (`M = +9.93`). Roughly **70% of Test I's Linear A margin (`+20.17`, `5/5` sig)** came from **cross-site substring collisions**!

3. **Direct Back-Application to Branch 4C (Aegean Initial-Vowel Universal & `CH ↔ LA` Alignment):**
   - Branch 4C proved pure vowels (`A`, `I`) are 80–94% word-initial across Aegean CV scripts (`CH_042 = 89.2%`, `LA AB08 = 94.3%`). Branch 7.2(a)–(b) shows that removing pure-vowel prefixes cuts Linear A's Test I margin by **57%** while leaving Linear B → Greek untouched (`5/5`, `+429.00`), and fixing Kaphtor's vowel-fixed permutation rescues Linear B Greek in `plene` (`2/5 → 5/5`) while weakening LA Semitic.
   - Meanwhile, Branch 8.2 upgrades Branch 4C's global `CH ↔ LA` correlation (`pos_r = +0.315, p = 0.0085`) into a **strict frozen-weight LOOCV sign retriever** (`MeanRk p = 0.0053`), recovering 3 of 4 Archanes signs + `031=re` in the Top 4 out of 29.

4. **Direct Back-Application to Branch 5.3 (Protopalatial → Neopalatial Shift):**
   - Branch 5.3 documented a clean chronological sign-inventory gradient from Protopalatial (`MM II–III`) → `LM IA` → `LM IB` (`Jaccard 0.4176 > 0.3815 > 0.2843`). Branch 8.4 independently corroborates this from an external script: **Cretan Hieroglyphic aligns more closely with Protopalatial Linear A (`MM II–III`) and Mallia/Phaistos than with Neopalatial `LM IB` Linear A (`76.5%–78.5%` win rate across `200` size-equalized draws)**.

5. **Direct Back-Application to Branches 4A, 5.1, and 6.1 (Seals, Nodules & Unmapped `A3xx` Signs):**
   - Branch 8.4 finds a clean **null on administrative support transfer** (`p >= 0.247`), proving that while phonetic/positional sign values transferred from CH to LA, **administrative genre-to-sign allocation reorganized** between CH seal-prism formulas and LA's nodule/roundel countermark system (Branch 4A.2/5.1).
   - Several unmapped high-frequency CH signs map structurally onto the exact unmapped Linear A `A3xx` signs that surfaced in Branches 4A/5/6 (`CH 044` & `046` → `A306`/`*188`; `CH 053` & `023` → `AB56`/`*301`), providing concrete paleographic targets for future visual/plate inspection.
