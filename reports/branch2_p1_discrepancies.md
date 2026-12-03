# Branch 2B — Partial Win `p1` Cross-Edition Discrepancy Audit

- **Created (UTC):** `2026-12-03T08:06:01Z`
- **Non-closing KU-RO sections audited:** `30`
- **Sections with cross-source numeral/fraction disagreement:** `7`

## Cross-Source Disagreements on Non-Closing KU-RO Sections

| Section | Preserved? | Frac-Dep? | Residual (H16/A24) | Diagnostic | Num Diff? | Frac Diff? | In Navarre Errata/Corr? |
|---|---|---|---|---|---|---|---|
| `HT100#sec1` | `False` | `False` | `4` | `None` | `False` | `True` | `err=False, corr=False` |
| `HT123+124a#sec1` | `False` | `True` | `None` | `None` | `False` | `True` | `err=False, corr=False` |
| `HT123+124a#sec2` | `False` | `True` | `-1095/16` | `None` | `False` | `True` | `err=False, corr=False` |
| `HT123+124b#sec1` | `False` | `True` | `-523/60` | `None` | `False` | `True` | `err=False, corr=False` |
| `HT27a#sec1` | `False` | `False` | `13` | `None` | `False` | `True` | `err=False, corr=False` |
| `HT94a#sec1` | `False` | `False` | `-1` | `exact_integer_stroke_delta (-1)` | `False` | `True` | `err=False, corr=False` |
| `HT9a#sec1` | `True` | `True` | `3/4` | `exact_single_fraction_delta (+JE=3/4)` | `False` | `True` | `err=False, corr=False` |

## All Non-Closing Fraction-Dependent Sections (Detailed)
- **`HT123+124a#sec1`** (preserved=`False`, GORILA=`None`): Δ(H16/A24)=`None`, Δ(H32/A36)=`None`, diag=`None` | lineara_fracs=`['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']`, nav_fracs=`['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']`, sigla_fracs=`['E', 'X', 'J', 'E', 'X', 'A', 'J', 'E', 'E', 'J', 'E', 'J', 'H']`
- **`HT123+124a#sec2`** (preserved=`False`, GORILA=`None`): Δ(H16/A24)=`-1095/16`, Δ(H32/A36)=`-2191/32`, diag=`None` | lineara_fracs=`['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']`, nav_fracs=`['E', 'X', 'J', 'JE', 'X', 'A', 'J', 'E', 'E', 'JE', 'J', 'H']`, sigla_fracs=`['E', 'X', 'J', 'E', 'X', 'A', 'J', 'E', 'E', 'J', 'E', 'J', 'H']`
- **`HT123+124b#sec1`** (preserved=`False`, GORILA=`None`): Δ(H16/A24)=`-523/60`, Δ(H32/A36)=`-3133/360`, diag=`None` | lineara_fracs=`['JE', 'J', 'L2', 'A', 'E', 'F']`, nav_fracs=`['JE', 'J', 'L2', 'A', 'E', 'F']`, sigla_fracs=`['J', 'E', 'J', 'L', 'A', 'E', 'F']`
- **`HT13#sec1`** (preserved=`False`, GORILA=`1, p. 28`): Δ(H16/A24)=`-1/2`, Δ(H32/A36)=`-1/2`, diag=`exact_single_fraction_delta (-J=-1/2)` | lineara_fracs=`['J', 'J', 'J']`, nav_fracs=`['J', 'J', 'J']`, sigla_fracs=`['J', 'J', 'J']`
- **`HT131b#sec1`** (preserved=`False`, GORILA=`1, p. 226`): Δ(H16/A24)=`841/2`, Δ(H32/A36)=`841/2`, diag=`None` | lineara_fracs=`['J']`, nav_fracs=`['J']`, sigla_fracs=`['J']`
- **`HT46a#sec1`** (preserved=`False`, GORILA=`1, p. 94`): Δ(H16/A24)=`85/2`, Δ(H32/A36)=`85/2`, diag=`None` | lineara_fracs=`['J']`, nav_fracs=`['J']`, sigla_fracs=`['J']`
- **`HT9a#sec1`** (preserved=`True`, GORILA=`1, p. 18`): Δ(H16/A24)=`3/4`, Δ(H32/A36)=`3/4`, diag=`exact_single_fraction_delta (+JE=3/4)` | lineara_fracs=`['JE', 'J', 'J', 'E', 'J', 'E']`, nav_fracs=`['JE', 'J', 'J', 'E', 'J', 'E']`, sigla_fracs=`['J', 'E', 'J', 'J', 'E', 'J', 'E']`
