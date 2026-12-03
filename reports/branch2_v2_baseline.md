# Branch 2 v2 — Columnar, Multi-Face & Per-Numeral Preservation Baseline

- **Created (UTC):** `2026-12-03T08:18:43Z`
- **KU-RO / PO-TO-KU-RO documents found:** `35` (`45` v2 sections)
- **Strictly preserved sections (V3R1T4S criterion 1):** `15` (`3` fraction-dependent, `12` integer-only)
- **All fraction-dependent sections (incl. damaged):** `10`
- **Header-word-only damage sections (preserved numerals/fractions):** `5` (HT104#sec1, HT119#sec1, HT25b#sec2, HT94a#sec1, HT9b#sec1)

## Baseline Closure Counts (Exact `fractions.Fraction`)

| Baseline | All Closing | Strictly Preserved Closing | SP Fraction-Dep Closing | SP Fraction-Dep Non-Closing | SP Integer-Only Closing |
|---|---:|---:|---:|---:|---:|
| `corazza_H32_A36` | 13/45 | 9/15 | 2/3 | 1/3 | 7/12 |
| `corazza_H36_A32` | 13/45 | 9/15 | 2/3 | 1/3 | 7/12 |
| `corazza_H16_A24` | 13/45 | 9/15 | 2/3 | 1/3 | 7/12 |
| `bennett_1950` | 13/45 | 9/15 | 2/3 | 1/3 | 7/12 |

## All Strictly Preserved Sections (`strictly_preserved=True`)

| Section | Type | Frac-Dep? | Header-Only Dmg? | Fractions | Total | Corazza H16/A24 Sum (Δ) | Closes? |
|---|---|---|---|---|---|---|---|
| `HT104#sec1` | `flat` | `True` | `True` | `J` | `95` | `95 (Δ=0)` | `True` |
| `HT116a+b#col_*304` | `multi_face_columnar` | `False` | `False` | `—` | `15` | `15 (Δ=0)` | `True` |
| `HT117a#sec1` | `flat` | `False` | `False` | `—` | `10` | `10 (Δ=0)` | `True` |
| `HT118#col_main` | `columnar` | `False` | `False` | `—` | `30` | `35 (Δ=-5)` | `False` |
| `HT119#sec1` | `flat` | `False` | `True` | `—` | `160` | `159 (Δ=1)` | `False` |
| `HT123+124a#col_OLIV` | `columnar` | `True` | `False` | `J` | `93+J` | `187/2 (Δ=0)` | `True` |
| `HT25b#sec2` | `flat` | `False` | `True` | `—` | `52` | `52 (Δ=0)` | `True` |
| `HT88#sec1` | `flat` | `False` | `False` | `—` | `6` | `39 (Δ=-33)` | `False` |
| `HT89#sec1` | `flat` | `False` | `False` | `—` | `87` | `87 (Δ=0)` | `True` |
| `HT94a#sec1` | `flat` | `False` | `True` | `—` | `110` | `111 (Δ=-1)` | `False` |
| `HT94b#sec1` | `flat` | `False` | `False` | `—` | `5` | `5 (Δ=0)` | `True` |
| `HT9a#sec1` | `flat` | `True` | `False` | `E,J,JE` | `31+JE` | `31 (Δ=3/4)` | `False` |
| `HT9b#sec1` | `flat` | `False` | `True` | `—` | `24` | `24 (Δ=0)` | `True` |
| `ZA15b#sec1` | `flat_commodity_tagged` | `False` | `False` | `—` | `78` | `3 (Δ=75)` | `False` |
| `HT122#grand_total` | `multi_face_grand_total` | `False` | `False` | `—` | `97` | `97 (Δ=0)` | `True` |

## All Fraction-Dependent Sections (Strict & Damaged)

| Section | Type | Strictly Preserved? | Fractions | Total | H16/A24 Sum (Δ) | H32/A36 Δ | H36/A32 Δ | Bennett Δ |
|---|---|---|---|---|---|---|---|---|
| `HT104#sec1` | `flat` | `True` | `J` | `95` | `95 (Δ=0)` | `0` | `0` | `0` |
| `HT123+124a#col_OLIV` | `columnar` | `True` | `J` | `93+J` | `187/2 (Δ=0)` | `0` | `0` | `0` |
| `HT123+124a#col_*308` | `columnar` | `False` | `A,E,H,JE` | `25+H` | `607/24 (Δ=-11/48)` | `-71/288` | `-73/288` | `-11/48` |
| `HT123+124a#col_KI-RO` | `columnar` | `False` | `JE,X` | `6` | `8/3 (Δ=10/3)` | `10/3` | `10/3` | `10/3` |
| `HT123+124b#sec1` | `flat` | `False` | `A,E,F,J,JE,L2` | `20` | `1723/60 (Δ=-523/60)` | `-3133/360` | `-1393/160` | `-35/4` |
| `HT13#sec1` | `flat` | `False` | `J` | `130+J` | `131 (Δ=-1/2)` | `-1/2` | `-1/2` | `-1/2` |
| `HT131b#sec1` | `flat` | `False` | `J` | `452+J` | `32 (Δ=841/2)` | `841/2` | `841/2` | `841/2` |
| `HT46a#sec1` | `flat` | `False` | `J` | `43+J` | `1 (Δ=85/2)` | `85/2` | `85/2` | `85/2` |
| `HT9a#sec1` | `flat` | `True` | `E,J,JE` | `31+JE` | `31 (Δ=3/4)` | `3/4` | `3/4` | `3/4` |
| `HT131#grand_total` | `multi_face_grand_total` | `False` | `J,JE` | `452+J` | `2121/4 (Δ=-311/4)` | `-311/4` | `-311/4` | `-311/4` |

## Multi-Face `PO-TO-KU-RO` Grand Totals (`HT 122a+b`, `HT 131a+b`)

| Tablet | Total | Method (i) `KU-RO` Subtotals a+b | Method (i-b) Subtotals + Trailing (`KU-DA 1`) | Method (ii) All Raw Items a+b |
|---|---|---|---|---|
| `HT 122` (HT122a+HT122b) | `97` | `sum=96, Δ=1 (closes=False)` | `sum=97, Δ=0 (closes=True)` | `n=22, sum=38, Δ=59 (closes=False)` |
| `HT 131` (HT131a+HT131b) | `452+J` | `N/A (no KU-RO subtotals)` | `N/A` | `n=7, sum=2121/4, Δ=-311/4 (closes=False)` |

## Two-Face `KU-RO` Tablet Wrap-Around Audit

| Tablet | Faces | Section | Type | Own-Face Δ (Closes?) | Wrap a+b Δ (Closes?) | Verdict |
|---|---|---|---|---|---|---|
| `HT 110` | `HT110a/HT110b` | `HT110a#sec1` | `flat` | `79` (`False`) | — | `own_face_nonclosing` |
| `HT 116` | `HT116a/HT116b` | `HT116a+b#col_GRA` | `multi_face_columnar` | `-9` (`False`) | `-156` (`False`) | `wraps_from_face_a (columnar)` |
| `HT 116` | `HT116a/HT116b` | `HT116a+b#col_*304` | `multi_face_columnar` | `0` (`True`) | `-147` (`False`) | `wraps_from_face_a (columnar, closes)` |
| `HT 116` | `HT116a/HT116b` | `HT116a+b#col_OLE` | `multi_face_columnar` | `-1` (`False`) | `-148` (`False`) | `wraps_from_face_a (columnar)` |
| `HT 117` | `HT117a/HT117b` | `HT117a#sec1` | `flat` | `0` (`True`) | — | `own_face_closes` |
| `HT 11` | `HT11a/HT11b` | `HT11a#sec1` | `flat` | `4` (`False`) | — | `own_face_nonclosing` |
| `HT 11` | `HT11a/HT11b` | `HT11b#sec1` | `flat` | `0` (`True`) | `-25` (`False`) | `own_face_closes` |
| `HT 122` | `HT122a/HT122b` | `HT122a#sec1` | `flat` | `9` (`False`) | — | `own_face_nonclosing` |
| `HT 122` | `HT122a/HT122b` | `HT122b#sec1` | `flat` | `50` (`False`) | `27` (`False`) | `own_face_nonclosing` |
| `HT 122` | `HT122a/HT122b` | `HT122b#sec2` | `flat` | `97` (`False`) | `74` (`False`) | `grand_total_spans_a+b` |
| `HT 123+124` | `HT123+124a/HT123+124b` | `HT123+124a#col_OLIV` | `columnar` | `0` (`True`) | — | `own_face_closes` |
| `HT 123+124` | `HT123+124a/HT123+124b` | `HT123+124a#col_*308` | `columnar` | `-11/48` (`False`) | — | `own_face_nonclosing` |
| `HT 123+124` | `HT123+124a/HT123+124b` | `HT123+124a#col_KI-RO` | `columnar` | `10/3` (`False`) | — | `own_face_nonclosing` |
| `HT 123+124` | `HT123+124a/HT123+124b` | `HT123+124b#sec1` | `flat` | `-523/60` (`False`) | `-9187/40` (`False`) | `own_face_nonclosing` |
| `HT 127` | `HT127a/HT127b` | `HT127b#sec1` | `flat_commodity_tagged` | `143` (`False`) | `141` (`False`) | `own_face_nonclosing` |
| `HT 127` | `HT127a/HT127b` | `HT127b#sec2` | `flat` | `0` (`True`) | `-2` (`False`) | `own_face_closes` |
| `HT 131` | `HT131a/HT131b` | `HT131b#sec1` | `flat` | `841/2` (`False`) | `-311/4` (`False`) | `grand_total_spans_a+b` |
| `HT 25` | `HT25a/HT25b` | `HT25b#sec1` | `flat` | `16` (`False`) | `8` (`False`) | `wraps_from_face_a (damaged/partial)` |
| `HT 25` | `HT25a/HT25b` | `HT25b#sec2` | `flat` | `0` (`True`) | `-8` (`False`) | `own_face_closes` |
| `HT 27` | `HT27a/HT27b` | `HT27a#sec1` | `flat` | `13` (`False`) | — | `own_face_nonclosing` |
| `HT 46` | `HT46a/HT46b` | `HT46a#sec1` | `flat` | `85/2` (`False`) | — | `own_face_nonclosing` |
| `HT 85` | `HT85a/HT85b` | `HT85a#sec1` | `flat` | `0` (`True`) | — | `own_face_closes` |
| `HT 94` | `HT94a/HT94b` | `HT94a#sec1` | `flat` | `-1` (`False`) | — | `own_face_nonclosing` |
| `HT 94` | `HT94a/HT94b` | `HT94b#sec1` | `flat` | `0` (`True`) | `-7075/48` (`False`) | `own_face_closes` |
| `HT 9` | `HT9a/HT9b` | `HT9a#sec1` | `flat` | `3/4` (`False`) | — | `own_face_nonclosing` |
| `HT 9` | `HT9a/HT9b` | `HT9b#sec1` | `flat` | `0` (`True`) | `-31` (`False`) | `own_face_closes` |
| `PH (?)31` | `PH(?)31a/PH(?)31b` | `PH(?)31a#sec1` | `flat_commodity_tagged` | `-4` (`False`) | — | `own_face_nonclosing` |
| `ZA 15` | `ZA15a/ZA15b` | `ZA15b#sec1` | `flat_commodity_tagged` | `75` (`False`) | `-35/2` (`False`) | `own_face_nonclosing` |
