# Branch 2 v2 — Deep `p1` Cross-Edition Audit & `p2`/`p3` Exact-Rational Solver

- **Created (UTC):** `2026-12-03T08:21:00Z`
- **v2 Sections:** `45` total, `15` strictly preserved (`3` fraction-dependent, `12` integer-only)
- **Baseline Closures (all 4 tables identical):** `13/45` all, `9/15` strictly preserved, `2/3` SP fraction-dependent

## 1. `p1` Cross-Edition Discrepancy Audit

- **Non-closing v2 sections audited:** `32`
- **Sections with genuine cross-source or Navarre-contested diffs (excluding compound `JE` vs `J+E` encoding splits):** `13`
- **Sections with exact single-glyph / single-stroke residuals:** `7`
- **Alternative-source closures under baseline values:** `0`

### High-Priority & Discrepancy Table

| Section | SP? | Frac? | Δ (H16/A24) | Diagnostic | Atomic Frac Diff? | Num/TW Diff? | Contested? | GORILA / SigLA URL |
|---|---|---|---|---|---|---|---|---|
| `HT100#sec1` | `False` | `False` | `4` | `—` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=200) |
| `HT102#sec1` | `False` | `False` | `-10` | `exact_single_stroke_integer_delta (-10)` | `False` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=204) |
| `HT104#sec1` | `True` | `True` | `0` | `exact_close (0)` | `False` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=206) |
| `HT110a#sec1` | `False` | `False` | `79` | `—` | `False` | `num=False,tw=False` | `2 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=214) |
| `HT116a+b#col_GRA` | `False` | `False` | `-9` | `—` | `False` | `num=False,tw=True` | `1 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230) |
| `HT116a+b#col_*304` | `True` | `False` | `0` | `exact_close (0)` | `False` | `num=False,tw=True` | `1 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230) |
| `HT116a+b#col_OLE` | `False` | `False` | `-1` | `exact_single_stroke_integer_delta (-1)` | `False` | `num=False,tw=True` | `1 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230) |
| `HT119#sec1` | `True` | `False` | `1` | `exact_single_stroke_integer_delta (1)` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=238) |
| `HT11a#sec1` | `False` | `False` | `4` | `—` | `False` | `num=False,tw=True` | `1 (divider)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=58) |
| `HT122a#sec1` | `False` | `False` | `9` | `—` | `False` | `num=False,tw=True` | `2 (divider,layer-conflict)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=242) |
| `HT122b#sec1` | `False` | `False` | `50` | `—` | `False` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244) |
| `HT122b#sec2` | `False` | `False` | `97` | `—` | `False` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244) |
| `HT123+124a#col_OLIV` | `True` | `True` | `0` | `exact_close (0)` | `True` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246) |
| `HT123+124a#col_*308` | `False` | `True` | `-11/48` | `—` | `True` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246) |
| `HT123+124a#col_KI-RO` | `False` | `True` | `10/3` | `—` | `True` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246) |
| `HT123+124b#sec1` | `False` | `True` | `-523/60` | `—` | `True` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=248) |
| `HT127b#sec1` | `False` | `False` | `143` | `—` | `False` | `num=False,tw=True` | `1 (line)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=254) |
| `HT13#sec1` | `False` | `True` | `-1/2` | `exact_single_fraction_delta (-J=-1/2)` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=62) |
| `HT131b#sec1` | `False` | `True` | `841/2` | `—` | `False` | `num=False,tw=False` | `3 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=262) |
| `HT27a#sec1` | `False` | `False` | `13` | `—` | `False` | `num=False,tw=True` | `4 (lacuna,numeral)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=84) |
| `HT74#sec1` | `False` | `False` | `20` | `exact_single_stroke_integer_delta (20)` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=160) |
| `HT88#sec1` | `True` | `False` | `-33` | `—` | `False` | `num=False,tw=False` | `1 (sign)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=174) |
| `HT94a#sec1` | `True` | `False` | `-1` | `exact_single_stroke_integer_delta (-1)` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=186) |
| `HT9a#sec1` | `True` | `True` | `3/4` | `exact_single_fraction_delta (+JE=3/4)` | `False` | `num=False,tw=False` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=54) |
| `HT122#grand_total` | `True` | `False` | `0` | `exact_close (0)` | `False` | `num=False,tw=True` | `0` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244) |
| `HT131#grand_total` | `False` | `True` | `-311/4` | `—` | `False` | `num=False,tw=False` | `3 (lacuna)` | [GORILA](https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=262) |

### Detailed `p1` Dissection of High-Priority Tablets

- **`HT100#sec1`** (`flat`, SP=`False`, Δ=`4`, diag=`None`):
  - Fractions: `lineara=['E', 'DD', 'J', 'H', 'JE']` vs `sigla=['E', 'D', 'D', 'J', 'H', 'J', 'E']` (atomic diff=`False`, encoding-only split=`True`)
  - Sources & Images: GORILA=`1, p. 176`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=200`, lineara.xyz images=`images/HT100-Inscription.jpg, images/HT100-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT104#sec1`** (`flat`, SP=`True`, Δ=`0`, diag=`exact_close (0)`):
  - Fractions: `lineara=['J', 'J']` vs `sigla=['J', 'J']` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 178`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=206`, lineara.xyz images=`images/HT104-Inscription.jpg, images/HT104-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT116a+b#col_GRA`** (`multi_face_columnar`, SP=`False`, Δ=`-9`, diag=`None`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 192`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230`, lineara.xyz images=`images/HT116b-Inscription.jpg, images/HT116b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=1`
    - Contested (`lacuna`, `open`): `100[ ] > 100 | G I p. 195: 100[ ].`
- **`HT116a+b#col_*304`** (`multi_face_columnar`, SP=`True`, Δ=`0`, diag=`exact_close (0)`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 192`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230`, lineara.xyz images=`images/HT116b-Inscription.jpg, images/HT116b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=1`
    - Contested (`lacuna`, `open`): `100[ ] > 100 | G I p. 195: 100[ ].`
- **`HT116a+b#col_OLE`** (`multi_face_columnar`, SP=`False`, Δ=`-1`, diag=`exact_single_stroke_integer_delta (-1)`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 192`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=230`, lineara.xyz images=`images/HT116b-Inscription.jpg, images/HT116b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=1`
    - Contested (`lacuna`, `open`): `100[ ] > 100 | G I p. 195: 100[ ].`
- **`HT122a#sec1`** (`flat`, SP=`False`, Δ=`9`, diag=`None`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 206`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=242`, lineara.xyz images=`images/HT122a-Inscription.jpg, images/HT122a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=2`
    - Contested (`divider`, `open`): `# | # AB007(di) N:one (lacuna, word divider, lacuna, with two items either side)`
    - Contested (`layer-conflict`, `open`): `pa-ri-ne (position 2: word layer AB053 (ri), glyph layer AB059 (ta)) | pa-ta-ne: AB003 pa, AB059 ta, AB024 ne`
- **`HT122b#sec1`** (`flat`, SP=`False`, Δ=`50`, diag=`None`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 206`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244`, lineara.xyz images=`images/HT122b-Inscription.jpg, images/HT122b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT122b#sec2`** (`flat`, SP=`False`, Δ=`97`, diag=`None`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 206`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244`, lineara.xyz images=`images/HT122b-Inscription.jpg, images/HT122b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT123+124a#col_OLIV`** (`columnar`, SP=`True`, Δ=`0`, diag=`exact_close (0)`):
  - Fractions: `lineara=['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']` vs `sigla=['E', 'X', 'J', 'E', 'X', 'A', 'J', 'E', 'E', 'J', 'E', 'J', 'H']` (atomic diff=`True`, encoding-only split=`False`)
  - Sources & Images: GORILA=`None`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246`, lineara.xyz images=`images/HT123+124a-Inscription.jpg, images/HT123+124a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT123+124a#col_*308`** (`columnar`, SP=`False`, Δ=`-11/48`, diag=`None`):
  - Fractions: `lineara=['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']` vs `sigla=['E', 'X', 'J', 'E', 'X', 'A', 'J', 'E', 'E', 'J', 'E', 'J', 'H']` (atomic diff=`True`, encoding-only split=`False`)
  - Sources & Images: GORILA=`None`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246`, lineara.xyz images=`images/HT123+124a-Inscription.jpg, images/HT123+124a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT123+124a#col_KI-RO`** (`columnar`, SP=`False`, Δ=`10/3`, diag=`None`):
  - Fractions: `lineara=['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']` vs `sigla=['E', 'X', 'J', 'E', 'X', 'A', 'J', 'E', 'E', 'J', 'E', 'J', 'H']` (atomic diff=`True`, encoding-only split=`False`)
  - Sources & Images: GORILA=`None`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=246`, lineara.xyz images=`images/HT123+124a-Inscription.jpg, images/HT123+124a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT123+124b#sec1`** (`flat`, SP=`False`, Δ=`-523/60`, diag=`None`):
  - Fractions: `lineara=['JE', 'J', 'L2', 'A', 'E', 'F']` vs `sigla=['J', 'E', 'J', 'L', 'A', 'E', 'F']` (atomic diff=`True`, encoding-only split=`False`)
  - Sources & Images: GORILA=`None`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=248`, lineara.xyz images=`images/HT123+124b-Inscription.jpg, images/HT123+124b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT13#sec1`** (`flat`, SP=`False`, Δ=`-1/2`, diag=`exact_single_fraction_delta (-J=-1/2)`):
  - Fractions: `lineara=['J', 'J', 'J']` vs `sigla=['J', 'J', 'J']` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 28`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=62`, lineara.xyz images=`images/HT13-Inscription.jpg, images/HT13-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT131b#sec1`** (`flat`, SP=`False`, Δ=`841/2`, diag=`None`):
  - Fractions: `lineara=['J']` vs `sigla=['J']` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 226`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=262`, lineara.xyz images=`images/HT131b-Inscription.jpg, images/HT131b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=3`
    - Contested (`lacuna`, `open`): `]NI 30[ > NI 30; brackets of PO-TO-KU-RO removed | ]NI 30[ confirmed. In part: GORILA's brackets are on the number, `[ ]452 J[`, not on PO-TO-KU-RO; and GORILA prints 452 `
    - Contested (`lacuna`, `copies differ`): `both copies: sup. mut.; .1 ]vest.[; .2 ]NI 30[; .3 ]OLIV 2 VIN+SA[; a ruled line; .4 PO TO KU RO 400[ (facsimile) / .4-5 | line 6: AB011(po) AB005(to) AB081(ku) AB002(ro) # N:four hundred`
- **`HT27a#sec1`** (`flat`, SP=`False`, Δ=`13`, diag=`None`):
  - Fractions: `lineara=['J', 'E', 'B', 'B']` vs `sigla=['J', 'E', 'B', 'B']` (atomic diff=`False`, encoding-only split=`True`)
  - Sources & Images: GORILA=`1, p. 56`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=84`, lineara.xyz images=`images/HT27a-Inscription.jpg, images/HT27a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=4`
    - Contested (`lacuna`, `open`): `Brackets removed (90[, 20[, ]I-MI-SA-RA 43[, KI-DA[, KU-*305[) | 90[, 20[, ]I-MI-SA-RA 43[, KI-DA-[, KU-*305[.`
    - Contested (`lacuna`, `copies differ`): `edition facsimile: .1 TI NI TA . *307 . VIR+[?] 90[; .2 50 *86 51 RE 20[; .3 I MI SA RA 43[; .4 QE 21 KI DA -[ ]KI; .5 * | line 1: AB037(ti) AB030(ni) AB059(ta) | A307(*307) | A100-102(vir+[?]) N:ninety / line 2: # N:fifty AB086(*86) N:fifty N`
- **`HT88#sec1`** (`flat`, SP=`True`, Δ=`-33`, diag=`None`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 152`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=174`, lineara.xyz images=`images/HT88-Inscription.jpg, images/HT88-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=1`
    - Contested (`sign`, `open`): `Page read; reading not transcribed. | line 4: AB081(ku) AB056(pa3) AB055(nu) N:one AB003(pa) AB057(ja) AB027(re) N:one AB031(sa) AB080(ma)`
- **`HT94a#sec1`** (`flat`, SP=`True`, Δ=`-1`, diag=`exact_single_stroke_integer_delta (-1)`):
  - Fractions: `lineara=['H', 'DD', 'DD', 'J', 'D']` vs `sigla=['H', 'D', 'D', 'D', 'D', 'J', 'D']` (atomic diff=`False`, encoding-only split=`True`)
  - Sources & Images: GORILA=`1, p. 164`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=186`, lineara.xyz images=`images/HT94a-Inscription.jpg, images/HT94a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT9a#sec1`** (`flat`, SP=`True`, Δ=`3/4`, diag=`exact_single_fraction_delta (+JE=3/4)`):
  - Fractions: `lineara=['JE', 'J', 'J', 'E', 'J', 'E']` vs `sigla=['J', 'E', 'J', 'J', 'E', 'J', 'E']` (atomic diff=`False`, encoding-only split=`True`)
  - Sources & Images: GORILA=`1, p. 18`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=54`, lineara.xyz images=`images/HT9a-Inscription.jpg, images/HT9a-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT122#grand_total`** (`multi_face_grand_total`, SP=`True`, Δ=`0`, diag=`exact_close (0)`):
  - Fractions: `lineara=[]` vs `sigla=[]` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 206`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=244`, lineara.xyz images=`images/HT122b-Inscription.jpg, images/HT122b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=0`
- **`HT131#grand_total`** (`multi_face_grand_total`, SP=`False`, Δ=`-311/4`, diag=`None`):
  - Fractions: `lineara=['J']` vs `sigla=['J']` (atomic diff=`False`, encoding-only split=`False`)
  - Sources & Images: GORILA=`1, p. 226`, SigLA=`https://cefael.efa.gr/detail.php?site_id=1&actionID=page&serie_id=EtCret&volume_number=21&issue_number=1&sp=262`, lineara.xyz images=`images/HT131b-Inscription.jpg, images/HT131b-Facsimile.jpg`
  - Navarre logs: `errata=False`, `corrections=0`, `contested_substantive=3`
    - Contested (`lacuna`, `open`): `]NI 30[ > NI 30; brackets of PO-TO-KU-RO removed | ]NI 30[ confirmed. In part: GORILA's brackets are on the number, `[ ]452 J[`, not on PO-TO-KU-RO; and GORILA prints 452 `
    - Contested (`lacuna`, `copies differ`): `both copies: sup. mut.; .1 ]vest.[; .2 ]NI 30[; .3 ]OLIV 2 VIN+SA[; a ruled line; .4 PO TO KU RO 400[ (facsimile) / .4-5 | line 6: AB011(po) AB005(to) AB081(ku) AB002(ro) # N:four hundred`

## 2. `p2` (`H/A` Discriminant) Linear Constraints

| Section | Type | SP? | Exact Equation (`c_H*H + c_A*A == rhs`) | Closing Standard `H/A` | Closing `F_UNIT` Pairs | Unique? |
|---|---|---|---|---|---:|---|
| `HT123+124a#col_*308` | `columnar` | `False` | `-1*H + 1*A == -1/4` | `NONE` | `2` | `False` |
| `HT123+124b#sec1` | `flat` | `False` | `0*H + 1*A == -347/40` | `NONE` | `0` | `False` |

## 3. `p3` Exact-Rational Single-Sign & Pair-Sign Solver (`F_UNIT`, Zero Regressions)

- **Candidate set `F_UNIT` (`20` unit fractions):** `['1/2', '1/3', '1/4', '1/5', '1/6', '1/8', '1/9', '1/10', '1/12', '1/15', '1/16', '1/18', '1/20', '1/24', '1/30', '1/32', '1/36', '1/40', '1/48', '1/60']`
- **Contested signs tested:** `['H', 'A', 'B', 'D', 'K', 'L2', 'L3', 'L4', 'L6', 'X', 'W', 'JE', 'DD', 'BB', 'L']`
- **Active contested signs in non-closing fraction-dependent sections:** `['H', 'A', 'L2', 'X', 'JE']`
- **Single-sign assignments tested:** `300` -> zero-regression gains: `0` (SP fraction-dependent gains: `0`)
- **Pair-sign assignments tested:** `3994` -> zero-regression gains: `5` (SP fraction-dependent gains: `0`)

### Pair-Sign Zero-Regression Gains (top 15)
- `{'H': '1/2', 'A': '1/4'}` (was `{'H': '1/16', 'A': '1/24'}`): gains `['HT123+124a#col_*308']` (SP frac: `[]`)
- `{'H': '1/3', 'A': '1/12'}` (was `{'H': '1/16', 'A': '1/24'}`): gains `['HT123+124a#col_*308']` (SP frac: `[]`)
- `{'H': '1/24', 'JE': '1/2'}` (was `{'H': '1/16', 'JE': '3/4'}`): gains `['HT123+124a#col_*308']` (SP frac: `[]`)
- `{'A': '1/2', 'JE': '1/16'}` (was `{'A': '1/24', 'JE': '3/4'}`): gains `['HT123+124a#col_*308']` (SP frac: `[]`)
- `{'A': '1/16', 'JE': '1/2'}` (was `{'A': '1/24', 'JE': '3/4'}`): gains `['HT123+124a#col_*308']` (SP frac: `[]`)

### LOTO Cross-Validation
- `{'H': '1/2', 'A': '1/4'}`: gained_docs=`1`, loto_replicated=`0`
- `{'H': '1/3', 'A': '1/12'}`: gained_docs=`1`, loto_replicated=`0`
- `{'H': '1/24', 'JE': '1/2'}`: gained_docs=`1`, loto_replicated=`0`
- `{'A': '1/2', 'JE': '1/16'}`: gained_docs=`1`, loto_replicated=`0`
- `{'A': '1/16', 'JE': '1/2'}`: gained_docs=`1`, loto_replicated=`0`

## 4. Class B Global Accounting Rules (Unaltered Integers, Corazza `H16/A24`)

| Rule | Total Closing | Gained | Gained SP Frac | Broken |
|---|---:|---|---|---|
| `drop_first_addend_as_header` | 0 | `[]` | `[]` | `['HT104#sec1', 'HT116a+b#col_*304', 'HT117a#sec1', 'HT118#col_KI', 'HT11b#sec1', 'HT122#grand_total', 'HT123+124a#col_OLIV', 'HT127b#sec2', 'HT25b#sec2', 'HT85a#sec1', 'HT89#sec1', 'HT94b#sec1', 'HT9b#sec1']` |
| `exclude_KI_RO_entries` | 13 | `[]` | `[]` | `[]` |
| `trailing_contiguous_suffix_sum` | 14 | `['HT88#sec1']` | `[]` | `[]` |
