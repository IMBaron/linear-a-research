"""Branch 2B: Partial Win p1 — Cross-edition discrepancy audit on non-closing KU-RO sections.

Diffs lineara.xyz vs. Navarre-AI (corpus + corrections + ERRATA + contested) vs. SigLA vs. Kaphtor
on every non-closing KU-RO / PO-TO-KU-RO section, testing whether adopting an alternative documented
source reading closes the total exactly under baseline Corazza et al. (2021) values.
"""
from __future__ import annotations

import datetime
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "branch2_kuro"))
from parse_lineara_js import parse_lineara_inscriptions  # noqa: E402
from extract_kuro_sections import (  # noqa: E402
    BASELINES,
    FRAC_NAMES,
    build_navarre_index,
    build_sigla_index,
    eval_qty,
    norm_doc_key,
    parse_aegean_qty_raw,
)

PREREG_PATH = ROOT / "branch2_kuro" / "kuro_sections_prereg.json"
NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
NAV_CORR_PATH = ROOT / "data" / "pinned" / "navarre_corrections.json"
NAV_ERRATA_PATH = ROOT / "data" / "pinned" / "navarre_ERRATA.md"
NAV_CONT_PATH = ROOT / "data" / "pinned" / "navarre_contested.json"
KAPHTOR_PATH = ROOT / "data" / "pinned" / "kaphtor_corpus.json"
SIGLA_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"
OUT_JSON = ROOT / "reports" / "branch2_p1_discrepancies.json"
OUT_MD = ROOT / "reports" / "branch2_p1_discrepancies.md"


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


def main() -> None:
    prereg = json.loads(PREREG_PATH.read_text(encoding="utf-8"))
    mw_recs = parse_lineara_inscriptions()["records"]
    nav = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    nav_corr = json.loads(NAV_CORR_PATH.read_text(encoding="utf-8"))
    nav_errata = NAV_ERRATA_PATH.read_text(encoding="utf-8")
    nav_cont = json.loads(NAV_CONT_PATH.read_text(encoding="utf-8"))
    kap = json.loads(KAPHTOR_PATH.read_text(encoding="utf-8"))
    sigla = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))

    nav_idx = build_navarre_index(nav)
    sig_idx = build_sigla_index(sigla)

    # Index Navarre corrections & contested by normalized doc id
    corr_docs: set[str] = set()
    if isinstance(nav_corr, dict):
        for k in nav_corr:
            corr_docs.add(norm_doc_key(k))
    elif isinstance(nav_corr, list):
        for item in nav_corr:
            if isinstance(item, dict):
                for fk in ("id", "doc_id", "inscription"):
                    if item.get(fk):
                        corr_docs.add(norm_doc_key(str(item[fk])))

    cont_docs: set[str] = set()
    if isinstance(nav_cont, dict):
        for k in nav_cont:
            cont_docs.add(norm_doc_key(k))
    elif isinstance(nav_cont, list):
        for item in nav_cont:
            if isinstance(item, dict):
                for fk in ("id", "doc_id", "inscription"):
                    if item.get(fk):
                        cont_docs.add(norm_doc_key(str(item[fk])))

    audits = []
    for sec in prereg["sections"]:
        # Audit every section that fails to close under corazza_H16_A24 OR corazza_H32_A36
        closes_16 = sec["baseline_evals"]["corazza_H16_A24"]["closes"]
        closes_32 = sec["baseline_evals"]["corazza_H32_A36"]["closes"]
        closes_36 = sec["baseline_evals"]["corazza_H36_A32"]["closes"]
        if closes_16 and closes_32 and closes_36:
            continue

        did = sec["doc_id"]
        nd = norm_doc_key(did)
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

        num_diff_mw_kap = mw_nums != kap_nums
        frac_diff_sources = len({tuple(x) for x in [mw_fracs, kap_fracs, nav_ufracs] if x}) > 1 or (
            bool(sig_fracs) and bool(mw_fracs) and sig_fracs != mw_fracs
        )

        # Check if switching to kaphtor words makes section close
        kap_closes_h16 = False
        if num_diff_mw_kap and kap_r:
            # Re-evaluate using kaphtor's words directly via quick sum check
            k_tw = kap_r.get("transliteratedWords") or []
            k_ws = kap_r.get("words") or []
            # Find KU-RO total in kaphtor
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
                            kap_closes_h16 = True

        in_errata = (did in nav_errata) or (re.sub(r"(\D)(\d)", r"\1 \2", did) in nav_errata)
        in_corr = nd in corr_docs
        in_cont = nd in cont_docs

        # Diagnostic check on residual
        res_str = sec["baseline_evals"]["corazza_H16_A24"].get("residual_total_minus_sum")
        res_diag = None
        if res_str is not None:
            rf = Fraction(res_str)
            if rf.denominator == 1 and abs(rf.numerator) in (1, 2, 10, 20, 100):
                res_diag = f"exact_integer_stroke_delta ({rf})"
            else:
                for fn, fv in BASELINES["corazza_H16_A24"].items():
                    if abs(rf) == fv:
                        res_diag = f"exact_single_fraction_delta ({'+' if rf > 0 else '-'}{fn}={rf})"
                        break

        audits.append(
            {
                "section_id": sec["section_id"],
                "doc_id": did,
                "fully_preserved": sec["fully_preserved"],
                "fraction_dependent": sec["fraction_dependent"],
                "residual_H16_A24": res_str,
                "residual_H32_A36": sec["baseline_evals"]["corazza_H32_A36"].get("residual_total_minus_sum"),
                "residual_diagnostic": res_diag,
                "num_diff_lineara_vs_kaphtor": num_diff_mw_kap,
                "frac_diff_across_sources": frac_diff_sources,
                "kaphtor_closes_H16": kap_closes_h16,
                "lineara_nums": mw_nums,
                "kaphtor_nums": kap_nums,
                "lineara_fracs": mw_fracs,
                "navarre_unicode_fracs": nav_ufracs,
                "sigla_fracs": sig_fracs,
                "already_in_navarre_errata": in_errata,
                "already_in_navarre_corrections": in_corr,
                "already_in_navarre_contested": in_cont,
                "gorila_ref": sec.get("gorila_ref"),
            }
        )

    p1_hits = [a for a in audits if (a["num_diff_lineara_vs_kaphtor"] or a["frac_diff_across_sources"])]
    report = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "non_closing_sections_audited": len(audits),
        "sections_with_cross_source_diff": len(p1_hits),
        "audits": audits,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        "# Branch 2B — Partial Win `p1` Cross-Edition Discrepancy Audit",
        "",
        f"- **Created (UTC):** `{report['created_utc']}`",
        f"- **Non-closing KU-RO sections audited:** `{len(audits)}`",
        f"- **Sections with cross-source numeral/fraction disagreement:** `{len(p1_hits)}`",
        "",
        "## Cross-Source Disagreements on Non-Closing KU-RO Sections",
        "",
        "| Section | Preserved? | Frac-Dep? | Residual (H16/A24) | Diagnostic | Num Diff? | Frac Diff? | In Navarre Errata/Corr? |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for a in p1_hits:
        md.append(
            f"| `{a['section_id']}` | `{a['fully_preserved']}` | `{a['fraction_dependent']}` | `{a['residual_H16_A24']}` | "
            f"`{a['residual_diagnostic']}` | `{a['num_diff_lineara_vs_kaphtor']}` | `{a['frac_diff_across_sources']}` | "
            f"`err={a['already_in_navarre_errata']}, corr={a['already_in_navarre_corrections']}` |"
        )

    md.extend(["", "## All Non-Closing Fraction-Dependent Sections (Detailed)"])
    for a in [x for x in audits if x["fraction_dependent"]]:
        md.append(
            f"- **`{a['section_id']}`** (preserved=`{a['fully_preserved']}`, GORILA=`{a['gorila_ref']}`): "
            f"Δ(H16/A24)=`{a['residual_H16_A24']}`, Δ(H32/A36)=`{a['residual_H32_A36']}`, diag=`{a['residual_diagnostic']}` | "
            f"lineara_fracs=`{a['lineara_fracs']}`, nav_fracs=`{a['navarre_unicode_fracs']}`, sigla_fracs=`{a['sigla_fracs']}`"
        )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print(f"Non-closing audited: {len(audits)}, cross-source diffs: {len(p1_hits)}")
    for a in p1_hits:
        print(f"  DIFF {a['section_id']}: frac_dep={a['fraction_dependent']} fp={a['fully_preserved']} res16={a['residual_H16_A24']} kap_closes={a['kaphtor_closes_H16']} sig_f={a['sigla_fracs']} lin_f={a['lineara_fracs']}")


if __name__ == "__main__":
    main()
