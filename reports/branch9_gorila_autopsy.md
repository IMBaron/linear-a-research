# Branch 9 — Physical GORILA Plate Autopsy (`HT 9a`, `HT 123+124a`, `HT 123+124b`)

- **Completed (UTC):** `2026-12-04`
- **Source Plates:** `6` pinned GORILA Vol. 1 facsimiles & inscription photographs from `mwenge/lineara.xyz@9c81beba669a4ffec3f5b29d4e7748d02c060eff` (`branch9_gorila_autopsy/PLATE_MANIFEST.json`), inspected at full resolution and via generous wide-margin 2.5× lossless PNG crops (zero `imagemaps.js` tight bounding boxes).
- **4-Edition Alignment Dump:** `branch9_gorila_autopsy/editions_alignment.json` (cross-checking `lineara.xyz`, `Navarre-AI`, `Kaphtor`, and `SigLA` with `sign['variant']` properly preserved).

---

## 1. Executive Verdicts

| Tablet | GORILA Ref | Branch 2 Question | Visual Autopsy Verdict | Impact on Branch 2 (`13/45` Closures) |
|---|---|---|---|---|
| **`HT 9a`** | Vol. 1, p. 18 ([CEFAEL `sp=54`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=54)) | Why does this strictly preserved fraction tablet miss by `Δ = +3/4` (`31` vs. `31+JE`)? | **100% intact tablet, zero damage/erasures, zero unrecorded marks.** All 4 digital editions match the GORILA facsimile & photo stroke-for-stroke. **`Δ = +3/4` is a genuine ancient Minoan scribal arithmetic error** (likely double-counting Row 1's stacked `JE = 3/4` or mis-carrying `3/4 + 1/2 + 1/2 + 1/4 = 2`). | **Unchanged** (no fraction-table tweak can fix `HT 9a` without breaking `HT 104` & `HT 123+124a#col_OLIV`) |
| **`HT 123+124a`** | Vol. 1 ([CEFAEL `sp=246`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246)) | Does `*308` row 2 (Line 3/4) read **`8 JE`** (`lineara.xyz`/`Navarre`/`Kaphtor`) or **`8 E`** (`SigLA` pos 16)? | **Genuine unlogged discrepancy — GORILA matches `SigLA` (`8 E`):** Right under the `8` (`|||| / ||||`) at the horizontal fracture line, GORILA visibly draws **only a single `7`-shaped `E` (`𐝃`, `A704`)** with stippled fracture damage touching its upper-left corner; **no `J` (`L`-chevron) stroke is visible** (contrast with intact `J+E` on Lines 5 and 7). Central through-hole cuts `4 A[` (Line 5), and right-edge break cuts `]25 H` (Line 8). | **Unchanged** (`8 JE` gives `Δ = -11/48`, `8 E` gives `Δ = +13/48` under `H16/A24`; column is genuinely damaged) |
| **`HT 123+124b`** | Vol. 1 ([CEFAEL `sp=248`](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=248)) | Does `TU-PA-DI-DA` read **`J + L2`** (`lineara.xyz`/`Navarre`/`Kaphtor`) or **`J + L`** (`SigLA` pos 20)? | **Back-Application to Branch 2 — 100% 4-edition agreement (`J + L2`):** GORILA clearly draws intact **`J` (`𐝆`) + `L2` (`𐝉`)** on Line 4 left. Inspecting raw `kaphtor_sigla_db.json` shows `SigLA HT 123b` pos 20 **already encodes `{'code':'A709','name':'L','variant':'2','sign_id':'A709-2'}`** (`L2`); Branch 2's parser had omitted `sign['variant']`. Central through-hole cuts Lines 4–5, and Line 6 ends with `KU-RO 20` + `KI-RO 5` (`20 + 5 = 25`). | **Unchanged** (revises Branch 2's unlogged discrepancy count from **`2` → `1`**) |

---

## 2. Plate-by-Plate Visual Autopsy

### 2.1 `HT 9a` — Confirmed Ancient Scribal Error (`Δ = +3/4`)
- **Plates inspected:** `HT9a-Facsimile.jpg` (`268 × 437 px`, SHA-256 `d8099481f815...`), `HT9a-Inscription.jpg` (`408 × 572 px`, SHA-256 `5bd1c240302c...`), plus 2.5× wide-margin crops (`HT9a_fac_lines1_3.png`, `HT9a_fac_lines4_6.png`).
- **Line-by-line visual verification (GORILA Facsimile + Photo):**
  - **Line 1:** `SA-RO · TI · VINa ·` — header completely intact.
  - **Line 2:** `PA-DE ·` **`5`** (`|||` over `||`) + **`J`** (`L`-angle) stacked directly above **`E`** (`7`-hook) [`5 3/4`], followed by `KA-TU-`.
  - **Line 3:** **`10`** (`-`) + `DI-NA-U` + **`4`** (`||` over `||`) + `QE-PU`.
  - **Line 4:** **`2`** (`|` over `|`) + `WI-DI-NA` + **`2`** (`|` over `|`) + **`J`** (`L`-angle) [`2 1/2`] + `A-`.
  - **Line 5:** `TE-RA` + **`2`** (`|` over `|`) + **`J`** (`L`-angle) [`2 1/2`] + `PA-JA-`.
  - **Line 6:** **`4`** (`||` over `||`) + **`E`** (`7`-hook) [`4 1/4`] + **`KU-RO`** + **`30`** (`===`) + **`1`** (`|`) + **`J`** (`L`-angle) stacked directly above **`E`** (`7`-hook) [**`31 3/4`**].
- **Exact arithmetic:** Integers `5 + 10 + 4 + 2 + 2 + 2 + 4 = 29`; Fractions `3/4 + 1/2 + 1/2 + 1/4 = 2`; True sum = **`31`** vs. written **`31 + 3/4`** (`Δ = +3/4`). Zero breaks, erasures, or faint stray strokes appear on any integer entry (`10`, `4`, `2`) or on the `KU-RO` total.

### 2.2 `HT 123+124a` — Confirmed Unlogged Discrepancy (`SigLA 8 E` vs. `lineara.xyz`/`Navarre` `8 JE`)
- **Plates inspected:** `HT123+124a-Facsimile.jpg` (`350 × 601 px`, SHA-256 `84521448ae9c...`), `HT123+124a-Inscription.jpg` (`385 × 641 px`, SHA-256 `5fb2ecfb1a13...`), plus 2.5× wide-margin crops (`HT123a_fac_lines2_5.png`, `HT123a_ins_lines2_5.png`).
- **Discrepancy locus (Line 3 right edge, `*308` row 2):**
  - Line 3 reads `VINa`, `OLIV 31 J` (`••• |` + `J` below `|`), **`*308`** (`𐙜`), **`8`** (`||||` over `||||`).
  - Directly beneath the right half of `8`, straddling the horizontal fracture crack between Lines 3 and 4, GORILA draws **a single `7`-shaped hook (`E` = `𐝃`, `A704`)** with stippled damage on its upper-left shoulder. No `J` (`L`-chevron) stroke is drawn or visible in the inscription photograph.
  - Contrast with the two intact `J + E` sequences on the same face: Line 5 (`KI-RO J E`, clearly drawn side-by-side as `L`-chevron + `7`-hook) and Line 7 (`KI-RO JE`, clearly drawn as a stacked/ligatured `JE` just left of `KU-RO`).
  - **Damage confirmation on `*308` column:** Line 5 left shows `4 A[` (`*308 4 A`) cut directly by the large triangular through-hole (hatched in facsimile, open hole in photo), and Line 8 right shows `KU-RO` followed by a stippled break right next to the `20` dots (`]25 H`).
- **Upstream errata diagnosis (ready to file against `mwenge/lineara.xyz` / `Navarre-AI/linear-a`):** Flag `HT 123+124a` Line 3–4 (`*308` row 2) as reading `8 E[` (or `8 E`, matching GORILA Vol. 1 `sp=246` and `SigLA` pos 16 `A704`) rather than unbroken `8 JE` (`𐝕`), noting the horizontal fracture touching the upper-left corner of `E`.

### 2.3 `HT 123+124b` — Confirmed 4-Edition Agreement (`J + L2`) & Back-Application to Branch 2
- **Plates inspected:** `HT123+124b-Facsimile.jpg` (`361 × 648 px`, SHA-256 `fa77eb99a217...`), `HT123+124b-Inscription.jpg` (`379 × 649 px`, SHA-256 `a0899a05431f...`), plus 2.5× wide-margin crop (`HT123b_fac_lines3_6.png`).
- **Visual verification:**
  - Line 4 left clearly shows intact **`J` (`𐝆`) + `L2` (`𐝉`)** after `TU-PA-DI-DA` (Line 3 right).
  - In `kaphtor_sigla_db.json`, `HT 123b` pos 19 is `A707 (J)` and pos 20 is `{'code':'A709','name':'L','variant':'2','sign_id':'A709-2'}` (`L2`). All four digital editions (`lineara.xyz`, `Navarre-AI`, `Kaphtor`, `SigLA`) therefore **agree 100%** on `HT 123+124b`.
  - Lines 4–5 are cut by the same central through-hole as Face `a`, and Line 6 records **`KU-RO 20`** (`••`) immediately followed by **`KI-RO 5`** (`|||` / `||`), confirming both physical damage and a `KU-RO` + `KI-RO` deficit summary structure.

---

## 3. Back-Applicability Update to Branch 2 & Issue #373
- **Correction to Branch 2 (`reports/branch2_v2_audit_and_solver.md`):** Revises the count of genuine unlogged SigLA vs. `lineara.xyz`/Navarre fraction discrepancies on `KU-RO` tablets from **`2` down to `1`** (`HT 123+124a` `*308` row 2 `8 E` vs. `8 JE`), after catching that `SigLA HT 123b` pos 20 encodes `L2` via `variant: '2'` (`A709-2`).
- **Confirmation of Branch 2 core conclusions:** `HT 9a` (`Δ = +3/4`) is visually confirmed as a genuine ancient scribal arithmetic error on an intact tablet, and Branch 2's baseline closure count (**`13/45` all**, **`9/15` strictly preserved**, **`2/3` SP fraction-dependent**) remains **100% unchanged**.
