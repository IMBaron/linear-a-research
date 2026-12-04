# Upstream Epigraphic Errata Note: `HT 123+124a` Line 3–4 (`*308` Row 2: `8 E[` vs. `8 JE`) & SigLA `A311`/`A606` Exemplar Note

> **Target Repositories:** `mwenge/lineara.xyz` (`LinearAInscriptions.js`) and `Navarre-AI/linear-a` (`linear_a/data/corpus.json` / `contested.json`), plus a minor data-hygiene note for `sigla.phis.me` (`A311` vs. `A606`).
> **Pinned Snapshots Audited:** `Navarre-AI/linear-a@f787aebaefc328be5ae04bc4f53a538a5e7530b4`, `mwenge/lineara.xyz@9c81beba669a4ffec3f5b29d4e7748d02c060eff`, `plasma-ai/kaphtor@4bab6316c2955a9bab967d970425eaf7aa7e5aa0`.

---

## 1. Unlogged Fraction Discrepancy on `HT 123+124a` (GORILA Vol. 1, CEFAEL `sp=246`)

- **Tablet & Locus:** `HT 123+124a`, Line 3–4 right edge (`*308` column, row 2, immediately following `VINa OLIV 31 J *308 8`).
- **Edition Disagreement (absent from `Navarre-AI` `ERRATA.md`, `corrections.json`, and `contested.json`):**
  - `mwenge/lineara.xyz`, `Navarre-AI/linear-a`, and `plasma-ai/kaphtor` encode unbroken **`8 JE`** (`𐄎 𐝕`, i.e., `8 + 3/4`).
  - `SigLA` (`HT 123a`, position 16) encodes **`8 E`** (`A704`, `certain = True`, no `A707` `J` sign).
- **Physical Plate Autopsy (`HT123+124a-Facsimile.jpg` & `HT123+124a-Inscription.jpg`, [CEFAEL GORILA Vol. 1 `sp=246`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246)):**
  - Directly beneath the right half of `8` (`||||` over `||||`), straddling the horizontal fracture line between Lines 3 and 4, GORILA draws **only a single `7`-shaped `E` (`𐝃`, `A704`)** with stippled fracture damage touching its upper-left corner.
  - **No `J` (`L`-chevron) stroke is drawn in the facsimile or visible in the photograph** — in sharp contrast to the two intact `J + E` occurrences on the same face (Line 5 `KI-RO J E` drawn side-by-side; Line 7 `KI-RO JE` drawn stacked/ligatured left of `KU-RO`).
- **Arithmetic Context:** Under Corazza `H16/A24`, the `*308` column does not close under either reading (`8 JE` gives `Δ = -11/48`; `8 E` gives `Δ = +13/48`), which is expected because the same column is physically damaged by the central through-hole on `4 A[` (Line 5) and the broken right edge on `]25 H` (Line 8).
- **Suggested Action:** Log `HT 123+124a` Line 3–4 (`*308` row 2) in `contested.json` / `ERRATA.md` and verify whether `8 E[` (or `8 E`, matching GORILA & SigLA pos 16) should replace unbroken `8 JE`.

*(Note: A second apparent discrepancy on `HT 123+124b` `TU-PA-DI-DA` [`J+L2` vs. `J+L`] was resolved as a 100% 4-edition agreement once `SigLA` `HT 123b` pos 20's `variant: '2'` [`sign_id: 'A709-2'`] is read.)*

---

## 2. Minor Visual-Dataset Hygiene Note (`sigla.phis.me` / `kaphtor_sigla_sign_map.json`)

- Automated `24 × 24` visual similarity testing across `101` clean `sigla.phis.me` sign PNGs flagged an **exact duplicate exemplar image (`cos = 1.0000, IoU = 1.0000`)** served for both **`A311`** and **`A606`** (`*301+*311`), both referencing the identical tracing from roundel `KH Wc 2047`. Downstream paleographic vision pipelines should deduplicate or substitute a distinct `A311` exemplar before training sign classifiers.
