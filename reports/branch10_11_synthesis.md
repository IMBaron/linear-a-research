# Branches 10 & 11 Synthesis — Null-Calibrated Morphological Segmentation, Overlay-Free Paleography & FMV-2021 Audit

- **Completed (UTC):** `2026-12-04`
- **Firewall:** 100% pure Python 3.13 stdlib (+ PowerShell `System.Drawing.Bitmap` for PNG pixel extraction in Branch 11), deterministic `seed = 20261203`, zero semantic leakage.
- **Detailed Workstream Ledgers:**
  - **Branch 10 (Null-Calibrated MDL, Harris & Kober 2×2 Segmentation):** [branch10_morph_segmentation.md](branch10_morph_segmentation.md) · [branch10_morph_segmentation.json](branch10_morph_segmentation.json) · Script: `branch10_morph_segmentation/morph_segmentation.py`
  - **Branch 11 (Overlay-Free Paleography & FMV-2021 Merger Audit):** [branch11_clean_paleography.md](branch11_clean_paleography.md) · [branch11_clean_paleography.json](branch11_clean_paleography.json) · Script: `branch11_clean_paleography/clean_paleography.py`

---

## 1. Headline Discoveries

| Workstream | Discovery | Key Statistic | Exact `p`-Value |
|---|---|---|---|
| **10.1–10.3** | **Linear B Size-Matched Positive Control Crushes Both S1 & S2 Nulls:** Harris `H_pred(2)`, 2-part MDL, and Kober 2×2 squares all fire decisively on real Mycenaean Greek at Linear A's exact size (`N = 620` & `447`) | `LB N=620`: Harris `H_pred(2) Z_S2 = +7.62`; MDL `2.501 b/w` (`Z_S2 = +3.76`); Kober **`75` squares (`20` `2+2`, `Z_S2 = +8.84`)** | `p_S2 = 0.0050` (200 nulls) |
| **10.1–10.3** | **Linear A Administrative & CH Collapse Completely to S2 Bigram Phonotactics:** Beats S1 (`Z_S1 = +5.63 to +6.42`), but vanishes against entropy-matched S2 across Harris, MDL, and Kober squares | `LA_SigLA_All`: MDL `1.895 b/w` (`Z_S2 = +0.83`), Kober `14` squares (`Z_S2 = -1.77`); `CH`: MDL `Z_S2 = -0.87`, Kober `7` (`Z_S2 = -0.83`) | `p_S2 = 0.2289` / `0.9900` / `0.8109` |
| **10.1–10.3** | **Linear A Votive / Libation (`N = 79`) Is the ONLY LA Subcorpus with True S2-Surviving Morphology:** Driven by the canonical circumfixal paradigm `{a-/ja-} + sa-sa-ra + {∅/-me/-ma}` | `FwdPeak% = 25.0%` (`Z_S2 = +2.84`); MDL `1.715 b/w` (**`Z_S2 = +1.88`**); Kober `{a/ja} × {sa-sa-ra / sa-sa-ra-me}` (`Z_S1 = +3.02`) | **`p_S2 = 0.0398`** (MDL) |
| **11.1** | **Corpus-Scale Proof of Astra's Visual Bug (`3,530` plates, `16,671` boxes) vs. Clean `sigla.phis.me` PNGs:** **`70.28%`** of all `imagemaps.js` boxes overlap a neighbor (`84.58%` of multi-box plates), vs. **`101/101`** clean SigLA PNGs with **`0.0%`** overlap | `Inscription.jpg`: `76.75%` boxes overlapping (`89.66%` multi-box); `Facsimile.jpg`: `64.14%` (`79.91%` multi-box) | Exact corpus census |
| **11.2** | **Graphic Arbitrariness + Duplicate SigLA Exemplar Catch (`101` signs / `5,050` pairs):** Visual shape does NOT correlate with word-positional phonology; fractions are mutually anti-confusable (`1` frac–frac pair in Top 5%); flagged `A311 ↔ A606` identical tracing (`cos = 1.000`) on `KH Wc 2047` | Mantel visual vs. positional (`n = 56`): `r = -0.0172, Z = -0.350` | `p = 0.7595` (5,000 perms) |
| **11.3** | **FMV-2021 Sign Mergers Improve EVERY Branch 8 `CH ↔ LA` LOOCV Suite Monotonically:** `Full 1-to-1 (LA_SigLA)` crosses `p < 0.05` on MRR, rehabilitates Ferrara's `CH 037`, eliminates `CH 094`, and prunes false pure-V flags on `CH 046` & `068` | `Full 1-to-1 (SigLA, k=30)`: `MRR p: 0.0673 → 0.0488`, `MeanRk p: 0.0053 → 0.0044`; `FMV HIGH MeanRk p: 0.0230 → 0.0140` | **`p = 0.0488`** (MRR) / **`0.0044`** (MeanRk) |

---

## 2. Back-Applicability Updates (Branches 1, 2, 3, 4, 6, 7, 8)

1. **To Branches 1B, 3, 4B.3 & 7 (Why Linear A Administrative Morphology Keeps Failing Held-Out & Null Tests):** Branch 10 proves quantitatively that **Administrative Linear A (and CH)** carries **zero excess MDL compression or Kober 2×2 square density above entropy-matched bigram phonotactics (`S2`)**, while size-matched Linear B Greek crushes `S2` by `+3.8` to `+8.8` sigma. Only **Votive/Libation Linear A** (`{a-/ja-} + sa-sa-ra + {∅/-me/-ma}`) survives `S2` (`p = 0.0398`). Administrative Linear A behaves overwhelmingly like an inventory of personal names, toponyms, and commodity tags rather than inflected verbal/nominal clauses.
2. **To Branch 8 (Standardizing on FMV-2021 Mergers for CH):** Adopting Ferrara, Montecchi & Valério (2021)'s `23` `merged_from` rules improves all 4 LOOCV suites monotonically (`Full 1-to-1 SigLA` MRR crosses `p = 0.0488`), lifts `CH 037_merged` (`n = 2 → 6`) past Davis's `CH 041` on SigLA (`0.451` vs. `0.365`, though unmapped `CH 060` remains #1 at `0.798`), removes `CH 094` (absorbed into `037`), and prunes false pure-V initial flags on `CH 046` and `CH 068` (leaving `CH 044` [`88.8%`] and `CH 036` [`80.0%`] as the two clean high-frequency initial-dominant unmapped CH signs).
3. **To Issue #373 / Astra's Vision Pipeline & Branches 2/4A/6:** `lineara_imagemaps.js` has `70.28%` box-level overlap across `3,530` plates—quantitatively proving why `sigla.phis.me` per-sign PNGs (`101/101` verified, `0.0%` overlap) are the right foundation for any visual paleography work, with one explicit guardrail (`A311` and `A606` share an identical tracing on `KH Wc 2047`).
