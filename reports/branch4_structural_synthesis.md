# Branch 4 Synthesis — Cross-Script Structural & Distributional Induction

- **Completed (UTC):** `2026-12-03`
- **Firewall:** 100% language-free and zero semantic leakage (strictly epigraphic corpora, SigLA structural positions/seals, and published paleographic sign correspondences; pure Python 3.13 stdlib, deterministic seed `20261203`).
- **Detailed Workstream Ledgers:**
  - **4A (Distributional Roles & CMS Seal Atlas):** [branch4a_distributional_roles.md](branch4a_distributional_roles.md) · [branch4a_distributional_roles.json](branch4a_distributional_roles.json)
  - **4B (Slot Grammar, Admin Syntax & Branch 3 Mystery):** [branch4b_slot_grammar.md](branch4b_slot_grammar.md) · [branch4b_slot_grammar.json](branch4b_slot_grammar.json)
  - **4C (Aegean Triad Cross-Script Alignment & CM Audit):** [branch4c_cross_script.md](branch4c_cross_script.md) · [branch4c_cross_script.json](branch4c_cross_script.json)

---

## 1. Headline Discoveries (All Permutation-Validated)

| Workstream | Discovery | Key Statistic | Exact `p`-Value |
|---|---|---|---|
| **4A.1** | Unsupervised 6-cluster functional role induction predicts held-out masked next-token class (5-fold object-grouped CV) | `52.78%` vs. `44.05%` majority (`+8.73 pp`, recurring); `45.57%` vs. `43.49%` all | `p = 0.0002` (5,000 perms) |
| **4A.2** | **First Systematic Linear A ↔ CMS Seal Motif Atlas (`305` sealed docs):** Same CMS seal strongly predicts identical incised Linear A sign/word within `(site, support)` strata | Within-seal `18.14%` vs. `7.91%` same-stratum (`Z = +9.72`); **`NMI = 0.7055` (`Z = +15.59`)** | `p = 0.0002` (5,000 perms) |
| **4B.1** | **Full Votive Libation-Formula Grammar (`45` aligned docs, `3` cross-`\n` rejoins):** Core `S1→S2→S3→S4→S5→S6` is **100% strictly unidirectional (`35/35`)**, while `S7` (`I-DA-`/`TA-NA-`) is mobile | `H(Slot_{t+1}\|Slot_t) = 0.715` bits (`-1.749` bits); `Z = +7.22` (within-doc) / `+3.20` (slot-order) | `p = 0.0002` / `0.0016` |
| **4B.2** | **Administrative Syntax & Cross-Site Generalization (`421` docs, `5,619` tokens):** 5-state Baum-Welch HMM automatically recovers the 5-stage accounting cycle; `HT`-trained syntax generalizes seamlessly to **`Zakros` (`1.565` vs `1.690` bits/tok, `JSD = 0.064`)** while diverging on `Khania` (`2.042`) & `Phaistos` (`2.248`) | Trigram CV `1.667` vs. `4.049` shuffled (**`Z = -94.11`**) | `p = 0.0005` (2,000 shuffles) |
| **4B.3** | **Branch 3 Test I Mystery Resolved (`93` edge-intact 1-sign stem-containment pairs):** Zero syntactic-slot shift (`all p > 0.11`), yet **`57.1%` same-site co-occurrence vs. `43.7%` random** | `different_site = 42.92%` vs. `56.28% ± 4.97%` (`Z = -2.69`) | `p = 0.0090` (5,000 perms) |
| **4C.2** | **Cross-Script Positional Conservation (`CH ↔ LA > CH ↔ LB`):** Published paleographic cognates preserve `(P_init, P_med, P_final)` significantly between `CH` and `LA` (`CH_042 ↔ AB08(a)` `cos = 0.999`), while `CH ↔ LB` drops to non-significant | `CH↔LA` Full (`k=29`): `pos_r = +0.315, Z = +2.45`; Core FMV 2022 (`k=16`): `pos_r = +0.408` | **`p = 0.0085`** (Full) / **`0.0203`** (Core) vs. `CH↔LB p = 0.053–0.070` |

---

## 2. Structural Insights Connecting All Four Branches
1. **Why Branch 1B's nodule markers (`DA-KA`, `SI-KA`, `I-RA2`) behaved as they did:** The 4A.2 CMS Seal Atlas reveals that `CMS II,6 no. 11` (*man in kilt and man in robe walking left*, Haghia Triada) accounts for `I-RA2` (`7/44`, `p = 7.40e-06`), `DA-KA` (`5/44`, `p = 5.93e-05`), and `SI-KA` (`5/44`, `p = 5.93e-05`)—an administrative sealing-bureau coupling rather than a general morphological suffix rule. Likewise, `lion ↔ O` (`14/34`, lift `8.71×`, `p = 4.18e-15`), `cow licking calf ↔ A606` (`8/12`, `19.73×`, `p = 1.64e-11`), `bird flying right ↔ *301` (`14/22`, `6.28×`, `p = 9.00e-11`), and `waterbird ↔ KU` (`9/9 = 100%`, `p = 6.60e-10`) show tight administrative countermark specialization.
2. **Why Branch 3's Test I (`omission`) survived edge-intactness yet failed syntactic-slot prediction:** Task 4B.3 proves that edge-intact stem-containment pairs (`S` vs. `p+S` / `S+s`) do **not** shift syntactic slot (`doc_initial`, `pre_numeral`, `logo_adjacent`, `votive` all `p > 0.11`), yet co-occur at the **same site** far above chance (`p = 0.0090`)—identifying them as **same-site, same-slot derivational or onomastic variants** rather than slot-governed grammatical inflections.
3. **Why Linear A differs typologically from Linear B (and aligns with Cretan Hieroglyphic):** Size-equalized (`N = 598`) 3-script fingerprints (4C.1) show monotonic word-length growth (`CH 2.66 → LA 2.92–2.96 → LB 3.30`), sharp final-position entropy collapse in Mycenaean Greek `LB` (`H_final = 4.800` vs. `H_med = 5.574`) versus flat final entropy in `LA` (`5.518` vs. `5.498`), and significant positional conservation across `CH ↔ LA` (`p = 0.0085`) that fades on `CH ↔ LB` (`p = 0.0701`).
4. **Methodological caution on Sukhotin's algorithm & Cypro-Minoan `p3`:** Sukhotin's alphabetic vowel-consonant graph fails on Aegean CV syllabaries (`0/5` on `CH`) because pure-V signs are overwhelmingly word-initial (`CH_042` 89.2%, `LA AB08` 94.3%); initial-position dominance is the true pure-vowel signature. Meanwhile, V3R1T4S `cypro-minoan-signary-crossscript.md` `p3` is formally **data-blocked** (`BLOCKED_NO_OPEN_SEQUENCES`) until an open HoChyMin/Ferrara/Valério sequence corpus exists.
