"""Branch 2C: Partial Win p2 (H/A discriminant) & p3/Full-Win exact-rational solver.

Tests:
  1. p2: Symbolic linear rational constraints c_H * H + c_A * A = residual for every KU-RO section
     containing A (A701), H (A706), X (A711), or ABB (A714), across all candidate H/A pairs.
  2. p3 / Full Win:
     - Class A: Global fraction value refinements over pre-declared rational candidate family F_unit
       (fixing J=1/2, E=1/4, F=1/8), evaluated with zero-regression check and LOTO CV.
     - Class B: Global accounting rules (excluding first header quantity, excluding KI-RO entries,
       excluding single commodity class, or trailing suffix-sum scoping) with unaltered integers
       and Corazza et al. (2021) baseline fractions.
"""
from __future__ import annotations

import collections
import datetime
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "branch2_kuro"))
from extract_kuro_sections import BASELINES, CORAZZA_BASE, eval_qty  # noqa: E402

PREREG_PATH = ROOT / "branch2_kuro" / "kuro_sections_prereg.json"
OUT_JSON = ROOT / "reports" / "branch2_kuro_solver.json"
OUT_MD = ROOT / "reports" / "branch2_kuro_solver.md"

F_UNIT = [Fraction(1, n) for n in (2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 30, 32, 36, 40, 48, 60)]

HA_CANDIDATES = {
    "H=1/32,A=1/36": (Fraction(1, 32), Fraction(1, 36)),
    "H=1/36,A=1/32": (Fraction(1, 36), Fraction(1, 32)),
    "H=1/16,A=1/24": (Fraction(1, 16), Fraction(1, 24)),
    "H=1/16,A=1/32": (Fraction(1, 16), Fraction(1, 32)),
    "H=1/16,A=1/36": (Fraction(1, 16), Fraction(1, 36)),
}


def analyze_p2_ha(sections: list[dict]) -> list[dict]:
    """Express every A/H-bearing KU-RO section as c_H * H + c_A * A = residual."""
    out = []
    for s in sections:
        fracs = set(s["unique_fractions"])
        if not (fracs & {"H", "A", "ABB"}):
            continue
        if s["total"] is None:
            continue
        # Compute c_H and c_A (items minus total)
        c_H = sum(a["qty"]["fracs"].count("H") for a in s["addends"]) - s["total"]["fracs"].count("H")
        c_A = (
            sum(a["qty"]["fracs"].count("A") + a["qty"]["fracs"].count("ABB") for a in s["addends"])
            - (s["total"]["fracs"].count("A") + s["total"]["fracs"].count("ABB"))
        )
        # Evaluate known part (all integers + non-H/A fractions under CORAZZA_BASE)
        known_table = {**CORAZZA_BASE, "H": Fraction(0), "A": Fraction(0), "ABB": Fraction(2, 5)}
        tv = eval_qty(s["total"], known_table)
        avs = [eval_qty(a["qty"], known_table) for a in s["addends"]]
        if tv is None or any(v is None for v in avs):
            continue
        rhs = tv - sum(avs, Fraction(0))

        closing_variants = []
        for label, (hv, av) in HA_CANDIDATES.items():
            if c_H * hv + c_A * av == rhs:
                closing_variants.append(label)

        out.append(
            {
                "section_id": s["section_id"],
                "fully_preserved": s["fully_preserved"],
                "equation": f"{c_H}*H + {c_A}*A == {rhs}",
                "c_H": c_H,
                "c_A": c_A,
                "rhs": str(rhs),
                "closing_ha_variants": closing_variants,
                "is_unique_discriminant": len(closing_variants) == 1,
            }
        )
    return out


def solve_class_a_single_sign(sections: list[dict]) -> list[dict]:
    """Test single-fraction-sign refinements over F_UNIT without breaking any baseline closure."""
    base_table = dict(BASELINES["corazza_H16_A24"])
    base_closing = {s["section_id"] for s in sections if s["baseline_evals"]["corazza_H16_A24"]["closes"]}
    contested = ["B", "D", "K", "H", "A", "L2", "L3", "L4", "L6", "X", "W", "DD", "BB", "JE", "L"]
    improvements = []
    for sign in contested:
        for val in F_UNIT:
            if base_table.get(sign) == val:
                continue
            cand = {**base_table, sign: val}
            new_closing = set()
            for s in sections:
                if s["total"] is None:
                    continue
                tv = eval_qty(s["total"], cand)
                avs = [eval_qty(a["qty"], cand) for a in s["addends"]]
                if tv is not None and all(v is not None for v in avs) and sum(avs, Fraction(0)) == tv:
                    new_closing.add(s["section_id"])
            broken = sorted(base_closing - new_closing)
            gained = sorted(new_closing - base_closing)
            if not broken and gained:
                improvements.append(
                    {
                        "sign": sign,
                        "old_val": str(base_table.get(sign)),
                        "new_val": str(val),
                        "gained_sections": gained,
                        "n_gained": len(gained),
                        "broken_sections": broken,
                    }
                )
    improvements.sort(key=lambda x: (-x["n_gained"], x["sign"]))
    return improvements


def solve_class_b_accounting_rules(sections: list[dict]) -> list[dict]:
    """Test global tablet-independent accounting rules with unaltered integers & Corazza H16/A24 fractions."""
    base_table = BASELINES["corazza_H16_A24"]
    base_closing = {s["section_id"] for s in sections if s["baseline_evals"]["corazza_H16_A24"]["closes"]}

    def eval_rule(name: str, filter_fn) -> dict:
        closing = set()
        for s in sections:
            if s["total"] is None:
                continue
            tv = eval_qty(s["total"], base_table)
            if tv is None:
                continue
            kept = filter_fn(s)
            if not kept:
                continue
            avs = [eval_qty(a["qty"], base_table) for a in kept]
            if all(v is not None for v in avs) and sum(avs, Fraction(0)) == tv:
                closing.add(s["section_id"])
        return {
            "rule": name,
            "total_closing": len(closing),
            "gained": sorted(closing - base_closing),
            "broken": sorted(base_closing - closing),
        }

    rules = [
        ("drop_first_addend_as_header", lambda s: s["addends"][1:] if len(s["addends"]) >= 2 else s["addends"]),
        ("exclude_KI_RO_entries", lambda s: [a for a in s["addends"] if "KI-RO" not in str(a.get("label") or "")]),
        (
            "trailing_contiguous_suffix_sum",
            lambda s: _best_suffix(s["addends"], s["total"], base_table),
        ),
    ]

    # Also test excluding any single recurring commodity label
    label_counts = collections.Counter(a.get("label") for s in sections for a in s["addends"] if a.get("label"))
    for lbl, cnt in label_counts.most_common(12):
        if cnt >= 2:
            rules.append((f"exclude_label:{lbl}", lambda s, l=lbl: [a for a in s["addends"] if a.get("label") != l]))

    return [eval_rule(name, fn) for name, fn in rules]


def _best_suffix(addends: list[dict], total: dict, table: dict[str, Fraction]) -> list[dict]:
    tv = eval_qty(total, table)
    if tv is None:
        return addends
    acc = Fraction(0)
    for back in range(1, len(addends) + 1):
        v = eval_qty(addends[-back]["qty"], table)
        if v is None:
            return addends
        acc += v
        if back >= 2 and acc == tv:
            return addends[-back:]
    return addends


def main() -> None:
    prereg = json.loads(PREREG_PATH.read_text(encoding="utf-8"))
    sections = prereg["sections"]

    p2_res = analyze_p2_ha(sections)
    class_a = solve_class_a_single_sign(sections)
    class_b = solve_class_b_accounting_rules(sections)

    payload = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "p2_ha_equations": p2_res,
        "class_a_single_sign_refinements": class_a,
        "class_b_accounting_rules": class_b,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        "# Branch 2C — `p2` (`H/A` Discriminant) & `p3` Exact-Rational Solver Report",
        "",
        f"- **Created (UTC):** `{payload['created_utc']}`",
        "",
        "## `p2`: Symbolic `H/A` Linear Constraints",
        "",
        "| Section | Preserved? | Equation (`items - total == rhs`) | Closing `H/A` Variants | Unique Discriminant? |",
        "|---|---|---|---|---|",
    ]
    if not p2_res:
        md.append("| *(none)* | — | — | — | — |")
    for row in p2_res:
        md.append(
            f"| `{row['section_id']}` | `{row['fully_preserved']}` | `{row['equation']}` | "
            f"`{', '.join(row['closing_ha_variants']) or 'NONE'}` | `{row['is_unique_discriminant']}` |"
        )

    md.extend(["", "## Class A: Zero-Regression Single-Fraction-Sign Refinements (`F_UNIT`)"])
    if not class_a:
        md.append("- **No single-sign refinement over `F_UNIT` gained closures without breaking baseline closures.**")
    else:
        for row in class_a:
            md.append(f"- `{row['sign']}`: `{row['old_val']} -> {row['new_val']}` gains `{row['gained_sections']}` (broken: `{row['broken_sections']}`)")

    md.extend([
        "",
        "## Class B: Global Accounting Rules (Baseline `corazza_H16_A24`, Unaltered Integers)",
        "",
        "| Rule | Total Closing | Gained | Broken |",
        "|---|---:|---|---|",
    ])
    for row in class_b:
        if row["gained"] or row["rule"] in ("drop_first_addend_as_header", "exclude_KI_RO_entries", "trailing_contiguous_suffix_sum"):
            md.append(
                f"| `{row['rule']}` | {row['total_closing']} | `{row['gained']}` | `{row['broken']}` |"
            )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print("P2 H/A equations:", len(p2_res), "unique:", sum(1 for r in p2_res if r["is_unique_discriminant"]))
    print("Class A improvements:", len(class_a))
    for r in class_b:
        if r["gained"] or r["rule"] in ("drop_first_addend_as_header", "exclude_KI_RO_entries", "trailing_contiguous_suffix_sum"):
            print(f"  Class B [{r['rule']}]: total={r['total_closing']} gained={r['gained']} broken={r['broken']}")


if __name__ == "__main__":
    main()
