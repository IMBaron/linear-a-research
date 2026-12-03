# Branch 2C — `p2` (`H/A` Discriminant) & `p3` Exact-Rational Solver Report

- **Created (UTC):** `2026-12-03T08:06:46Z`

## `p2`: Symbolic `H/A` Linear Constraints

| Section | Preserved? | Equation (`items - total == rhs`) | Closing `H/A` Variants | Unique Discriminant? |
|---|---|---|---|---|
| `HT123+124a#sec2` | `False` | `-1*H + 0*A == -137/2` | `NONE` | `False` |
| `HT123+124b#sec1` | `False` | `0*H + 1*A == -347/40` | `NONE` | `False` |

## Class A: Zero-Regression Single-Fraction-Sign Refinements (`F_UNIT`)
- **No single-sign refinement over `F_UNIT` gained closures without breaking baseline closures.**

## Class B: Global Accounting Rules (Baseline `corazza_H16_A24`, Unaltered Integers)

| Rule | Total Closing | Gained | Broken |
|---|---:|---|---|
| `drop_first_addend_as_header` | 0 | `[]` | `['HT104#sec1', 'HT117a#sec1', 'HT11b#sec1', 'HT127b#sec2', 'HT25b#sec2', 'HT85a#sec1', 'HT89#sec1', 'HT94b#sec1', 'HT9b#sec1']` |
| `exclude_KI_RO_entries` | 9 | `[]` | `[]` |
| `trailing_contiguous_suffix_sum` | 10 | `['HT88#sec1']` | `[]` |
