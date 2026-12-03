"""Branch 2 v2: Deep p1 Cross-Edition Audit + Upgraded p2 (H/A) & p3 Exact-Rational Solver.

Operates on `branch2_kuro/kuro_sections_v2.json` and cross-references:
  - mwenge/lineara.xyz (`lineara_inscriptions.js`: transcription, parsedInscription, words,
    transliteratedWords, comments, images, facsimileImages)
  - Navarre-AI (`navarre_corpus.json`, `navarre_corrections.json`, `navarre_ERRATA.md`,
    `navarre_contested.json`)
  - SigLA (`kaphtor_sigla_db.json`: positions, certain, erased, edition_url)
  - Kaphtor (`kaphtor_corpus.json`)

Outputs:
  - `reports/branch2_v2_audit_and_solver.json`
  - `reports/branch2_v2_audit_and_solver.md`
"""
from __future__ import annotations

import collections
import datetime
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "branch2_kuro"))
from parse_lineara_js import parse_lineara_inscriptions  # noqa: E402
from extract_kuro_v2 import (  # noqa: E402
    BASELINES,
    CORAZZA_BASE,
    FRAC_NAMES,
    build_navarre_index,
    build_sigla_index,
    eval_qty,
    norm_doc_key,
    parse_aegean_qty_raw,
)

V2_PATH = ROOT / "branch2_kuro" / "kuro_sections_v2.json"
NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
NAV_CORR_PATH = ROOT / "data" / "pinned" / "navarre_corrections.json"
NAV_ERRATA_PATH = ROOT / "data" / "pinned" / "navarre_ERRATA.md"
NAV_CONT_PATH = ROOT / "data" / "pinned" / "navarre_contested.json"
KAPHTOR_PATH = ROOT / "data" / "pinned" / "kaphtor_corpus.json"
SIGLA_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"

OUT_JSON = ROOT / "reports" / "branch2_v2_audit_and_solver.json"
OUT_MD = ROOT / "reports" / "branch2_v2_audit_and_solver.md"

F_UNIT = [
    Fraction(1, n)
    for n in (2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 30, 32, 36, 40, 48, 60)
]

CONTESTED_SIGNS = [
    "H", "A", "B", "D", "K", "L2", "L3", "L4", "L6", "X", "W", "JE", "DD", "BB", "L"
]

HA_CANDIDATES = {
    "H=1/32,A=1/36": (Fraction(1, 32), Fraction(1, 36)),
    "H=1/36,A=1/32": (Fraction(1, 36), Fraction(1, 32)),
    "H=1/16,A=1/24": (Fraction(1, 16), Fraction(1, 24)),
    "H=1/16,A=1/32": (Fraction(1, 16), Fraction(1, 32)),
    "H=1/16,A=1/36": (Fraction(1, 16), Fraction(1, 36)),
}

COMPOUND_DECOMP = {
    "JE": ["J", "E"],
    "DD": ["D", "D"],
    "BB": ["B", "B"],
    "EE": ["E", "E"],
    "ABB": ["A", "B", "B"],
}

HIGH_PRIORITY_DOCS = {
    "HT9A", "HT13", "HT123+124A", "HT123+124B", "HT122A", "HT122B",
    "HT131A", "HT131B", "HT100", "HT94A", "HT27A", "HT88", "HT104",
    "HT116A", "HT116B",
}


def decompose_fracs(seq: list[str]) -> list[str]:
    out: list[str] = []
    for f in seq:
        out.extend(COMPOUND_DECOMP.get(f, [f]))
    return out


def extract_frac_sequence_from_unicode(u: str) -> list[str]:
    return [FRAC_NAMES[ord(ch)] for ch in (u or "") if ord(ch) in FRAC_NAMES]


def extract_num_tokens_from_words(ws: list[str]) -> list[str]:
    out = []
    for w in ws:
        if any(0x10600 <= ord(c) <= 0x1073F for c in str(w)):
            continue
        q = parse_aegean_qty_raw(str(w))
        if q is not None:
            fpart = "+".join(q["fracs"])
            out.append(f"{q['int']}{('+' + fpart) if fpart else ''}")
    return out


def diagnose_residual(res_str: str | None) -> str | None:
    if res_str is None:
        return None
    try:
        rf = Fraction(res_str)
    except ValueError:
        return None
    if rf == 0:
        return "exact_close (0)"
    if rf.denominator == 1 and abs(rf.numerator) in (1, 2, 10, 20, 100):
        return f"exact_single_stroke_integer_delta ({rf})"
    for fn, fv in BASELINES["corazza_H16_A24"].items():
        if abs(rf) == fv:
            return f"exact_single_fraction_delta ({'+' if rf > 0 else '-'}{fn}={rf})"
    return None


def base_doc_id(sec: dict) -> str:
    """Resolve section doc_id to primary face doc_id for source lookups."""
    did = sec["doc_id"]
    if "(" in did and "+" in did:
        # e.g. 'HT 122 (HT122a+HT122b)' -> 'HT122b' (the PO-TO-KU-RO face)
        inner = did.split("(")[1].rstrip(")").split("+")
        return inner[-1]
    return did


def audit_p1(
    sections: list[dict],
    mw_recs: dict,
    nav_idx: dict,
    sig_idx: dict,
    kap: dict,
    nav_corr: dict,
    nav_errata: str,
    nav_cont: dict,
) -> dict:
    # Index Navarre corrections by normalized record ID
    corr_by_doc: dict[str, list[dict]] = {}
    for entry in (nav_corr.get("corrections") or []):
        rec_id = entry.get("record")
        if rec_id:
            corr_by_doc.setdefault(norm_doc_key(rec_id), []).append(
                {"record": rec_id, "field": entry.get("field"), "old": entry.get("old"), "new": entry.get("new")}
            )

    # Index Navarre contested entries by normalized doc / source_id
    cont_by_doc: dict[str, list[dict]] = {}
    for entry in (nav_cont.get("entries") or []):
        for fk in ("doc", "source_id"):
            val = entry.get(fk)
            if val:
                cont_by_doc.setdefault(norm_doc_key(val), []).append(
                    {
                        "id": entry.get("id"),
                        "kind": entry.get("kind"),
                        "status": entry.get("status"),
                        "readings": [r.get("reading") for r in (entry.get("readings") or [])][:3],
                    }
                )
                break

    audits: list[dict] = []
    for sec in sections:
        did = base_doc_id(sec)
        nd = norm_doc_key(did)
        closes_all = all(sec["baseline_evals"][b]["closes"] for b in BASELINES)
        is_hi_pri = nd in HIGH_PRIORITY_DOCS
        if closes_all and not is_hi_pri:
            continue

        mw_r = mw_recs.get(did)
        kap_r = kap.get(did)
        nav_r = nav_idx.get(nd)
        sig_r = sig_idx.get(nd)

        mw_nums = extract_num_tokens_from_words(mw_r.get("words", [])) if mw_r else []
        kap_nums = extract_num_tokens_from_words(kap_r.get("words", [])) if kap_r else []
        mw_fracs = extract_frac_sequence_from_unicode(mw_r.get("transcription", "")) if mw_r else []
        kap_fracs = extract_frac_sequence_from_unicode("".join(kap_r.get("words", []))) if kap_r else []
        nav_ufracs = extract_frac_sequence_from_unicode(nav_r.get("unicode_text", "")) if nav_r else []
        sig_fracs = [
            "/".join(s.get("name") or s.get("code") or "?" for s in (p.get("signs") or []))
            for p in (sig_r.get("positions") or [])
            if p.get("role") == "fraction"
        ] if sig_r else []

        mw_fracs_atom = decompose_fracs(mw_fracs)
        kap_fracs_atom = decompose_fracs(kap_fracs)
        nav_fracs_atom = decompose_fracs(nav_ufracs)
        sig_fracs_atom = decompose_fracs(sig_fracs)

        num_diff_mw_kap = mw_nums != kap_nums
        tw_diff_mw_kap = (mw_r.get("transliteratedWords") if mw_r else None) != (
            kap_r.get("transliteratedWords") if kap_r else None
        )
        raw_frac_diff = len({tuple(x) for x in [mw_fracs, kap_fracs, nav_ufracs, sig_fracs] if x}) > 1
        atomic_frac_diff = len(
            {tuple(x) for x in [mw_fracs_atom, kap_fracs_atom, nav_fracs_atom, sig_fracs_atom] if x}
        ) > 1

        # Check if switching to kaphtor words closes the section
        kap_closes = False
        if num_diff_mw_kap and kap_r:
            k_tw = kap_r.get("transliteratedWords") or []
            k_ws = kap_r.get("words") or []
            for ki, kt in enumerate(k_tw):
                if "KU-RO" in str(kt) and ki + 1 < len(k_ws):
                    tq = parse_aegean_qty_raw(str(k_ws[ki + 1]))
                    if tq:
                        tv = eval_qty(tq, BASELINES["corazza_H16_A24"])
                        prev_vals = []
                        for kj in range(ki):
                            if any(0x10600 <= ord(c) <= 0x1073F for c in str(k_ws[kj])):
                                continue
                            pq = parse_aegean_qty_raw(str(k_ws[kj]))
                            if pq:
                                pv = eval_qty(pq, BASELINES["corazza_H16_A24"])
                                if pv is not None:
                                    prev_vals.append(pv)
                        if tv is not None and sum(prev_vals, Fraction(0)) == tv:
                            kap_closes = True

        # Check Navarre errata, corrections, contested
        spaced_id = re.sub(r"(\D)(\d)", r"\1 \2", did)
        in_errata = (did in nav_errata) or (spaced_id in nav_errata)
        corr_entries = corr_by_doc.get(nd, [])
        cont_entries = cont_by_doc.get(nd, [])
        # Filter substantive contested entries (excluding pure page-reference notes)
        substantive_cont = [c for c in cont_entries if c["kind"] != "page-reference"]

        res16 = sec["baseline_evals"]["corazza_H16_A24"].get("residual_total_minus_sum")
        res32 = sec["baseline_evals"]["corazza_H32_A36"].get("residual_total_minus_sum")
        diag = diagnose_residual(res16)

        audits.append(
            {
                "section_id": sec["section_id"],
                "doc_id": did,
                "section_type": sec["section_type"],
                "strictly_preserved": sec["strictly_preserved"],
                "fraction_dependent": sec["fraction_dependent"],
                "closes_baseline": closes_all,
                "high_priority": is_hi_pri,
                "residual_H16_A24": res16,
                "residual_H32_A36": res32,
                "residual_diagnostic": diag,
                "num_diff_lineara_vs_kaphtor": num_diff_mw_kap,
                "tw_diff_lineara_vs_kaphtor": tw_diff_mw_kap,
                "raw_frac_diff_across_sources": raw_frac_diff,
                "atomic_frac_diff_across_sources": atomic_frac_diff,
                "encoding_only_compound_split": raw_frac_diff and not atomic_frac_diff,
                "kaphtor_closes_H16": kap_closes,
                "lineara_nums": mw_nums,
                "kaphtor_nums": kap_nums,
                "lineara_fracs": mw_fracs,
                "navarre_unicode_fracs": nav_ufracs,
                "sigla_fracs": sig_fracs,
                "lineara_fracs_atomic": mw_fracs_atom,
                "sigla_fracs_atomic": sig_fracs_atom,
                "lineara_comments": mw_r.get("comments") if mw_r else None,
                "lineara_images": (mw_r.get("images") or []) if mw_r else [],
                "lineara_facsimile_images": (mw_r.get("facsimileImages") or []) if mw_r else [],
                "sigla_edition_url": sig_r.get("edition_url") if sig_r else None,
                "gorila_ref": sec.get("gorila_ref"),
                "navarre_conflicts": nav_r.get("conflicts") if nav_r else None,
                "already_in_navarre_errata": in_errata,
                "navarre_corrections_count": len(corr_entries),
                "navarre_contested_total": len(cont_entries),
                "navarre_contested_substantive": substantive_cont,
            }
        )

    non_closing = [a for a in audits if not a["closes_baseline"]]
    genuine_diffs = [
        a
        for a in non_closing
        if a["num_diff_lineara_vs_kaphtor"]
        or a["atomic_frac_diff_across_sources"]
        or bool(a["navarre_contested_substantive"])
    ]
    single_glyph_res = [
        a for a in non_closing if a["residual_diagnostic"] is not None
    ]

    return {
        "total_audited": len(audits),
        "non_closing_audited": len(non_closing),
        "genuine_cross_source_or_contested_diffs": len(genuine_diffs),
        "exact_single_glyph_or_stroke_residuals": len(single_glyph_res),
        "alternative_source_closures_under_baseline": sum(1 for a in non_closing if a["kaphtor_closes_H16"]),
        "audits": audits,
    }


def analyze_p2_ha(sections: list[dict]) -> list[dict]:
    """Express every A/H/ABB-bearing v2 section as exact linear constraint c_H * H + c_A * A == rhs."""
    out = []
    for s in sections:
        fracs = set(s["unique_fractions"])
        if not (fracs & {"H", "A", "ABB"}):
            continue
        if s["total"] is None:
            continue
        c_H = sum(a["qty"]["fracs"].count("H") for a in s["addends"]) - s["total"]["fracs"].count("H")
        c_A = (
            sum(a["qty"]["fracs"].count("A") + a["qty"]["fracs"].count("ABB") for a in s["addends"])
            - (s["total"]["fracs"].count("A") + s["total"]["fracs"].count("ABB"))
        )
        known_table = {**CORAZZA_BASE, "H": Fraction(0), "A": Fraction(0), "ABB": Fraction(2, 5)}
        tv = eval_qty(s["total"], known_table)
        avs = [eval_qty(a["qty"], known_table) for a in s["addends"]]
        if tv is None or any(v is None for v in avs):
            continue
        rhs = tv - sum(avs, Fraction(0))

        closing_std = [
            label for label, (hv, av) in HA_CANDIDATES.items() if c_H * hv + c_A * av == rhs
        ]
        closing_funit = [
            f"H={hv},A={av}"
            for hv in F_UNIT
            for av in F_UNIT
            if c_H * hv + c_A * av == rhs
        ]

        out.append(
            {
                "section_id": s["section_id"],
                "section_type": s["section_type"],
                "strictly_preserved": s["strictly_preserved"],
                "equation": f"{c_H}*H + {c_A}*A == {rhs}",
                "c_H": c_H,
                "c_A": c_A,
                "rhs": str(rhs),
                "closing_ha_variants": closing_std,
                "closing_funit_pairs": closing_funit[:20],
                "n_closing_funit_pairs": len(closing_funit),
                "is_unique_discriminant": len(closing_std) == 1,
            }
        )
    return out


def eval_sections_with_table(sections: list[dict], table: dict[str, Fraction]) -> set[str]:
    closing: set[str] = set()
    for s in sections:
        if s["total"] is None:
            continue
        tv = eval_qty(s["total"], table)
        if tv is None:
            continue
        avs = [eval_qty(a["qty"], table) for a in s["addends"]]
        if all(v is not None for v in avs) and sum(avs, Fraction(0)) == tv:
            closing.add(s["section_id"])
    return closing


def solve_p3_single_and_pair(sections: list[dict]) -> dict:
    """Exact-rational single-sign and pair-sign solver over F_UNIT with zero-regression & LOTO."""
    base_table = dict(BASELINES["corazza_H16_A24"])
    base_closing = eval_sections_with_table(sections, base_table)
    sp_frac_ids = {
        s["section_id"] for s in sections if s["strictly_preserved"] and s["fraction_dependent"]
    }
    all_frac_ids = {s["section_id"] for s in sections if s["fraction_dependent"]}

    # Pre-filter to fraction-dependent sections for speed (integer-only sections never change)
    frac_sections = [s for s in sections if s["fraction_dependent"]]
    base_frac_closing = base_closing & all_frac_ids

    # 1. Single-sign search
    single_gains: list[dict] = []
    single_sp_gains: list[dict] = []
    for sign in CONTESTED_SIGNS:
        for val in F_UNIT:
            if base_table.get(sign) == val:
                continue
            cand = {**base_table, sign: val}
            new_fc = eval_sections_with_table(frac_sections, cand)
            broken = sorted(base_frac_closing - new_fc)
            gained = sorted(new_fc - base_frac_closing)
            if not broken and gained:
                gained_sp = sorted(set(gained) & sp_frac_ids)
                rec = {
                    "assignment": {sign: str(val)},
                    "old_vals": {sign: str(base_table.get(sign))},
                    "gained_all": gained,
                    "gained_sp_frac": gained_sp,
                    "n_gained_all": len(gained),
                    "n_gained_sp_frac": len(gained_sp),
                    "broken": broken,
                }
                single_gains.append(rec)
                if gained_sp:
                    single_sp_gains.append(rec)

    # 2. Pair-sign search over all pairs of CONTESTED_SIGNS x F_UNIT x F_UNIT
    # Only test pairs where at least one sign actually appears in a non-closing fraction-dependent section
    nonclosing_fracs_present = set()
    for s in frac_sections:
        if s["section_id"] not in base_frac_closing:
            nonclosing_fracs_present.update(s["unique_fractions"])
    active_signs = [sg for sg in CONTESTED_SIGNS if sg in nonclosing_fracs_present]

    pair_gains: list[dict] = []
    pair_sp_gains: list[dict] = []
    total_pairs_tested = 0
    for s1, s2 in itertools.combinations(active_signs, 2):
        for v1 in F_UNIT:
            for v2 in F_UNIT:
                if base_table.get(s1) == v1 and base_table.get(s2) == v2:
                    continue
                total_pairs_tested += 1
                cand = {**base_table, s1: v1, s2: v2}
                new_fc = eval_sections_with_table(frac_sections, cand)
                broken = sorted(base_frac_closing - new_fc)
                gained = sorted(new_fc - base_frac_closing)
                if not broken and gained:
                    gained_sp = sorted(set(gained) & sp_frac_ids)
                    rec = {
                        "assignment": {s1: str(v1), s2: str(v2)},
                        "old_vals": {s1: str(base_table.get(s1)), s2: str(base_table.get(s2))},
                        "gained_all": gained,
                        "gained_sp_frac": gained_sp,
                        "n_gained_all": len(gained),
                        "n_gained_sp_frac": len(gained_sp),
                        "broken": broken,
                    }
                    pair_gains.append(rec)
                    if gained_sp:
                        pair_sp_gains.append(rec)

    # 3. Exact permutation / exhaustive distribution if any SP fraction-dependent gain >= +1
    perm_stats = None
    if single_sp_gains or pair_sp_gains:
        # Compute exact distribution over all single-sign assignments from CONTESTED_SIGNS x F_UNIT
        total_single = len(CONTESTED_SIGNS) * len(F_UNIT)
        n_single_sp_ge1 = len(single_sp_gains)
        perm_stats = {
            "single_sign_space_size": total_single,
            "single_sign_sp_frac_gains_ge1": n_single_sp_ge1,
            "exact_single_p_value": str(Fraction(n_single_sp_ge1, total_single)),
            "pair_sign_space_size": total_pairs_tested,
            "pair_sign_sp_frac_gains_ge1": len(pair_sp_gains),
            "exact_pair_p_value": str(Fraction(len(pair_sp_gains), max(1, total_pairs_tested))),
        }

    # 4. LOTO check on any gaining single or pair assignment
    loto_results: list[dict] = []
    for rec in (single_gains[:10] + pair_gains[:10]):
        asgn = {k: Fraction(v) for k, v in rec["assignment"].items()}
        cand = {**base_table, **asgn}
        # For each gained section, check whether holding out its doc still leaves >=1 gained section in train
        gained_docs = {
            s["doc_id"] for s in frac_sections if s["section_id"] in rec["gained_all"]
        }
        loto_hits = 0
        for held_doc in gained_docs:
            train_secs = [s for s in frac_sections if s["doc_id"] != held_doc]
            test_secs = [s for s in frac_sections if s["doc_id"] == held_doc]
            train_gain = eval_sections_with_table(train_secs, cand) - base_frac_closing
            test_gain = eval_sections_with_table(test_secs, cand) - base_frac_closing
            if train_gain and test_gain:
                loto_hits += 1
        loto_results.append(
            {
                "assignment": rec["assignment"],
                "gained_all": rec["gained_all"],
                "n_gained_docs": len(gained_docs),
                "loto_replicated_docs": loto_hits,
            }
        )

    return {
        "f_unit_size": len(F_UNIT),
        "contested_signs_tested": CONTESTED_SIGNS,
        "active_signs_in_nonclosing_frac_sections": active_signs,
        "single_sign_space_tested": len(CONTESTED_SIGNS) * len(F_UNIT),
        "pair_sign_space_tested": total_pairs_tested,
        "single_sign_zero_regression_gains": single_gains,
        "single_sign_sp_frac_gains": single_sp_gains,
        "pair_sign_zero_regression_gains": pair_gains[:50],
        "pair_sign_zero_regression_gains_count": len(pair_gains),
        "pair_sign_sp_frac_gains": pair_sp_gains[:50],
        "pair_sign_sp_frac_gains_count": len(pair_sp_gains),
        "loto_validation": loto_results,
        "exact_permutation_distribution": perm_stats,
    }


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


def solve_class_b_rules(sections: list[dict]) -> list[dict]:
    base_table = BASELINES["corazza_H16_A24"]
    base_closing = eval_sections_with_table(sections, base_table)
    sp_frac_ids = {
        s["section_id"] for s in sections if s["strictly_preserved"] and s["fraction_dependent"]
    }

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
        gained = sorted(closing - base_closing)
        return {
            "rule": name,
            "total_closing": len(closing),
            "gained": gained,
            "gained_sp_frac": sorted(set(gained) & sp_frac_ids),
            "broken": sorted(base_closing - closing),
        }

    rules = [
        ("drop_first_addend_as_header", lambda s: s["addends"][1:] if len(s["addends"]) >= 2 else s["addends"]),
        ("exclude_KI_RO_entries", lambda s: [a for a in s["addends"] if "KI-RO" not in str(a.get("label") or "")]),
        ("trailing_contiguous_suffix_sum", lambda s: _best_suffix(s["addends"], s["total"], base_table)),
    ]
    label_counts = collections.Counter(
        a.get("label") for s in sections for a in s["addends"] if a.get("label")
    )
    for lbl, cnt in label_counts.most_common(12):
        if cnt >= 2:
            rules.append(
                (f"exclude_label:{lbl}", lambda s, l=lbl: [a for a in s["addends"] if a.get("label") != l])
            )
    return [eval_rule(name, fn) for name, fn in rules]


def main() -> None:
    v2 = json.loads(V2_PATH.read_text(encoding="utf-8"))
    sections = v2["sections"]

    mw_recs = parse_lineara_inscriptions()["records"]
    nav = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    nav_corr = json.loads(NAV_CORR_PATH.read_text(encoding="utf-8"))
    nav_errata = NAV_ERRATA_PATH.read_text(encoding="utf-8")
    nav_cont = json.loads(NAV_CONT_PATH.read_text(encoding="utf-8"))
    kap = json.loads(KAPHTOR_PATH.read_text(encoding="utf-8"))
    sigla = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))

    nav_idx = build_navarre_index(nav)
    sig_idx = build_sigla_index(sigla)

    p1 = audit_p1(sections, mw_recs, nav_idx, sig_idx, kap, nav_corr, nav_errata, nav_cont)
    p2 = analyze_p2_ha(sections)
    p3 = solve_p3_single_and_pair(sections)
    class_b = solve_class_b_rules(sections)

    payload = {
        "schema_version": "2.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "v2_counts": v2["counts"],
        "v2_baseline_summary": v2["baseline_summary"],
        "p1_audit": p1,
        "p2_ha_equations": p2,
        "p3_exact_rational_solver": p3,
        "class_b_accounting_rules": class_b,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build comprehensive Markdown report
    md = [
        "# Branch 2 v2 — Deep `p1` Cross-Edition Audit & `p2`/`p3` Exact-Rational Solver",
        "",
        f"- **Created (UTC):** `{payload['created_utc']}`",
        f"- **v2 Sections:** `{v2['counts']['total_sections']}` total, `{v2['counts']['strictly_preserved_sections']}` strictly preserved (`{v2['counts']['strictly_preserved_fraction_dependent']}` fraction-dependent, `{v2['counts']['strictly_preserved_integer_only']}` integer-only)",
        f"- **Baseline Closures (all 4 tables identical):** `{v2['baseline_summary']['corazza_H16_A24']['all_sections_closing']}/{v2['counts']['total_sections']}` all, `{v2['baseline_summary']['corazza_H16_A24']['fp_all_closing']}/{v2['counts']['strictly_preserved_sections']}` strictly preserved, `{v2['baseline_summary']['corazza_H16_A24']['fp_frac_closing']}/{v2['counts']['strictly_preserved_fraction_dependent']}` SP fraction-dependent",
        "",
        "## 1. `p1` Cross-Edition Discrepancy Audit",
        "",
        f"- **Non-closing v2 sections audited:** `{p1['non_closing_audited']}`",
        f"- **Sections with genuine cross-source or Navarre-contested diffs (excluding compound `JE` vs `J+E` encoding splits):** `{p1['genuine_cross_source_or_contested_diffs']}`",
        f"- **Sections with exact single-glyph / single-stroke residuals:** `{p1['exact_single_glyph_or_stroke_residuals']}`",
        f"- **Alternative-source closures under baseline values:** `{p1['alternative_source_closures_under_baseline']}`",
        "",
        "### High-Priority & Discrepancy Table",
        "",
        "| Section | SP? | Frac? | Δ (H16/A24) | Diagnostic | Atomic Frac Diff? | Num/TW Diff? | Contested? | GORILA / SigLA URL |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for a in p1["audits"]:
        if (
            a["high_priority"]
            or a["atomic_frac_diff_across_sources"]
            or a["num_diff_lineara_vs_kaphtor"]
            or a["navarre_contested_substantive"]
            or a["residual_diagnostic"]
        ):
            url_s = f"[GORILA]({a['sigla_edition_url']})" if a["sigla_edition_url"] else "—"
            cont_s = f"{len(a['navarre_contested_substantive'])} ({','.join(sorted({c['kind'] for c in a['navarre_contested_substantive']}))})" if a["navarre_contested_substantive"] else "0"
            md.append(
                f"| `{a['section_id']}` | `{a['strictly_preserved']}` | `{a['fraction_dependent']}` | "
                f"`{a['residual_H16_A24']}` | `{a['residual_diagnostic'] or '—'}` | "
                f"`{a['atomic_frac_diff_across_sources']}` | `num={a['num_diff_lineara_vs_kaphtor']},tw={a['tw_diff_lineara_vs_kaphtor']}` | "
                f"`{cont_s}` | {url_s} |"
            )

    md.extend(["", "### Detailed `p1` Dissection of High-Priority Tablets", ""])
    for a in p1["audits"]:
        if not a["high_priority"]:
            continue
        imgs = ", ".join(a["lineara_images"] + a["lineara_facsimile_images"]) or "none"
        md.append(
            f"- **`{a['section_id']}`** (`{a['section_type']}`, SP=`{a['strictly_preserved']}`, Δ=`{a['residual_H16_A24']}`, diag=`{a['residual_diagnostic']}`):"
        )
        md.append(
            f"  - Fractions: `lineara={a['lineara_fracs']}` vs `sigla={a['sigla_fracs']}` (atomic diff=`{a['atomic_frac_diff_across_sources']}`, encoding-only split=`{a['encoding_only_compound_split']}`)"
        )
        md.append(
            f"  - Sources & Images: GORILA=`{a['gorila_ref']}`, SigLA=`{a['sigla_edition_url']}`, lineara.xyz images=`{imgs}`"
        )
        md.append(
            f"  - Navarre logs: `errata={a['already_in_navarre_errata']}`, `corrections={a['navarre_corrections_count']}`, `contested_substantive={len(a['navarre_contested_substantive'])}`"
        )
        for c in a["navarre_contested_substantive"][:2]:
            md.append(f"    - Contested (`{c['kind']}`, `{c['status']}`): `{' | '.join(str(x)[:120] for x in c['readings'][:2])}`")

    md.extend([
        "",
        "## 2. `p2` (`H/A` Discriminant) Linear Constraints",
        "",
        "| Section | Type | SP? | Exact Equation (`c_H*H + c_A*A == rhs`) | Closing Standard `H/A` | Closing `F_UNIT` Pairs | Unique? |",
        "|---|---|---|---|---|---:|---|",
    ])
    for row in p2:
        md.append(
            f"| `{row['section_id']}` | `{row['section_type']}` | `{row['strictly_preserved']}` | `{row['equation']}` | "
            f"`{', '.join(row['closing_ha_variants']) or 'NONE'}` | `{row['n_closing_funit_pairs']}` | `{row['is_unique_discriminant']}` |"
        )

    md.extend([
        "",
        "## 3. `p3` Exact-Rational Single-Sign & Pair-Sign Solver (`F_UNIT`, Zero Regressions)",
        "",
        f"- **Candidate set `F_UNIT` (`{p3['f_unit_size']}` unit fractions):** `{[str(x) for x in F_UNIT]}`",
        f"- **Contested signs tested:** `{p3['contested_signs_tested']}`",
        f"- **Active contested signs in non-closing fraction-dependent sections:** `{p3['active_signs_in_nonclosing_frac_sections']}`",
        f"- **Single-sign assignments tested:** `{p3['single_sign_space_tested']}` -> zero-regression gains: `{len(p3['single_sign_zero_regression_gains'])}` (SP fraction-dependent gains: `{len(p3['single_sign_sp_frac_gains'])}`)",
        f"- **Pair-sign assignments tested:** `{p3['pair_sign_space_tested']}` -> zero-regression gains: `{p3['pair_sign_zero_regression_gains_count']}` (SP fraction-dependent gains: `{p3['pair_sign_sp_frac_gains_count']}`)",
    ])
    if p3["single_sign_zero_regression_gains"]:
        md.append("")
        md.append("### Single-Sign Zero-Regression Gains")
        for g in p3["single_sign_zero_regression_gains"]:
            md.append(f"- `{g['assignment']}` (was `{g['old_vals']}`): gains `{g['gained_all']}` (SP frac: `{g['gained_sp_frac']}`)")
    if p3["pair_sign_zero_regression_gains"]:
        md.append("")
        md.append("### Pair-Sign Zero-Regression Gains (top 15)")
        for g in p3["pair_sign_zero_regression_gains"][:15]:
            md.append(f"- `{g['assignment']}` (was `{g['old_vals']}`): gains `{g['gained_all']}` (SP frac: `{g['gained_sp_frac']}`)")
    if p3["loto_validation"]:
        md.append("")
        md.append("### LOTO Cross-Validation")
        for lr in p3["loto_validation"]:
            md.append(f"- `{lr['assignment']}`: gained_docs=`{lr['n_gained_docs']}`, loto_replicated=`{lr['loto_replicated_docs']}`")
    if p3["exact_permutation_distribution"]:
        md.append("")
        md.append("### Exact Permutation Distribution (SP Fraction-Dependent Gains >= +1)")
        md.append(f"- `{json.dumps(p3['exact_permutation_distribution'])}`")

    md.extend([
        "",
        "## 4. Class B Global Accounting Rules (Unaltered Integers, Corazza `H16/A24`)",
        "",
        "| Rule | Total Closing | Gained | Gained SP Frac | Broken |",
        "|---|---:|---|---|---|",
    ])
    for r in class_b:
        if r["gained"] or r["rule"] in ("drop_first_addend_as_header", "exclude_KI_RO_entries", "trailing_contiguous_suffix_sum"):
            md.append(
                f"| `{r['rule']}` | {r['total_closing']} | `{r['gained']}` | `{r['gained_sp_frac']}` | `{r['broken']}` |"
            )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print("P1 SUMMARY:", {k: v for k, v in p1.items() if k != "audits"})
    print("P2 EQUATIONS:", p2)
    print("P3 SUMMARY:", {k: v for k, v in p3.items() if k not in ("pair_sign_zero_regression_gains", "pair_sign_sp_frac_gains")})


if __name__ == "__main__":
    main()
