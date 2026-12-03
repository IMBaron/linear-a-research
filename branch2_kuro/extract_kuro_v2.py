"""Branch 2 v2: Columnar, Multi-Face, & Per-Numeral Preservation KU-RO / PO-TO-KU-RO Extractor.

Upgrades v1 (extract_kuro_sections.py) in two structural ways:
  1. Per-numeral / per-fraction preservation check (V3R1T4S criterion 1):
     - Checks brackets, uncertainty, and lacuna glyphs (U+1076B..U+1076F) specifically on
       item numerals, fraction signs, the KU-RO / PO-TO-KU-RO total, and lacunae in quantity slots.
     - Does NOT disqualify a section solely because an unrelated header word carries a bracket
       (e.g., TE+RO[ on HT 104); records `header_word_only_damage` separately for transparency.
     - Verifies `certain=True` on fraction signs in navarre_corpus.json and kaphtor_sigla_db.json.
  2. Multi-column & multi-face accounting:
     - Extracts parallel commodity-tagged columns cleanly (HT 123+124a OLIV / *308 / KI-RO;
       HT 118 main / KI; HT 116a+b GRA / *304 / OLE; PH(?) 31a CAPm+KU / *21M / *21F;
       and commodity-tagged KU-RO totals such as HT 127b *307, HT 39 *414+A, ZA 15b VIN).
     - Pairs PO-TO-KU-RO grand totals (HT 122b, HT 131b) with companion faces (HT 122a, HT 131a)
       via `parent_object` in navarre_corpus.json, testing both (i) sum of preceding KU-RO
       subtotals across a+b (and subtotal+post-KU-RO remainder) and (ii) sum of all raw items a+b.
     - Audits all 2-face KU-RO tablets (HT 9, 11, 25, 27, 46, 85, 94, 110, 116, 117, 122,
       123+124, 127, 131, PH(?) 31, ZA 15) for own-face vs. wrap-from-face-a summation.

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
OUT_JSON = ROOT / "branch2_kuro" / "kuro_sections_v2.json"
OUT_MD = ROOT / "reports" / "branch2_v2_baseline.md"

LACUNA_CHARS = {chr(cp) for cp in range(0x1076B, 0x10770)}

FRAC_NAMES: dict[int, str] = {
    0x10740: "A",      # A701
    0x10741: "B",      # A702
    0x10742: "D",      # A703
    0x10743: "E",      # A704
    0x10744: "F",      # A705
    0x10745: "H",      # A706
    0x10746: "J",      # A707
    0x10747: "K",      # A708
    0x10748: "L",      # A709
    0x10749: "L2",     # A709-2
    0x1074A: "L3",     # A709-3
    0x1074B: "L4",     # A709-4
    0x1074C: "L6",     # A709-6
    0x1074D: "W",      # A710
    0x1074E: "X",      # A711
    0x1074F: "Y",      # A712
    0x10750: "OMEGA",  # A713
    0x10751: "ABB",    # A714
    0x10752: "BB",     # A715
    0x10753: "DD",     # A717
    0x10754: "EE",     # A726
    0x10755: "JE",     # A732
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
    "corazza_H32_A36": {
        **CORAZZA_BASE,
        "H": Fraction(1, 32),
        "A": Fraction(1, 36),
        "ABB": Fraction(1, 36) + Fraction(2, 5),
    },
    "corazza_H36_A32": {
        **CORAZZA_BASE,
        "H": Fraction(1, 36),
        "A": Fraction(1, 32),
        "ABB": Fraction(1, 32) + Fraction(2, 5),
    },
    "corazza_H16_A24": {
        **CORAZZA_BASE,
        "H": Fraction(1, 16),
        "A": Fraction(1, 24),
        "ABB": Fraction(1, 24) + Fraction(2, 5),
    },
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
    return re.sub(r"\s+", "", str(fid)).upper()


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


def is_lacuna_only_token(tok: str, raw: str) -> bool:
    raw_stripped = raw.strip()
    if raw_stripped and all(ch in LACUNA_CHARS for ch in raw_stripped):
        return True
    tok_stripped = tok.strip()
    if tok_stripped and all(ch in LACUNA_CHARS for ch in tok_stripped):
        return True
    return False


def has_damage_marker(tok: str, raw: str) -> bool:
    return any(ch in tok for ch in "[]?…") or any(ch in raw for ch in LACUNA_CHARS)


def build_token_stream(tw: list[str], ws: list[str]) -> list[dict]:
    """Build merged token stream preserving line numbers, lacuna-only tokens, and per-token damage."""
    n = min(len(tw), len(ws))
    stream: list[dict] = []
    line_no = 0
    i = 0
    while i < n:
        tok = str(tw[i])
        raw = str(ws[i])
        if tok == "\n":
            line_no += 1
            i += 1
            continue
        if tok in ("\U00010101", "–", ""):
            i += 1
            continue
        if tok == "—":
            stream.append({"kind": "RULE", "tok": tok, "raw": raw, "idx": i, "line": line_no, "damaged": False})
            i += 1
            continue
        if is_lacuna_only_token(tok, raw):
            stream.append(
                {
                    "kind": "LACUNA",
                    "tok": tok,
                    "raw": raw,
                    "idx": i,
                    "line": line_no,
                    "damaged": True,
                }
            )
            i += 1
            continue

        dmg = has_damage_marker(tok, raw)
        has_syll = any(0x10600 <= ord(c) <= 0x1073F for c in raw)
        q = None if has_syll else parse_aegean_qty_raw(raw)
        if q is not None:
            j = i + 1
            comb_int = q["int"]
            comb_fracs = list(q["fracs"])
            comb_raw = raw
            comb_tw = tok
            comb_dmg = dmg
            while j < n:
                t2 = str(tw[j])
                r2 = str(ws[j])
                if t2 in ("\U00010101", ""):
                    j += 1
                    continue
                if t2 == "\n":
                    break
                if is_lacuna_only_token(t2, r2):
                    comb_dmg = True
                    comb_raw += " " + r2
                    j += 1
                    continue
                if any(0x10600 <= ord(c) <= 0x1073F for c in r2):
                    break
                q2 = parse_aegean_qty_raw(r2)
                if q2 is not None:
                    comb_int += q2["int"]
                    comb_fracs.extend(q2["fracs"])
                    comb_raw += " " + r2
                    comb_tw += " " + t2
                    if has_damage_marker(t2, r2):
                        comb_dmg = True
                    j += 1
                else:
                    break
            stream.append(
                {
                    "kind": "QTY",
                    "qty": {"int": comb_int, "fracs": comb_fracs, "raw": comb_raw},
                    "tw_text": comb_tw,
                    "idx": i,
                    "line": line_no,
                    "damaged": comb_dmg,
                }
            )
            i = j
        else:
            stream.append(
                {
                    "kind": "TOK",
                    "tok": tok,
                    "raw": raw,
                    "idx": i,
                    "line": line_no,
                    "damaged": dmg,
                    "leading_lacuna": bool(raw) and raw[0] in LACUNA_CHARS,
                    "trailing_lacuna": bool(raw) and raw[-1] in LACUNA_CHARS,
                }
            )
            i += 1
    return stream


def inspect_frac_certainty(nav_rec: dict | None, sig_doc: dict | None) -> dict:
    nav_uncertain = False
    nav_signs: list[dict] = []
    if nav_rec:
        for sg in (nav_rec.get("signs") or []):
            if sg.get("role") == "fraction" or str(sg.get("type") or "").startswith("A7"):
                nav_signs.append(
                    {"type": sg.get("type"), "certain": sg.get("certain"), "n": sg.get("n")}
                )
                if sg.get("certain") is False:
                    nav_uncertain = True

    sig_uncertain = False
    sig_signs: list[dict] = []
    if sig_doc:
        for p in (sig_doc.get("positions") or []):
            if p.get("role") == "fraction":
                names = [s.get("name") or s.get("code") for s in (p.get("signs") or [])]
                sig_signs.append(
                    {
                        "pos": p.get("position"),
                        "names": names,
                        "certain": p.get("certain"),
                        "erased": p.get("erased"),
                    }
                )
                if p.get("certain") is False or p.get("erased"):
                    sig_uncertain = True

    return {
        "nav_uncertain": nav_uncertain,
        "nav_signs": nav_signs,
        "sig_uncertain": sig_uncertain,
        "sig_signs": sig_signs,
    }


def evaluate_baselines(addends: list[dict], total_qty: dict | None) -> dict[str, dict]:
    evals: dict[str, dict] = {}
    for bname, btable in BASELINES.items():
        if total_qty is None:
            evals[bname] = {"status": "missing_total", "closes": False}
            continue
        tv = eval_qty(total_qty, btable)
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
    return evals


def detect_lacuna_in_quantity_slot(sub_slice: list[dict], addend_lines: set[int]) -> tuple[bool, list[str]]:
    """Detect whether a lacuna glyph sits in a quantity slot (missing item or missing numeral)."""
    # If a horizontal rule (—) separates a pure header block (zero QTYs before it) from the item list,
    # inspect only tokens after the rule for quantity-slot lacunae (header damage is tracked separately).
    effective_slice = sub_slice
    for r_i, it in enumerate(sub_slice):
        if it["kind"] == "RULE":
            if not any(x["kind"] == "QTY" for x in sub_slice[:r_i]):
                effective_slice = sub_slice[r_i + 1 :]
    reasons: list[str] = []
    for k, it in enumerate(effective_slice):
        if it["kind"] == "LACUNA":
            reasons.append(f"standalone_lacuna_line_{it['line']}")
        elif it["kind"] == "TOK" and it.get("trailing_lacuna"):
            has_qty_same_line = any(
                x["kind"] == "QTY" and x["line"] == it["line"] for x in effective_slice
            )
            if not has_qty_same_line:
                reasons.append(f"trailing_lacuna_without_qty:{it['tok']}_line_{it['line']}")
        elif it["kind"] == "TOK" and it.get("leading_lacuna") and it["line"] == 0:
            reasons.append(f"top_of_tablet_lacuna:{it['tok']}_line_0")
    return (len(reasons) > 0, reasons)


def build_section_record(
    section_id: str,
    doc_id: str,
    section_type: str,
    kuro_token: str,
    is_grand_total: bool,
    commodity_tag: str | None,
    addends: list[dict],
    total_item: dict | None,
    kuro_damaged: bool,
    lacuna_in_qty_slot: bool,
    lacuna_reasons: list[str],
    header_word_damage_tokens: list[str],
    face_has_lacuna: bool,
    cert: dict,
    nav_rec: dict | None,
    primary_source: str,
    also_in_kaphtor: bool,
    also_in_lineara: bool,
    extra: dict | None = None,
) -> dict:
    total_qty = total_item["qty"] if total_item else None
    total_damaged = True if total_item is None else bool(total_item.get("damaged", False))
    addend_qty_damaged = any(bool(a.get("damaged", False)) for a in addends)

    all_fracs = [f for a in addends for f in a["qty"]["fracs"]]
    if total_qty:
        all_fracs.extend(total_qty["fracs"])
    uniq_fracs = sorted(set(all_fracs))
    is_frac_dep = len(uniq_fracs) > 0
    has_contested = any(f not in SECURE_FRACS for f in uniq_fracs)

    qty_or_structure_damaged = (
        kuro_damaged or total_damaged or addend_qty_damaged or lacuna_in_qty_slot
    )
    header_word_only_damage = (not qty_or_structure_damaged) and (len(header_word_damage_tokens) > 0)

    strictly_preserved = (
        (not qty_or_structure_damaged)
        and (total_qty is not None)
        and (len(addends) >= 1)
        and (not (is_frac_dep and (cert["nav_uncertain"] or cert["sig_uncertain"])))
    )

    rec = {
        "section_id": section_id,
        "doc_id": doc_id,
        "section_type": section_type,
        "kuro_token": kuro_token,
        "is_grand_total": is_grand_total,
        "commodity_tag": commodity_tag,
        "n_addends": len(addends),
        "addends": addends,
        "total": total_qty,
        "unique_fractions": uniq_fracs,
        "fraction_dependent": is_frac_dep,
        "has_contested_fraction": has_contested,
        "integer_only": not is_frac_dep,
        "kuro_damaged": kuro_damaged,
        "total_damaged": total_damaged,
        "addend_qty_damaged": addend_qty_damaged,
        "lacuna_in_quantity_slot": lacuna_in_qty_slot,
        "lacuna_reasons": lacuna_reasons,
        "header_word_only_damage": header_word_only_damage,
        "header_word_damage_tokens": header_word_damage_tokens,
        "face_has_lacuna_glyph": face_has_lacuna,
        "navarre_frac_uncertain": cert["nav_uncertain"],
        "sigla_frac_uncertain": cert["sig_uncertain"],
        "strictly_preserved": strictly_preserved,
        "gorila_ref": nav_rec.get("gorila_ref") if nav_rec else None,
        "navarre_frac_signs": cert["nav_signs"],
        "sigla_frac_signs": cert["sig_signs"],
        "primary_source": primary_source,
        "also_in_kaphtor": also_in_kaphtor,
        "also_in_lineara": also_in_lineara,
        "baseline_evals": evaluate_baselines(addends, total_qty),
    }
    if extra:
        rec.update(extra)
    return rec


def extract_ht123_124a_columns(
    stream: list[dict],
    face_has_lacuna: bool,
    cert: dict,
    nav_rec: dict | None,
    primary_source: str,
    also_in_kaphtor: bool,
    also_in_lineara: bool,
) -> list[dict]:
    """Cleanly extract the 3 parallel accounting columns on HT 123+124a: OLIV, *308, KI-RO."""
    # Find the KU-RO OLIV summary start
    kuro_oliv_idx = next(
        i for i, x in enumerate(stream) if x["kind"] == "TOK" and "KU-RO" in x["tok"]
    )
    body = stream[:kuro_oliv_idx]
    footer = stream[kuro_oliv_idx:]

    # Parse body rows by column tag
    col_addends: dict[str, list[dict]] = {"OLIV": [], "*308": [], "KI-RO": []}
    col_header_dmg: dict[str, list[str]] = {"OLIV": [], "*308": [], "KI-RO": []}
    for i, it in enumerate(body):
        if it["kind"] == "QTY":
            prev = body[i - 1] if i > 0 and body[i - 1]["kind"] == "TOK" else None
            tag = prev["tok"] if prev else None
            if tag in col_addends:
                col_addends[tag].append(
                    {"qty": it["qty"], "label": tag, "damaged": it["damaged"]}
                )
                if prev and prev["damaged"]:
                    col_header_dmg[tag].append(prev["tok"])

    # Footer:
    #   KU-RO OLIV 93 1/2
    #   *308 KU-RO ]25 H
    #   KI-RO 6[
    oliv_tot = None
    s308_tot = None
    kiro_tot = None
    s308_kuro_dmg = False
    for i, it in enumerate(footer):
        if it["kind"] == "TOK" and it["tok"] == "OLIV" and i + 1 < len(footer) and footer[i + 1]["kind"] == "QTY":
            oliv_tot = footer[i + 1]
        elif it["kind"] == "TOK" and it["tok"] == "KU-RO" and i > 0 and footer[i - 1]["tok"] == "*308":
            s308_kuro_dmg = it["damaged"]
            if i + 1 < len(footer) and footer[i + 1]["kind"] == "QTY":
                s308_tot = footer[i + 1]
        elif it["kind"] == "TOK" and it["tok"] == "KI-RO" and i + 1 < len(footer) and footer[i + 1]["kind"] == "QTY":
            kiro_tot = footer[i + 1]

    cols = [
        ("HT123+124a#col_OLIV", "KU-RO OLIV", "OLIV", col_addends["OLIV"], oliv_tot, False, col_header_dmg["OLIV"]),
        ("HT123+124a#col_*308", "KU-RO *308", "*308", col_addends["*308"], s308_tot, s308_kuro_dmg, col_header_dmg["*308"]),
        ("HT123+124a#col_KI-RO", "KI-RO (total)", "KI-RO", col_addends["KI-RO"], kiro_tot, False, col_header_dmg["KI-RO"]),
    ]
    out = []
    for sid, ktok, tag, adds, tot, kdmg, hdmg in cols:
        out.append(
            build_section_record(
                section_id=sid,
                doc_id="HT123+124a",
                section_type="columnar",
                kuro_token=ktok,
                is_grand_total=False,
                commodity_tag=tag,
                addends=adds,
                total_item=tot,
                kuro_damaged=kdmg,
                lacuna_in_qty_slot=False,
                lacuna_reasons=[],
                header_word_damage_tokens=hdmg,
                face_has_lacuna=face_has_lacuna,
                cert=cert,
                nav_rec=nav_rec,
                primary_source=primary_source,
                also_in_kaphtor=also_in_kaphtor,
                also_in_lineara=also_in_lineara,
            )
        )
    return out


def extract_ht118_columns(
    stream: list[dict],
    face_has_lacuna: bool,
    cert: dict,
    nav_rec: dict | None,
    primary_source: str,
    also_in_kaphtor: bool,
    also_in_lineara: bool,
) -> list[dict]:
    """HT 118 has alternating main-item and KI (deficit) entries, summed by KU-RO 30 and KI 15."""
    kuro_idx = next(i for i, x in enumerate(stream) if x["kind"] == "TOK" and "KU-RO" in x["tok"])
    body = stream[:kuro_idx]
    footer = stream[kuro_idx:]

    main_adds, ki_adds = [], []
    for i, it in enumerate(body):
        if it["kind"] == "QTY":
            prev = body[i - 1]["tok"] if i > 0 and body[i - 1]["kind"] == "TOK" else None
            entry = {"qty": it["qty"], "label": prev, "damaged": it["damaged"]}
            if prev == "KI":
                ki_adds.append(entry)
            else:
                main_adds.append(entry)

    kuro_tot = footer[1] if len(footer) > 1 and footer[1]["kind"] == "QTY" else None
    ki_tot = None
    for i, it in enumerate(footer):
        if it["kind"] == "TOK" and it["tok"] == "KI" and i + 1 < len(footer) and footer[i + 1]["kind"] == "QTY":
            ki_tot = footer[i + 1]

    return [
        build_section_record(
            section_id="HT118#col_main",
            doc_id="HT118",
            section_type="columnar",
            kuro_token="KU-RO",
            is_grand_total=False,
            commodity_tag="MAIN (non-KI)",
            addends=main_adds,
            total_item=kuro_tot,
            kuro_damaged=footer[0]["damaged"],
            lacuna_in_qty_slot=False,
            lacuna_reasons=[],
            header_word_damage_tokens=[],
            face_has_lacuna=face_has_lacuna,
            cert=cert,
            nav_rec=nav_rec,
            primary_source=primary_source,
            also_in_kaphtor=also_in_kaphtor,
            also_in_lineara=also_in_lineara,
        ),
        build_section_record(
            section_id="HT118#col_KI",
            doc_id="HT118",
            section_type="columnar",
            kuro_token="KI (total)",
            is_grand_total=False,
            commodity_tag="KI",
            addends=ki_adds,
            total_item=ki_tot,
            kuro_damaged=False,
            lacuna_in_qty_slot=False,
            lacuna_reasons=[],
            header_word_damage_tokens=[],
            face_has_lacuna=face_has_lacuna,
            cert=cert,
            nav_rec=nav_rec,
            primary_source=primary_source,
            also_in_kaphtor=also_in_kaphtor,
            also_in_lineara=also_in_lineara,
        ),
    ]


def extract_ht116_multiface_columns(
    stream_a: list[dict],
    stream_b: list[dict],
    face_has_lacuna: bool,
    cert: dict,
    nav_rec: dict | None,
    primary_source: str,
    also_in_kaphtor: bool,
    also_in_lineara: bool,
) -> list[dict]:
    """HT 116b holds KU-RO GRA 100[ / *304 15 / OLE 17 summing the commodities on HT 116a."""
    # Parse totals on HT 116b
    b_tots: dict[str, dict] = {}
    for i, it in enumerate(stream_b):
        if it["kind"] == "TOK" and it["tok"] in ("GRA", "*304", "OLE"):
            if i + 1 < len(stream_b) and stream_b[i + 1]["kind"] == "QTY":
                b_tots[it["tok"]] = stream_b[i + 1]

    # Collect matching items on HT 116a
    adds_by_comm: dict[str, list[dict]] = {"GRA": [], "*304": [], "OLE": []}
    hdr_dmg: dict[str, list[str]] = {"GRA": [], "*304": [], "OLE": []}
    for i, it in enumerate(stream_a):
        if it["kind"] == "QTY":
            prev = stream_a[i - 1] if i > 0 and stream_a[i - 1]["kind"] == "TOK" else None
            lbl = prev["tok"] if prev else ""
            if lbl == "GRA":
                adds_by_comm["GRA"].append({"qty": it["qty"], "label": lbl, "damaged": it["damaged"]})
            elif lbl == "*304":
                adds_by_comm["*304"].append({"qty": it["qty"], "label": lbl, "damaged": it["damaged"]})
            elif lbl == "OLE" or lbl.startswith("OLE+"):
                # Note: OLE 5 on HT116a has trailing lacuna on OLE sign itself
                adds_by_comm["OLE"].append({"qty": it["qty"], "label": lbl, "damaged": it["damaged"] or bool(prev and prev["damaged"])})
                if prev and prev["damaged"]:
                    hdr_dmg["OLE"].append(lbl)

    out = []
    for comm in ("GRA", "*304", "OLE"):
        out.append(
            build_section_record(
                section_id=f"HT116a+b#col_{comm}",
                doc_id="HT116b",
                section_type="multi_face_columnar",
                kuro_token=f"KU-RO {comm}",
                is_grand_total=False,
                commodity_tag=comm,
                addends=adds_by_comm[comm],
                total_item=b_tots.get(comm),
                kuro_damaged=False,
                lacuna_in_qty_slot=False,
                lacuna_reasons=[],
                header_word_damage_tokens=hdr_dmg[comm],
                face_has_lacuna=face_has_lacuna,
                cert=cert,
                nav_rec=nav_rec,
                primary_source=primary_source,
                also_in_kaphtor=also_in_kaphtor,
                also_in_lineara=also_in_lineara,
                extra={"companion_face": "HT116a"},
            )
        )
    return out


def extract_flat_sections(
    doc_id: str,
    stream: list[dict],
    face_has_lacuna: bool,
    cert: dict,
    nav_rec: dict | None,
    primary_source: str,
    also_in_kaphtor: bool,
    also_in_lineara: bool,
) -> list[dict]:
    """Standard KU-RO / PO-TO-KU-RO extraction with commodity-tag awareness and per-numeral preservation."""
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

        # Total can be immediately after KU-RO, OR after a single commodity tag (e.g. KU-RO *307 156, KU-RO *414+A 100, KU-RO VIN 78)
        total_item = None
        commodity_tag = None
        advance = 1
        if idx + 1 < len(stream) and stream[idx + 1]["kind"] == "QTY":
            total_item = stream[idx + 1]
            advance = 2
        elif (
            idx + 2 < len(stream)
            and stream[idx + 1]["kind"] == "TOK"
            and stream[idx + 2]["kind"] == "QTY"
            and stream[idx + 1]["line"] == item["line"]
            and "KU-RO" not in stream[idx + 1]["tok"]
        ):
            commodity_tag = stream[idx + 1]["tok"]
            total_item = stream[idx + 2]
            advance = 3

        sub_slice = stream[last_sec_end:idx]
        addends = []
        addend_lines: set[int] = set()
        for si, s_item in enumerate(sub_slice):
            if s_item["kind"] == "QTY":
                prev_tok = (
                    sub_slice[si - 1]["tok"]
                    if si > 0 and sub_slice[si - 1]["kind"] == "TOK"
                    else None
                )
                addends.append(
                    {"qty": s_item["qty"], "label": prev_tok, "damaged": s_item["damaged"]}
                )
                addend_lines.add(s_item["line"])

        # Special case: HT 127b sec2 sums the preceding KU-RO *307 156 subtotal + following items = 292
        if doc_id == "HT127b" and sec_num == 2 and sections:
            prev_tot = sections[-1]["total"]
            if prev_tot is not None:
                addends = [
                    {"qty": prev_tot, "label": "KU-RO *307 (subtotal)", "damaged": sections[-1]["total_damaged"]}
                ] + addends

        lacuna_in_qty, lacuna_reasons = detect_lacuna_in_quantity_slot(sub_slice, addend_lines)
        header_dmg_toks = [
            s["tok"]
            for s in sub_slice
            if s["kind"] == "TOK" and s["damaged"]
        ]

        sections.append(
            build_section_record(
                section_id=f"{doc_id}#sec{sec_num}",
                doc_id=doc_id,
                section_type="flat_commodity_tagged" if commodity_tag else "flat",
                kuro_token=kuro_tok,
                is_grand_total=is_grand,
                commodity_tag=commodity_tag,
                addends=addends,
                total_item=total_item,
                kuro_damaged=item["damaged"],
                lacuna_in_qty_slot=lacuna_in_qty,
                lacuna_reasons=lacuna_reasons,
                header_word_damage_tokens=header_dmg_toks,
                face_has_lacuna=face_has_lacuna,
                cert=cert,
                nav_rec=nav_rec,
                primary_source=primary_source,
                also_in_kaphtor=also_in_kaphtor,
                also_in_lineara=also_in_lineara,
            )
        )
        last_sec_end = idx + advance

    return sections


def extract_all_qtys(stream: list[dict]) -> list[dict]:
    out = []
    for i, it in enumerate(stream):
        if it["kind"] == "QTY":
            prev = stream[i - 1]["tok"] if i > 0 and stream[i - 1]["kind"] == "TOK" else None
            out.append({"qty": it["qty"], "label": prev, "damaged": it["damaged"]})
    return out


def main() -> None:
    mw_parsed = parse_lineara_inscriptions()
    mw_recs = mw_parsed["records"]
    nav = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    kap = json.loads(KAPHTOR_PATH.read_text(encoding="utf-8"))
    sigla = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))

    nav_idx = build_navarre_index(nav)
    sig_idx = build_sigla_index(sigla)

    # Build parent_object -> list of face lineara_ids from navarre_corpus
    po_faces: dict[str, list[str]] = {}
    for k, v in nav.items():
        po = v.get("parent_object")
        lid = v.get("lineara_id")
        if po and lid:
            po_faces.setdefault(po, []).append(lid)
    for po in po_faces:
        po_faces[po].sort()

    def get_record(did: str) -> tuple[dict | None, str]:
        if did in mw_recs:
            return mw_recs[did], "lineara.xyz"
        if did in kap:
            return kap[did], "kaphtor_fallback"
        return None, "missing"

    def get_stream(did: str) -> tuple[list[dict], bool]:
        rec, _ = get_record(did)
        if not rec:
            return [], False
        tw = rec.get("transliteratedWords") or []
        ws = rec.get("words") or []
        tr = rec.get("transcription") or ""
        return build_token_stream(tw, ws), any(ch in LACUNA_CHARS for ch in tr)

    # Scan union of docs containing KU-RO
    kuro_doc_ids: set[str] = set()
    for did, rec in mw_recs.items():
        if any("KU-RO" in str(w) for w in (rec.get("transliteratedWords") or [])):
            kuro_doc_ids.add(did)
    for did, rec in kap.items():
        if any("KU-RO" in str(w) for w in (rec.get("transliteratedWords") or [])):
            kuro_doc_ids.add(did)

    all_sections: list[dict] = []
    for did in sorted(kuro_doc_ids):
        rec, src = get_record(did)
        assert rec is not None
        stream, face_lac = get_stream(did)
        nav_r = nav_idx.get(norm_doc_key(did))
        sig_r = sig_idx.get(norm_doc_key(did))
        cert = inspect_frac_certainty(nav_r, sig_r)

        if did == "HT123+124a":
            secs = extract_ht123_124a_columns(
                stream, face_lac, cert, nav_r, src, did in kap, did in mw_recs
            )
        elif did == "HT118":
            secs = extract_ht118_columns(
                stream, face_lac, cert, nav_r, src, did in kap, did in mw_recs
            )
        elif did == "HT116b":
            stream_a, lac_a = get_stream("HT116a")
            secs = extract_ht116_multiface_columns(
                stream_a, stream, face_lac or lac_a, cert, nav_r, src, did in kap, did in mw_recs
            )
        else:
            secs = extract_flat_sections(
                did, stream, face_lac, cert, nav_r, src, did in kap, did in mw_recs
            )
        all_sections.extend(secs)

    # Multi-face PO-TO-KU-RO pairing (HT 122a+b, HT 131a+b) via parent_object
    potokuro_multiface: list[dict] = []
    for sec in list(all_sections):
        if not sec["is_grand_total"]:
            continue
        did = sec["doc_id"]
        nav_r = nav_idx.get(norm_doc_key(did))
        po = nav_r.get("parent_object") if nav_r else None
        faces = po_faces.get(po, [did]) if po else [did]
        comp_faces = [f for f in faces if f != did]

        # Collect (i) preceding KU-RO subtotals across a+b, (ii) subtotals + post-KU-RO remainders, (iii) all raw items across a+b
        kuro_subtotals: list[dict] = []
        kuro_subtotals_plus_post: list[dict] = []
        raw_items_ab: list[dict] = []

        for f in faces:
            st, _ = get_stream(f)
            # Find KU-RO sections on face f (excluding PO-TO-KU-RO)
            f_secs = [s for s in all_sections if s["doc_id"] == f and not s["is_grand_total"]]
            for fs in f_secs:
                if fs["total"] is not None:
                    entry = {"qty": fs["total"], "label": f"{f}:{fs['kuro_token']}", "damaged": fs["total_damaged"]}
                    kuro_subtotals.append(entry)
                    kuro_subtotals_plus_post.append(entry)
            # Check for trailing non-KU-RO items after last KU-RO on companion face (e.g. KU-DA 1 on HT 122a)
            if f != did and f_secs:
                last_kuro_idx = max(
                    i for i, x in enumerate(st) if x["kind"] == "TOK" and "KU-RO" in x["tok"]
                )
                for j in range(last_kuro_idx + 2, len(st)):
                    if st[j]["kind"] == "QTY":
                        prev_l = st[j - 1]["tok"] if j > 0 and st[j - 1]["kind"] == "TOK" else None
                        kuro_subtotals_plus_post.append(
                            {"qty": st[j]["qty"], "label": f"{f}:{prev_l}", "damaged": st[j]["damaged"]}
                        )
            # Raw items: all QTYs that are NOT a KU-RO or PO-TO-KU-RO total
            for i, it in enumerate(st):
                if it["kind"] == "QTY":
                    prev_is_kuro = i > 0 and st[i - 1]["kind"] == "TOK" and "KU-RO" in st[i - 1]["tok"]
                    if not prev_is_kuro:
                        prev_l = st[i - 1]["tok"] if i > 0 and st[i - 1]["kind"] == "TOK" else None
                        raw_items_ab.append({"qty": it["qty"], "label": f"{f}:{prev_l}", "damaged": it["damaged"]})

        tot_item = {"qty": sec["total"], "damaged": sec["total_damaged"]} if sec["total"] else None
        eval_sub = evaluate_baselines(kuro_subtotals, sec["total"]) if kuro_subtotals else None
        eval_sub_post = evaluate_baselines(kuro_subtotals_plus_post, sec["total"]) if kuro_subtotals_plus_post else None
        eval_raw = evaluate_baselines(raw_items_ab, sec["total"]) if raw_items_ab else None

        potokuro_multiface.append(
            {
                "section_id": f"{po or did}#PO-TO-KU-RO",
                "parent_object": po,
                "faces": faces,
                "companion_faces": comp_faces,
                "total": sec["total"],
                "total_damaged": sec["total_damaged"],
                "method_i_kuro_subtotals": {
                    "addends": kuro_subtotals,
                    "evals": eval_sub,
                },
                "method_i_b_subtotals_plus_trailing": {
                    "addends": kuro_subtotals_plus_post,
                    "evals": eval_sub_post,
                },
                "method_ii_raw_items_ab": {
                    "n_addends": len(raw_items_ab),
                    "addends": raw_items_ab,
                    "evals": eval_raw,
                },
            }
        )

        # Also add the multi-face subtotal+trailing section into all_sections if HT 122a+b (non-destructive: mark section_type="multi_face_grand_total")
        nav_b = nav_idx.get(norm_doc_key(did))
        sig_b = sig_idx.get(norm_doc_key(did))
        cert_b = inspect_frac_certainty(nav_b, sig_b)
        chosen_adds = kuro_subtotals_plus_post if kuro_subtotals_plus_post else raw_items_ab
        chosen_mode = "kuro_subtotals_plus_trailing" if kuro_subtotals_plus_post else "raw_items_ab"
        all_sections.append(
            build_section_record(
                section_id=f"{norm_doc_key(po or did)}#grand_total",
                doc_id=f"{po or did} ({'+'.join(faces)})",
                section_type="multi_face_grand_total",
                kuro_token=sec["kuro_token"],
                is_grand_total=True,
                commodity_tag=chosen_mode,
                addends=chosen_adds,
                total_item=tot_item,
                kuro_damaged=sec["kuro_damaged"],
                lacuna_in_qty_slot=(did == "HT131b"),
                lacuna_reasons=["both_faces_sup_mut"] if did == "HT131b" else [],
                header_word_damage_tokens=[],
                face_has_lacuna=True,
                cert=cert_b,
                nav_rec=nav_b,
                primary_source=sec["primary_source"],
                also_in_kaphtor=sec["also_in_kaphtor"],
                also_in_lineara=sec["also_in_lineara"],
                extra={"faces": faces, "pairing_mode": chosen_mode},
            )
        )

    # Audit ALL 2-face KU-RO tablets: own-face vs wrap-from-face-a
    two_face_audit: list[dict] = []
    seen_po: set[str] = set()
    for did in sorted(kuro_doc_ids):
        nav_r = nav_idx.get(norm_doc_key(did))
        po = nav_r.get("parent_object") if nav_r else None
        if not po or po in seen_po:
            continue
        faces = po_faces.get(po, [])
        if len(faces) < 2:
            continue
        seen_po.add(po)

        face_a, face_b = faces[0], faces[1]
        st_a, _ = get_stream(face_a)
        st_b, _ = get_stream(face_b)
        qtys_a = extract_all_qtys(st_a)
        qtys_b = extract_all_qtys(st_b)

        # Evaluate each KU-RO section on face_a and face_b
        base_tbl = BASELINES["corazza_H16_A24"]
        sec_summaries = []
        for s in all_sections:
            if s["doc_id"] not in (face_a, face_b) or s["section_type"] == "multi_face_grand_total":
                continue
            own_ev = s["baseline_evals"]["corazza_H16_A24"]
            # If section is on face_b, also test adding all non-KU-RO items from face_a
            wrap_ev = None
            if s["doc_id"] == face_b and s["total"] is not None:
                a_non_kuro = [
                    q for i, q in enumerate(qtys_a)
                    if "KU-RO" not in str(q.get("label") or "")
                ]
                wrap_ev = evaluate_baselines(a_non_kuro + s["addends"], s["total"])["corazza_H16_A24"]

            if s["section_type"] == "multi_face_columnar":
                verdict = "wraps_from_face_a (columnar, closes)" if own_ev["closes"] else "wraps_from_face_a (columnar)"
            elif own_ev["closes"]:
                verdict = "own_face_closes"
            elif wrap_ev and wrap_ev["closes"]:
                verdict = "wraps_from_face_a_closes"
            elif s["is_grand_total"]:
                verdict = "grand_total_spans_a+b"
            elif s["doc_id"] == face_b and s["n_addends"] == 0:
                verdict = "wraps_from_face_a (damaged/partial)"
            else:
                verdict = "own_face_nonclosing"

            sec_summaries.append(
                {
                    "section_id": s["section_id"],
                    "doc_id": s["doc_id"],
                    "section_type": s["section_type"],
                    "kuro_token": s["kuro_token"],
                    "own_face_closes": own_ev["closes"],
                    "own_face_residual": own_ev.get("residual_total_minus_sum", own_ev["status"]),
                    "wrap_ab_closes": wrap_ev["closes"] if wrap_ev else None,
                    "wrap_ab_residual": wrap_ev.get("residual_total_minus_sum", wrap_ev["status"]) if wrap_ev else None,
                    "verdict": verdict,
                }
            )

        two_face_audit.append(
            {
                "parent_object": po,
                "faces": faces,
                "n_qtys_face_a": len(qtys_a),
                "n_qtys_face_b": len(qtys_b),
                "sections": sec_summaries,
            }
        )

    # Summary counts (distinguish primary sections vs grand_total view cleanly)
    fp = [s for s in all_sections if s["strictly_preserved"]]
    fp_frac = [s for s in fp if s["fraction_dependent"]]
    fp_int = [s for s in fp if s["integer_only"]]
    all_frac = [s for s in all_sections if s["fraction_dependent"]]
    hdr_only = [s for s in all_sections if s["header_word_only_damage"]]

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
        "schema_version": "2.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "kuro_docs_found": len(kuro_doc_ids),
            "total_sections": len(all_sections),
            "strictly_preserved_sections": len(fp),
            "strictly_preserved_fraction_dependent": len(fp_frac),
            "strictly_preserved_integer_only": len(fp_int),
            "all_fraction_dependent_sections": len(all_frac),
            "header_word_only_damage_sections": len(hdr_only),
        },
        "baseline_summary": baseline_summary,
        "potokuro_multiface": potokuro_multiface,
        "two_face_audit": two_face_audit,
        "sections": all_sections,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write Markdown report
    md = [
        "# Branch 2 v2 — Columnar, Multi-Face & Per-Numeral Preservation Baseline",
        "",
        f"- **Created (UTC):** `{payload['created_utc']}`",
        f"- **KU-RO / PO-TO-KU-RO documents found:** `{len(kuro_doc_ids)}` (`{len(all_sections)}` v2 sections)",
        f"- **Strictly preserved sections (V3R1T4S criterion 1):** `{len(fp)}` (`{len(fp_frac)}` fraction-dependent, `{len(fp_int)}` integer-only)",
        f"- **All fraction-dependent sections (incl. damaged):** `{len(all_frac)}`",
        f"- **Header-word-only damage sections (preserved numerals/fractions):** `{len(hdr_only)}` ({', '.join(s['section_id'] for s in hdr_only) or 'none'})",
        "",
        "## Baseline Closure Counts (Exact `fractions.Fraction`)",
        "",
        "| Baseline | All Closing | Strictly Preserved Closing | SP Fraction-Dep Closing | SP Fraction-Dep Non-Closing | SP Integer-Only Closing |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for bname, bs in baseline_summary.items():
        md.append(
            f"| `{bname}` | {bs['all_sections_closing']}/{len(all_sections)} | "
            f"{bs['fp_all_closing']}/{len(fp)} | {bs['fp_frac_closing']}/{len(fp_frac)} | "
            f"{bs['fp_frac_nonclosing']}/{len(fp_frac)} | {bs['fp_int_closing']}/{len(fp_int)} |"
        )

    md.extend([
        "",
        "## All Strictly Preserved Sections (`strictly_preserved=True`)",
        "",
        "| Section | Type | Frac-Dep? | Header-Only Dmg? | Fractions | Total | Corazza H16/A24 Sum (Δ) | Closes? |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for s in fp:
        e16 = s["baseline_evals"]["corazza_H16_A24"]
        tot_s = f"{s['total']['int']}{'+' + '+'.join(s['total']['fracs']) if s['total']['fracs'] else ''}" if s["total"] else "NONE"
        md.append(
            f"| `{s['section_id']}` | `{s['section_type']}` | `{s['fraction_dependent']}` | `{s['header_word_only_damage']}` | "
            f"`{','.join(s['unique_fractions']) or '—'}` | `{tot_s}` | `{e16.get('sum','?')} (Δ={e16.get('residual_total_minus_sum', e16['status'])})` | `{e16['closes']}` |"
        )

    md.extend([
        "",
        "## All Fraction-Dependent Sections (Strict & Damaged)",
        "",
        "| Section | Type | Strictly Preserved? | Fractions | Total | H16/A24 Sum (Δ) | H32/A36 Δ | H36/A32 Δ | Bennett Δ |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for s in all_frac:
        e16 = s["baseline_evals"]["corazza_H16_A24"]
        e32 = s["baseline_evals"]["corazza_H32_A36"]
        e36 = s["baseline_evals"]["corazza_H36_A32"]
        eben = s["baseline_evals"]["bennett_1950"]
        tot_s = f"{s['total']['int']}{'+' + '+'.join(s['total']['fracs']) if s['total']['fracs'] else ''}" if s["total"] else "NONE"
        md.append(
            f"| `{s['section_id']}` | `{s['section_type']}` | `{s['strictly_preserved']}` | `{','.join(s['unique_fractions'])}` | "
            f"`{tot_s}` | `{e16.get('sum','?')} (Δ={e16.get('residual_total_minus_sum', e16['status'])})` | "
            f"`{e32.get('residual_total_minus_sum', e32['status'])}` | `{e36.get('residual_total_minus_sum', e36['status'])}` | "
            f"`{eben.get('residual_total_minus_sum', eben['status'])}` |"
        )

    md.extend([
        "",
        "## Multi-Face `PO-TO-KU-RO` Grand Totals (`HT 122a+b`, `HT 131a+b`)",
        "",
        "| Tablet | Total | Method (i) `KU-RO` Subtotals a+b | Method (i-b) Subtotals + Trailing (`KU-DA 1`) | Method (ii) All Raw Items a+b |",
        "|---|---|---|---|---|",
    ])
    for pm in potokuro_multiface:
        tot_s = f"{pm['total']['int']}{'+' + '+'.join(pm['total']['fracs']) if pm['total']['fracs'] else ''}" if pm["total"] else "NONE"
        m1 = pm["method_i_kuro_subtotals"]["evals"]
        m1s = f"sum={m1['corazza_H16_A24']['sum']}, Δ={m1['corazza_H16_A24']['residual_total_minus_sum']} (closes={m1['corazza_H16_A24']['closes']})" if m1 else "N/A (no KU-RO subtotals)"
        m1b = pm["method_i_b_subtotals_plus_trailing"]["evals"]
        m1bs = f"sum={m1b['corazza_H16_A24']['sum']}, Δ={m1b['corazza_H16_A24']['residual_total_minus_sum']} (closes={m1b['corazza_H16_A24']['closes']})" if m1b else "N/A"
        m2 = pm["method_ii_raw_items_ab"]["evals"]
        m2s = f"n={pm['method_ii_raw_items_ab']['n_addends']}, sum={m2['corazza_H16_A24']['sum']}, Δ={m2['corazza_H16_A24']['residual_total_minus_sum']} (closes={m2['corazza_H16_A24']['closes']})" if m2 else "N/A"
        md.append(f"| `{pm['parent_object']}` ({'+'.join(pm['faces'])}) | `{tot_s}` | `{m1s}` | `{m1bs}` | `{m2s}` |")

    md.extend([
        "",
        "## Two-Face `KU-RO` Tablet Wrap-Around Audit",
        "",
        "| Tablet | Faces | Section | Type | Own-Face Δ (Closes?) | Wrap a+b Δ (Closes?) | Verdict |",
        "|---|---|---|---|---|---|---|",
    ])
    for tf in two_face_audit:
        for ss in tf["sections"]:
            w_str = f"`{ss['wrap_ab_residual']}` (`{ss['wrap_ab_closes']}`)" if ss["wrap_ab_closes"] is not None else "—"
            md.append(
                f"| `{tf['parent_object']}` | `{'/'.join(tf['faces'])}` | `{ss['section_id']}` | `{ss['section_type']}` | "
                f"`{ss['own_face_residual']}` (`{ss['own_face_closes']}`) | {w_str} | `{ss['verdict']}` |"
            )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print("COUNTS:", json.dumps(payload["counts"]))
    print("BASELINES:", json.dumps(baseline_summary, indent=2))


if __name__ == "__main__":
    main()
