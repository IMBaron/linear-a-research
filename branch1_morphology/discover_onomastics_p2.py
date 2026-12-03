"""Branch 1A: Discovery-only audit of Partial Win p2 (Knossos LB onomastic cross-prediction).

STRICT ANTI-LEAKAGE:
  - Reads ONLY the `discovery` faces of `stratified_70_30` in data/splits/branch1_splits.json.
  - Hard-asserts zero overlap with `held_out` faces before any analysis.
"""
from __future__ import annotations

import collections
import datetime
import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
SIGLA_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"
SPLIT_PATH = ROOT / "data" / "splits" / "branch1_splits.json"
KN_PATH = ROOT / "branch1_morphology" / "knossos_lb_candidates.json"
OUT_JSON = ROOT / "reports" / "branch1_p2_discovery.json"
OUT_MD = ROOT / "reports" / "branch1_p2_discovery.md"

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
LACUNA_CHARS = {chr(cp) for cp in range(0x1076B, 0x10770)}

# Personnel logogram codes in SigLA/GORILA: AB100 = VIR, AB102 = MUL, plus A304/A305/etc. checked dynamically
PERSONNEL_BASE_CODES = {"AB100", "AB102"}
PERSONNEL_NAMES = {"VIR", "MUL"}


def norm_la_word(w: str) -> str | None:
    s = str(w or "").strip().translate(SUBSCRIPT_MAP)
    if not s:
        return None
    if any(ch in s for ch in "[]?…") or "unclassified" in s.lower():
        return None
    parts = [p.strip().upper() for p in s.split("-") if p.strip()]
    if len(parts) < 2:
        return None
    for p in parts:
        if not re.match(r"^(?:[A-Z]+[0-9]*|\*[0-9]+[A-Z]?)$", p):
            return None
    return "-".join(parts)


def is_personnel_sign(sg: dict) -> bool:
    t = str(sg.get("type") or sg.get("code") or "").upper()
    n = str(sg.get("name") or "").upper()
    r = str(sg.get("reading") or "").upper()
    if n in PERSONNEL_NAMES or r in PERSONNEL_NAMES:
        return True
    if any(t.startswith(code) for code in PERSONNEL_BASE_CODES):
        return True
    return False


def fisher_exact_right(a: int, b: int, c: int, d: int) -> float:
    """Exact one-sided Fisher test P(X >= a) for 2x2 table [[a, b], [c, d]]."""
    n1 = a + b
    n2 = c + d
    k1 = a + c
    n = n1 + n2
    denom = math.comb(n, k1)
    lo = max(a, k1 - n2)
    hi = min(n1, k1)
    num = sum(math.comb(n1, x) * math.comb(n2, k1 - x) for x in range(lo, hi + 1))
    return num / denom if denom > 0 else 1.0


def build_sigla_index(sigla_db: dict) -> dict[str, dict]:
    docs = sigla_db.get("documents", sigla_db)
    idx: dict[str, dict] = {}
    for sid, doc in docs.items():
        idx[sid] = doc
        cid = doc.get("corpus_id")
        if cid:
            idx[cid] = doc
        ck = doc.get("corpus_key")
        if ck:
            idx[ck] = doc
    return idx


def check_sigla_word_intact_and_adj(sig_doc: dict | None, target_norm: str) -> tuple[bool, bool, bool]:
    """Return (edge_intact, has_doc_personnel, has_adj_personnel) from sigla_db positions.

    edge_intact: word has no uncertain/erased signs AND its immediate left/right positions
                 (if present) are not unread/erased.
    has_adj_personnel: a personnel logogram appears within +-2 positions of the word.
    """
    if not sig_doc:
        return (False, False, False)
    positions = sig_doc.get("positions") or []
    pos_by_num = {p["position"]: p for p in positions if "position" in p}
    ordered_pos = [p["position"] for p in positions if "position" in p]
    pos_idx = {num: i for i, num in enumerate(ordered_pos)}

    # Check if any position on the face is a personnel logogram
    pers_positions: set[int] = set()
    for p in positions:
        for sg in (p.get("signs") or []):
            if is_personnel_sign(sg):
                pers_positions.add(p["position"])
                break
    has_doc_pers = len(pers_positions) > 0

    matched_intact = False
    matched_adj = False
    for w in (sig_doc.get("words") or []):
        wn = norm_la_word(w.get("text") or "")
        if wn != target_norm:
            continue
        wpos = w.get("positions") or []
        if not wpos:
            continue
        # Check internal certainty/erasure
        ok = True
        for pn in wpos:
            p = pos_by_num.get(pn)
            if not p or not p.get("read") or p.get("erased") or p.get("certain") is False:
                ok = False
                break
        if not ok:
            continue
        # Check left & right neighbor positions for unread/erased
        first_i = pos_idx.get(wpos[0])
        last_i = pos_idx.get(wpos[-1])
        if first_i is not None and first_i > 0:
            left_p = pos_by_num.get(ordered_pos[first_i - 1])
            if left_p and (not left_p.get("read") or left_p.get("erased")):
                ok = False
        if last_i is not None and last_i + 1 < len(ordered_pos):
            right_p = pos_by_num.get(ordered_pos[last_i + 1])
            if right_p and (not right_p.get("read") or right_p.get("erased")):
                ok = False
        if ok:
            matched_intact = True
            # Check adjacency within +-2 positions
            if first_i is not None and last_i is not None:
                lo = max(0, first_i - 2)
                hi = min(len(ordered_pos) - 1, last_i + 2)
                for ii in range(lo, hi + 1):
                    if ordered_pos[ii] in pers_positions:
                        matched_adj = True
                        break
    return (matched_intact, has_doc_pers, matched_adj)


def freq_bin(f: int) -> str:
    if f == 1:
        return "1"
    if f <= 3:
        return "2-3"
    return "4+"


def run_matched_perm_test(
    type_records: list[dict],
    outcome_key: str,
    n_perm: int = 10000,
    seed: int = 20261203,
) -> dict:
    """Stratified permutation test matching (sign_length, freq_bin) across word types."""
    strata: dict[tuple[int, str], list[dict]] = collections.defaultdict(list)
    for r in type_records:
        strata[(r["len"], r["freq_bin"])].append(r)

    # Keep only informative strata (contain both shared and non-shared types)
    active = [
        rows for rows in strata.values()
        if any(r["shared"] for r in rows) and any(not r["shared"] for r in rows)
    ]
    if not active:
        return {"n_shared": 0, "n_ctrl": 0, "obs_hits": 0, "p_perm": 1.0, "min_attainable_p": 1.0}

    obs_hits = sum(r[outcome_key] for rows in active for r in rows if r["shared"])
    n_shared = sum(1 for rows in active for r in rows if r["shared"])
    n_ctrl = sum(1 for rows in active for r in rows if not r["shared"])
    ctrl_hits = sum(r[outcome_key] for rows in active for r in rows if not r["shared"])

    # Compute exact 2x2 Fisher on pooled active strata + exact min attainable p across strata
    p_fisher = fisher_exact_right(obs_hits, n_shared - obs_hits, ctrl_hits, n_ctrl - ctrl_hits)

    # Minimum attainable p under stratified hypergeometric (putting all possible hits in shared)
    min_prob = 1.0
    for rows in active:
        m = sum(1 for r in rows if r["shared"])
        k = sum(1 for r in rows if r[outcome_key])
        n = len(rows)
        max_x = min(m, k)
        p_max = math.comb(m, max_x) * math.comb(n - m, k - max_x) / math.comb(n, k) if math.comb(n, k) > 0 else 1.0
        min_prob *= p_max

    rng = random.Random(seed)
    ge = 0
    for _ in range(n_perm):
        sim = 0
        for rows in active:
            m = sum(1 for r in rows if r["shared"])
            vals = [r[outcome_key] for r in rows]
            chosen = rng.sample(vals, m)
            sim += sum(chosen)
        if sim >= obs_hits:
            ge += 1
    p_perm = (1 + ge) / (n_perm + 1)

    return {
        "n_shared_types": n_shared,
        "shared_positive_types": obs_hits,
        "shared_rate": round(obs_hits / n_shared, 4) if n_shared else 0.0,
        "n_ctrl_types": n_ctrl,
        "ctrl_positive_types": ctrl_hits,
        "ctrl_rate": round(ctrl_hits / n_ctrl, 4) if n_ctrl else 0.0,
        "p_fisher_pooled": round(p_fisher, 6),
        "p_perm_stratified": round(p_perm, 6),
        "min_attainable_p_exact": float(f"{min_prob:.3e}"),
    }


def main() -> None:
    corpus = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    sigla_db = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))
    splits = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))
    kn = json.loads(KN_PATH.read_text(encoding="utf-8"))

    sp = splits["splits"]["stratified_70_30"]
    disc_faces = set(sp["discovery_faces"])
    held_faces = set(sp["held_out_faces"])
    assert len(disc_faces & held_faces) == 0

    sig_idx = build_sigla_index(sigla_db)

    # Audit logogram frequencies on DISCOVERY only
    logo_counter: collections.Counter = collections.Counter()
    seen_ids: set[str] = set()

    # Collect edge-intact word occurrences on DISCOVERY only (word_source == 'sigla')
    sigla_occs: list[dict] = []
    lineara_occs: list[dict] = []

    for fid in sorted(disc_faces):
        assert fid in disc_faces and fid not in held_faces
        seen_ids.add(fid)
        rec = corpus[fid]
        pobj = rec.get("parent_object") or fid
        ws = rec.get("word_source")
        signs = rec.get("signs") or []
        doc_has_pers_nav = False
        for sg in signs:
            if sg.get("role") == "logogram":
                key = f"{sg.get('type')}|{sg.get('reading') or ''}"
                logo_counter[key] += 1
            if is_personnel_sign(sg):
                doc_has_pers_nav = True

        sig_doc = sig_idx.get(rec.get("sigla_id") or "") or sig_idx.get(fid) or sig_idx.get(fid.replace(" ", ""))

        utext = rec.get("unicode_text") or ""
        has_any_lacuna_in_face = any(ch in LACUNA_CHARS for ch in utext)

        for raw_w in (rec.get("words") or []):
            nw = norm_la_word(raw_w)
            if not nw:
                continue
            slen = len(nw.split("-"))
            if ws == "sigla":
                intact, doc_pers_sig, adj_pers_sig = check_sigla_word_intact_and_adj(sig_doc, nw)
                if not intact:
                    continue
                sigla_occs.append(
                    {
                        "face_id": fid,
                        "parent_object": pobj,
                        "word": nw,
                        "len": slen,
                        "doc_personnel": int(doc_has_pers_nav or doc_pers_sig),
                        "adj_personnel": int(adj_pers_sig),
                        "face_has_lacuna": has_any_lacuna_in_face,
                    }
                )
            elif ws == "lineara":
                # In lineara.xyz words, brackets were already stripped by norm_la_word rejection
                lineara_occs.append(
                    {
                        "face_id": fid,
                        "parent_object": pobj,
                        "word": nw,
                        "len": slen,
                        "doc_personnel": int(doc_has_pers_nav),
                        "adj_personnel": 0,
                    }
                )

    assert len(seen_ids & held_faces) == 0, "LEAKAGE GUARD FAILED!"

    # Build type-level summaries on SigLA discovery
    by_word: dict[str, list[dict]] = collections.defaultdict(list)
    for o in sigla_occs:
        by_word[o["word"]].append(o)

    kn_sets = {
        "kn_onomastic_series": set(kn["kn_onomastic_series"].keys()),
        "kn_all_clean": set(kn["kn_all_clean"].keys()),
        "mwenge_kn_identical": set(kn["mwenge_kn_identical"].keys()),
    }

    results_by_set: dict[str, dict] = {}
    for set_name, kn_words in kn_sets.items():
        type_rows = []
        shared_details = []
        for w, occs in sorted(by_word.items()):
            f = len(occs)
            is_sh = w in kn_words
            any_doc = int(any(o["doc_personnel"] for o in occs))
            any_adj = int(any(o["adj_personnel"] for o in occs))
            row = {
                "word": w,
                "len": occs[0]["len"],
                "freq": f,
                "freq_bin": freq_bin(f),
                "shared": is_sh,
                "any_doc_personnel": any_doc,
                "any_adj_personnel": any_adj,
            }
            type_rows.append(row)
            if is_sh:
                shared_details.append(
                    {
                        "word": w,
                        "freq": f,
                        "len": occs[0]["len"],
                        "doc_personnel_hits": sum(o["doc_personnel"] for o in occs),
                        "adj_personnel_hits": sum(o["adj_personnel"] for o in occs),
                        "faces": sorted({o["face_id"] for o in occs}),
                    }
                )

        shared_occ_count = sum(r["freq"] for r in type_rows if r["shared"])
        doc_res = run_matched_perm_test(type_rows, "any_doc_personnel")
        adj_res = run_matched_perm_test(type_rows, "any_adj_personnel")

        # Drop single most frequent shared word type
        shared_sorted = sorted([r for r in type_rows if r["shared"]], key=lambda x: (-x["freq"], x["word"]))
        top_shared = shared_sorted[0]["word"] if shared_sorted else None
        rows_drop = [r for r in type_rows if r["word"] != top_shared]
        doc_drop = run_matched_perm_test(rows_drop, "any_doc_personnel")
        adj_drop = run_matched_perm_test(rows_drop, "any_adj_personnel")

        # Also token-level Fisher on discovery (for reference)
        sh_toks = [o for o in sigla_occs if o["word"] in kn_words]
        ct_toks = [o for o in sigla_occs if o["word"] not in kn_words]
        sh_doc_tok = sum(o["doc_personnel"] for o in sh_toks)
        ct_doc_tok = sum(o["doc_personnel"] for o in ct_toks)
        sh_adj_tok = sum(o["adj_personnel"] for o in sh_toks)
        ct_adj_tok = sum(o["adj_personnel"] for o in ct_toks)

        results_by_set[set_name] = {
            "shared_edge_intact_occurrences": shared_occ_count,
            "shared_edge_intact_types": len(shared_details),
            "underpowered_flag_lt10_occs": shared_occ_count < 10,
            "top_shared_word_dropped": top_shared,
            "type_level_doc_personnel": doc_res,
            "type_level_doc_personnel_drop_top": doc_drop,
            "type_level_adj_personnel": adj_res,
            "type_level_adj_personnel_drop_top": adj_drop,
            "token_level_summary": {
                "shared_tokens": len(sh_toks),
                "shared_doc_pers": sh_doc_tok,
                "ctrl_tokens": len(ct_toks),
                "ctrl_doc_pers": ct_doc_tok,
                "p_fisher_doc_tok": round(
                    fisher_exact_right(sh_doc_tok, len(sh_toks) - sh_doc_tok, ct_doc_tok, len(ct_toks) - ct_doc_tok), 6
                ),
                "shared_adj_pers": sh_adj_tok,
                "ctrl_adj_pers": ct_adj_tok,
                "p_fisher_adj_tok": round(
                    fisher_exact_right(sh_adj_tok, len(sh_toks) - sh_adj_tok, ct_adj_tok, len(ct_toks) - ct_adj_tok), 6
                ),
            },
            "shared_words": sorted(shared_details, key=lambda x: (-x["freq"], x["word"])),
        }

    # Check lineara layer count for reference
    lin_by_set = {
        name: sum(1 for o in lineara_occs if o["word"] in kw)
        for name, kw in kn_sets.items()
    }

    report = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "split_used": "stratified_70_30 (DISCOVERY ONLY; held_out untouched)",
        "discovery_faces_scanned": len(seen_ids),
        "held_out_faces_touched": 0,
        "sigla_edge_intact_occurrences": len(sigla_occs),
        "sigla_edge_intact_types": len(by_word),
        "lineara_clean_occurrences": len(lineara_occs),
        "lineara_kn_shared_occurrences": lin_by_set,
        "top_20_discovery_logograms": logo_counter.most_common(20),
        "results": results_by_set,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write Markdown summary
    md = [
        "# Branch 1A Discovery Report — Partial Win `p2` (Knossos LB Onomastic Cross-Prediction)",
        "",
        f"- **Created (UTC):** `{report['created_utc']}`",
        f"- **Split:** `stratified_70_30` — **DISCOVERY ONLY** (`{len(seen_ids)}` faces scanned, **0 held-out faces touched**)",
        f"- **Edge-intact SigLA tokens on discovery:** `{len(sigla_occs)}` occurrences across `{len(by_word)}` distinct word types",
        "",
        "## Results by Knossos Linear B Reference Set (Length- & Frequency-Matched Permutation, 10,000 draws)",
        "",
        "| Reference Set | Shared Occs | Shared Types | Doc-VIR Rate (Shared vs Ctrl) | Stratified `p_perm` (Doc) | Drop-Top `p_perm` | Adj-VIR Rate (±2 pos) | Stratified `p_perm` (Adj) | Min Attainable `p` |",
        "|---|---:|---:|---|---:|---:|---|---:|---:|",
    ]
    for name, r in results_by_set.items():
        d = r["type_level_doc_personnel"]
        dd = r["type_level_doc_personnel_drop_top"]
        a = r["type_level_adj_personnel"]
        md.append(
            f"| `{name}` | {r['shared_edge_intact_occurrences']} | {r['shared_edge_intact_types']} | "
            f"{d.get('shared_positive_types',0)}/{d.get('n_shared_types',0)} ({d.get('shared_rate',0):.2f}) vs "
            f"{d.get('ctrl_positive_types',0)}/{d.get('n_ctrl_types',0)} ({d.get('ctrl_rate',0):.2f}) | "
            f"`{d.get('p_perm_stratified',1.0)}` | `{dd.get('p_perm_stratified',1.0)}` | "
            f"{a.get('shared_positive_types',0)}/{a.get('n_shared_types',0)} ({a.get('shared_rate',0):.2f}) vs "
            f"{a.get('ctrl_positive_types',0)}/{a.get('n_ctrl_types',0)} ({a.get('ctrl_rate',0):.2f}) | "
            f"`{a.get('p_perm_stratified',1.0)}` | `{d.get('min_attainable_p_exact',1.0)}` |"
        )

    md.extend(["", "## Top Shared Sign-Groups (`kn_onomastic_series`) on Discovery"])
    for item in results_by_set["kn_onomastic_series"]["shared_words"][:25]:
        md.append(
            f"- `{item['word']}` (freq={item['freq']}, len={item['len']}, doc_VIR={item['doc_personnel_hits']}, "
            f"adj_VIR={item['adj_personnel_hits']}): {', '.join(item['faces'][:6])}"
        )

    md.extend(["", "## Top 15 Logograms in Discovery (Verification of Personnel Codes)"])
    for k, cnt in report["top_20_discovery_logograms"][:15]:
        md.append(f"- `{k}`: {cnt}")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} and {OUT_JSON}")
    for name, r in results_by_set.items():
        print(
            f"[{name}] occs={r['shared_edge_intact_occurrences']} types={r['shared_edge_intact_types']} "
            f"doc_p={r['type_level_doc_personnel'].get('p_perm_stratified')} "
            f"adj_p={r['type_level_adj_personnel'].get('p_perm_stratified')} "
            f"tok_doc_p={r['token_level_summary']['p_fisher_doc_tok']} "
            f"tok_adj_p={r['token_level_summary']['p_fisher_adj_tok']}"
        )


if __name__ == "__main__":
    main()
