"""Branch 2A: Independent multi-source KU-RO / PO-TO-KU-RO extraction & Corazza et al. (2021) baseline.

Cross-references:
  - mwenge/lineara.xyz (pinned LinearAInscriptions.js via strict Python parser)
  - Navarre-AI/linear-a (pinned navarre_corpus.json for SigLA fraction certainty & gorila_ref)
  - plasma-ai/kaphtor (pinned kaphtor_corpus.json + kaphtor_sigla_db.json)

Uses exact fractions.Fraction arithmetic throughout.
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
from parse_lineara_js import parse_lineara_inscriptions  # noqa: E402

NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
KAPHTOR_PATH = ROOT / "data" / "pinned" / "kaphtor_corpus.json"
SIGLA_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"
OUT_JSON = ROOT / "branch2_kuro" / "kuro_sections_prereg.json"
OUT_MD = ROOT / "reports" / "branch2_kuro_baseline.md"

LACUNA_CHARS = {chr(cp) for cp in range(0x1076B, 0x10770)}

# Unicode codepoint -> canonical GORILA/Corazza fraction label
FRAC_NAMES: dict[int, str] = {
    0x10740: "A",     # A701
    0x10741: "B",     # A702
    0x10742: "D",     # A703
    0x10743: "E",     # A704
    0x10744: "F",     # A705
    0x10745: "H",     # A706
    0x10746: "J",     # A707
    0x10747: "K",     # A708
    0x10748: "L",     # A709 (excluded in Corazza)
    0x10749: "L2",    # A709-2
    0x1074A: "L3",    # A709-3
    0x1074B: "L4",    # A709-4
    0x1074C: "L6",    # A709-6
    0x1074D: "W",     # A710
    0x1074E: "X",     # A711
    0x1074F: "Y",     # A712
    0x10750: "OMEGA", # A713
    0x10751: "ABB",   # A714
    0x10752: "BB",    # A715
    0x10753: "DD",    # A717
    0x10754: "EE",    # A726
    0x10755: "JE",    # A732
}

SECURE_FRACS = {"J", "E", "F"}

CORAZZA_BASE: dict[str, Fraction] = {
    "J": Fraction(1, 2),
    "E": Fraction(1, 4),
    "F": Fraction(1, 8),
    "B": Fraction(1, 5),
    "D": Fraction(1, 6),
    "K": Fraction(1, 10),
    "L2": Fraction(1, 20),
    "L3": Fraction(1, 30),
    "L4": Fraction(1, 40),
    "L6": Fraction(1, 60),
    "X": Fraction(1, 12),
    "W": Fraction(2, 5),
    "BB": Fraction(2, 5),
    "DD": Fraction(1, 3),
    "JE": Fraction(3, 4),
    "EE": Fraction(1, 2),
}

BASELINES: dict[str, dict[str, Fraction]] = {
    "corazza_H32_A36": {**CORAZZA_BASE, "H": Fraction(1, 32), "A": Fraction(1, 36), "ABB": Fraction(1, 36) + Fraction(2, 5)},
    "corazza_H36_A32": {**CORAZZA_BASE, "H": Fraction(1, 36), "A": Fraction(1, 32), "ABB": Fraction(1, 32) + Fraction(2, 5)},
    "corazza_H16_A24": {**CORAZZA_BASE, "H": Fraction(1, 16), "A": Fraction(1, 24), "ABB": Fraction(1, 24) + Fraction(2, 5)},
    "bennett_1950": {
        **CORAZZA_BASE,
        "B": Fraction(1, 3),
        "D": Fraction(1, 5),
        "DD": Fraction(2, 5),
        "K": Fraction(1, 16),
        "L2": Fraction(1, 12),
        "H": Fraction(1, 16),
        "A": Fraction(1, 24),
        "ABB": Fraction(1, 24) + Fraction(2, 3),
    },
}


def parse_aegean_qty_raw(raw_str: str) -> dict | None:
    """Parse raw Unicode Aegean numerals + Linear A fractions into exact int + fraction list."""
    int_val = 0
    fracs: list[str] = []
    saw = False
    for ch in raw_str:
        cp = ord(ch)
        if 0x10107 <= cp <= 0x1010F:
            int_val += cp - 0x10106
            saw = True
        elif 0x10110 <= cp <= 0x10118:
            int_val += (cp - 0x1010F) * 10
            saw = True
        elif 0x10119 <= cp <= 0x10121:
            int_val += (cp - 0x10118) * 100
            saw = True
        elif 0x10122 <= cp <= 0x1012A:
            int_val += (cp - 0x10121) * 1000
            saw = True
        elif cp in FRAC_NAMES:
            fracs.append(FRAC_NAMES[cp])
            saw = True
    if not saw:
        return None
    return {"int": int_val, "fracs": fracs, "raw": raw_str}


def eval_qty(q: dict, table: dict[str, Fraction]) -> Fraction | None:
    val = Fraction(q["int"])
    for f in q["fracs"]:
        if f not in table:
            return None
        val += table[f]
    return val


def norm_doc_key(fid: str) -> str:
    return re.sub(r"\s+", "", fid).upper()


def build_navarre_index(nav: dict) -> dict[str, dict]:
    idx: dict[str, dict] = {}
    for k, v in nav.items():
        idx[norm_doc_key(k)] = v
        if v.get("lineara_id"):
            idx[norm_doc_key(v["lineara_id"])] = v
        if v.get("sigla_id"):
            idx[norm_doc_key(v["sigla_id"])] = v
    return idx


def build_sigla_index(sigla_db: dict) -> dict[str, dict]:
    docs = sigla_db.get("documents", sigla_db)
    idx: dict[str, dict] = {}
    for sid, doc in docs.items():
        idx[norm_doc_key(sid)] = doc
        for k in ("corpus_id", "corpus_key"):
            if doc.get(k):
                idx[norm_doc_key(doc[k])] = doc
    return idx


def extract_sections_from_record(
    doc_id: str,
    tw: list[str],
    ws: list[str],
    raw_transcription: str,
    nav_rec: dict | None,
    sig_doc: dict | None,
) -> list[dict]:
    """Extract every KU-RO / PO-TO-KU-RO section on a face."""
    n = min(len(tw), len(ws))
    # Build merged item stream: each entry is ("QTY", qty_dict, idx_span, dmg_flag) or ("TOK", tok_str, idx, dmg_flag)
    stream: list[dict] = []
    i = 0
    while i < n:
        tok = str(tw[i])
        raw = str(ws[i])
        if tok in ("\n", "\U00010101", "—", "–", ""):
            i += 1
            continue
        dmg = any(ch in tok for ch in "[]?…") or any(ch in raw for ch in LACUNA_CHARS)
        has_syll = any(0x10600 <= ord(c) <= 0x1073F for c in raw)
        q = None if has_syll else parse_aegean_qty_raw(raw)
        if q is not None:
            j = i + 1
            comb_int = q["int"]
            comb_fracs = list(q["fracs"])
            comb_raw = raw
            comb_dmg = dmg
            while j < n:
                if str(tw[j]) in ("\U00010101", ""):
                    j += 1
                    continue
                if str(tw[j]) == "\n":
                    break
                r2 = str(ws[j])
                if any(0x10600 <= ord(c) <= 0x1073F for c in r2):
                    break
                q2 = parse_aegean_qty_raw(r2)
                if q2 is not None:
                    comb_int += q2["int"]
                    comb_fracs.extend(q2["fracs"])
                    comb_raw += " " + r2
                    if any(ch in str(tw[j]) for ch in "[]?…") or any(ch in r2 for ch in LACUNA_CHARS):
                        comb_dmg = True
                    j += 1
                else:
                    break
            stream.append(
                {
                    "kind": "QTY",
                    "qty": {"int": comb_int, "fracs": comb_fracs, "raw": comb_raw},
                    "idx": i,
                    "damaged": comb_dmg,
                }
            )
            i = j
        else:
            stream.append({"kind": "TOK", "tok": tok, "raw": raw, "idx": i, "damaged": dmg})
            i += 1

    # Check Navarre/SigLA fraction certainty on this face
    nav_frac_uncertain = False
    nav_frac_signs: list[dict] = []
    if nav_rec:
        for sg in (nav_rec.get("signs") or []):
            if sg.get("role") == "fraction" or str(sg.get("type") or "").startswith("A7"):
                nav_frac_signs.append({"type": sg.get("type"), "certain": sg.get("certain"), "n": sg.get("n")})
                if sg.get("certain") is False:
                    nav_frac_uncertain = True

    sig_frac_uncertain = False
    sig_frac_signs: list[dict] = []
    if sig_doc:
        for p in (sig_doc.get("positions") or []):
            if p.get("role") == "fraction":
                names = [s.get("name") or s.get("code") for s in (p.get("signs") or [])]
                sig_frac_signs.append(
                    {"pos": p.get("position"), "names": names, "certain": p.get("certain"), "erased": p.get("erased")}
                )
                if p.get("certain") is False or p.get("erased"):
                    sig_frac_uncertain = True

    # Locate all KU-RO / PO-TO-KU-RO tokens in stream
    sections: list[dict] = []
    last_sec_end = 0
    sec_num = 0
    for idx, item in enumerate(stream):
        if item["kind"] != "TOK":
            continue
        t_clean = item["tok"].replace("[", "").replace("]", "").replace("?", "")
        if "KU-RO" not in t_clean:
            continue
        sec_num += 1
        kuro_tok = item["tok"]
        is_grand = "PO-TO-KU-RO" in t_clean

        # Total is the immediately following QTY if present
        total_item = stream[idx + 1] if (idx + 1 < len(stream) and stream[idx + 1]["kind"] == "QTY") else None
        # Collect addends since last_sec_end (for grand total PO-TO-KU-RO, also track all preceding items)
        sub_slice = stream[last_sec_end:idx]
        addends = []
        for si, s_item in enumerate(sub_slice):
            if s_item["kind"] == "QTY":
                prev_tok = sub_slice[si - 1]["tok"] if si > 0 and sub_slice[si - 1]["kind"] == "TOK" else None
                addends.append({"qty": s_item["qty"], "label": prev_tok, "damaged": s_item["damaged"]})

        # Check damage inside section
        raw_section_dmg = (
            item["damaged"]
            or (total_item is None)
            or (total_item["damaged"] if total_item else True)
            or any(a["damaged"] for a in addends)
            or any(s["damaged"] for s in sub_slice)
        )
        # Check raw transcription for lacuna chars on the face (note: if face has lacuna, flag it explicitly)
        face_has_lacuna = any(ch in LACUNA_CHARS for ch in (raw_transcription or ""))

        all_fracs = [f for a in addends for f in a["qty"]["fracs"]]
        if total_item:
            all_fracs.extend(total_item["qty"]["fracs"])
        uniq_fracs = sorted(set(all_fracs))
        is_frac_dep = len(uniq_fracs) > 0
        has_contested = any(f not in SECURE_FRACS for f in uniq_fracs)

        fully_preserved = (
            (not raw_section_dmg)
            and (total_item is not None)
            and (len(addends) >= 1)
            and (not (is_frac_dep and (nav_frac_uncertain or sig_frac_uncertain)))
        )

        # Evaluate baselines
        evals: dict[str, dict] = {}
        for bname, btable in BASELINES.items():
            if total_item is None:
                evals[bname] = {"status": "missing_total", "closes": False}
                continue
            tv = eval_qty(total_item["qty"], btable)
            avs = [eval_qty(a["qty"], btable) for a in addends]
            if tv is None or any(v is None for v in avs):
                evals[bname] = {"status": "unknown_fraction_sign", "closes": False}
                continue
            s_val = sum(avs, Fraction(0))
            diff = tv - s_val
            evals[bname] = {
                "status": "exact_close" if diff == 0 else "mismatch",
                "closes": diff == 0,
                "sum": str(s_val),
                "total": str(tv),
                "residual_total_minus_sum": str(diff),
            }

        sections.append(
            {
                "section_id": f"{doc_id}#sec{sec_num}",
                "doc_id": doc_id,
                "kuro_token": kuro_tok,
                "is_grand_total": is_grand,
                "n_addends": len(addends),
                "addends": addends,
                "total": total_item["qty"] if total_item else None,
                "unique_fractions": uniq_fracs,
                "fraction_dependent": is_frac_dep,
                "has_contested_fraction": has_contested,
                "integer_only": not is_frac_dep,
                "section_damaged_in_text": raw_section_dmg,
                "face_has_lacuna_glyph": face_has_lacuna,
                "navarre_frac_uncertain": nav_frac_uncertain,
                "sigla_frac_uncertain": sig_frac_uncertain,
                "fully_preserved": fully_preserved,
                "gorila_ref": nav_rec.get("gorila_ref") if nav_rec else None,
                "navarre_frac_signs": nav_frac_signs,
                "sigla_frac_signs": sig_frac_signs,
                "baseline_evals": evals,
            }
        )
        last_sec_end = idx + (2 if total_item else 1)

    return sections


def main() -> None:
    mw_parsed = parse_lineara_inscriptions()
    mw_recs = mw_parsed["records"]
    nav = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    kap = json.loads(KAPHTOR_PATH.read_text(encoding="utf-8"))
    sigla = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))

    nav_idx = build_navarre_index(nav)
    sig_idx = build_sigla_index(sigla)

    # Scan union of docs containing KU-RO in lineara.xyz OR kaphtor
    kuro_doc_ids: set[str] = set()
    for did, rec in mw_recs.items():
        if any("KU-RO" in str(w) for w in (rec.get("transliteratedWords") or [])):
            kuro_doc_ids.add(did)
    for did, rec in kap.items():
        if any("KU-RO" in str(w) for w in (rec.get("transliteratedWords") or [])):
            kuro_doc_ids.add(did)

    all_sections: list[dict] = []
    for did in sorted(kuro_doc_ids):
        mw_r = mw_recs.get(did)
        kap_r = kap.get(did)
        # Prefer mwenge/lineara.xyz as primary per V3R1T4S criterion, fall back to kaphtor if missing/parse-error
        src = "lineara.xyz" if mw_r else "kaphtor_fallback"
        rec = mw_r or kap_r
        assert rec is not None
        tw = rec.get("transliteratedWords") or []
        ws = rec.get("words") or []
        tr = rec.get("transcription") or ""
        nav_r = nav_idx.get(norm_doc_key(did))
        sig_r = sig_idx.get(norm_doc_key(did))
        secs = extract_sections_from_record(did, tw, ws, tr, nav_r, sig_r)
        for s in secs:
            s["primary_source"] = src
            s["also_in_kaphtor"] = did in kap
            s["also_in_lineara"] = did in mw_recs
        all_sections.extend(secs)

    # Summary counts
    fp = [s for s in all_sections if s["fully_preserved"]]
    fp_frac = [s for s in fp if s["fraction_dependent"]]
    fp_int = [s for s in fp if s["integer_only"]]
    all_frac = [s for s in all_sections if s["fraction_dependent"]]

    baseline_summary = {}
    for bname in BASELINES:
        baseline_summary[bname] = {
            "all_sections_closing": sum(1 for s in all_sections if s["baseline_evals"][bname]["closes"]),
            "fp_all_closing": sum(1 for s in fp if s["baseline_evals"][bname]["closes"]),
            "fp_frac_closing": sum(1 for s in fp_frac if s["baseline_evals"][bname]["closes"]),
            "fp_frac_nonclosing": sum(1 for s in fp_frac if not s["baseline_evals"][bname]["closes"]),
            "fp_int_closing": sum(1 for s in fp_int if s["baseline_evals"][bname]["closes"]),
        }

    payload = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "kuro_docs_found": len(kuro_doc_ids),
            "total_sections": len(all_sections),
            "fully_preserved_sections": len(fp),
            "fully_preserved_fraction_dependent": len(fp_frac),
            "fully_preserved_integer_only": len(fp_int),
            "all_fraction_dependent_sections": len(all_frac),
        },
        "baseline_summary": baseline_summary,
        "sections": all_sections,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        "# Branch 2A — KU-RO / PO-TO-KU-RO Pre-Registration & Corazza et al. (2021) Baseline",
        "",
        f"- **Created (UTC):** `{payload['created_utc']}`",
        f"- **KU-RO / PO-TO-KU-RO documents found:** `{len(kuro_doc_ids)}` (`{len(all_sections)}` sections)",
        f"- **Fully preserved sections:** `{len(fp)}` (`{len(fp_frac)}` fraction-dependent, `{len(fp_int)}` integer-only)",
        f"- **All fraction-dependent sections (incl. damaged):** `{len(all_frac)}`",
        "",
        "## Baseline Closure Counts",
        "",
        "| Baseline | All Closing | Fully Preserved Closing | FP Fraction-Dep Closing | FP Fraction-Dep Non-Closing | FP Integer-Only Closing |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for bname, bs in baseline_summary.items():
        md.append(
            f"| `{bname}` | {bs['all_sections_closing']}/{len(all_sections)} | {bs['fp_all_closing']}/{len(fp)} | "
            f"{bs['fp_frac_closing']}/{len(fp_frac)} | {bs['fp_frac_nonclosing']}/{len(fp_frac)} | {bs['fp_int_closing']}/{len(fp_int)} |"
        )

    md.extend([
        "",
        "## All Fraction-Dependent KU-RO Sections (Strict & Damaged)",
        "",
        "| Section | Token | Preserved? | Fractions | Total | Corazza H16/A24 Sum (Diff) | H32/A36 Diff | H36/A32 Diff |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for s in all_frac:
        e16 = s["baseline_evals"]["corazza_H16_A24"]
        e32 = s["baseline_evals"]["corazza_H32_A36"]
        e36 = s["baseline_evals"]["corazza_H36_A32"]
        tot_s = f"{s['total']['int']}+{'+'.join(s['total']['fracs'])}" if s["total"] else "NONE"
        md.append(
            f"| `{s['section_id']}` | `{s['kuro_token']}` | `{s['fully_preserved']}` | `{','.join(s['unique_fractions'])}` | "
            f"`{tot_s}` | `{e16.get('sum','?')} (Δ={e16.get('residual_total_minus_sum', e16['status'])})` | "
            f"`{e32.get('residual_total_minus_sum', e32['status'])}` | `{e36.get('residual_total_minus_sum', e36['status'])}` |"
        )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print("COUNTS:", json.dumps(payload["counts"]))
    print("BASELINES:", json.dumps(baseline_summary, indent=2))


if __name__ == "__main__":
    main()
