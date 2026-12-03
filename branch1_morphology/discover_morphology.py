"""Branch 1B: Edge-intact morphological alternation discovery (DISCOVERY ONLY).

STRICT ANTI-LEAKAGE:
  - Reads ONLY `discovery_faces` of `stratified_70_30` in data/splits/branch1_splits.json.
  - Hard-asserts zero overlap with `held_out_faces`.
  - Keeps `sigla` and `lineara` word_sources strictly separate and checks cross-layer replication.
  - Filters out damaged/uncertain/broken-edge tokens (Issue #373 Trap #1).
  - Computes object-clustered permutation p-values (10,000 draws), drop-top-word survival,
    and projected 30% held-out attainable p-value floors (Issue #373 Trap #2).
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
OUT_JSON = ROOT / "reports" / "branch1_morphology_discovery.json"
OUT_MD = ROOT / "reports" / "branch1_morphology_discovery.md"

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
LACUNA_CHARS = {chr(cp) for cp in range(0x1076B, 0x10770)}

PERSONNEL_CODES = {"AB100", "AB102"}
AG_COMMODITY_CODES = {"AB30", "AB120", "AB122", "AB131", "AB131a", "AB131b", "A302", "A303"}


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


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher test (sum of probs <= observed prob)."""
    n1 = a + b
    n2 = c + d
    k1 = a + c
    n = n1 + n2
    denom = math.comb(n, k1)
    if denom == 0:
        return 1.0
    p_obs = math.comb(n1, a) * math.comb(n2, c) / denom
    lo = max(0, k1 - n2)
    hi = min(n1, k1)
    total = 0.0
    for x in range(lo, hi + 1):
        p = math.comb(n1, x) * math.comb(n2, k1 - x) / denom
        if p <= p_obs + 1e-12:
            total += p
    return min(1.0, total)


def fisher_exact_right(a: int, b: int, c: int, d: int) -> float:
    n1 = a + b
    n2 = c + d
    k1 = a + c
    n = n1 + n2
    denom = math.comb(n, k1)
    if denom == 0:
        return 1.0
    lo = max(a, k1 - n2)
    hi = min(n1, k1)
    return sum(math.comb(n1, x) * math.comb(n2, k1 - x) for x in range(lo, hi + 1)) / denom


def min_attainable_fisher(n_rule: int, n_pos: int, n_total: int) -> float:
    """Minimum possible right-tail Fisher p-value given fixed margins (n_rule, n_pos, n_total)."""
    if n_rule <= 0 or n_pos <= 0 or n_total <= max(n_rule, n_pos):
        return 1.0
    max_a = min(n_rule, n_pos)
    return fisher_exact_right(max_a, n_rule - max_a, n_pos - max_a, n_total - n_rule - n_pos + max_a)


def build_sigla_index(sigla_db: dict) -> dict[str, dict]:
    docs = sigla_db.get("documents", sigla_db)
    idx: dict[str, dict] = {}
    for sid, doc in docs.items():
        idx[sid] = doc
        for k in ("corpus_id", "corpus_key"):
            if doc.get(k):
                idx[doc[k]] = doc
    return idx


def extract_sigla_intact_words(sig_doc: dict | None) -> list[dict]:
    """Extract edge-intact, certain-only words directly from sigla_db positions."""
    if not sig_doc:
        return []
    positions = sig_doc.get("positions") or []
    pos_by_num = {p["position"]: p for p in positions if "position" in p}
    ordered_pos = [p["position"] for p in positions if "position" in p]
    pos_idx = {num: i for i, num in enumerate(ordered_pos)}

    out = []
    words = sig_doc.get("words") or []
    for wi, w in enumerate(words):
        wn = norm_la_word(w.get("text") or "")
        if not wn:
            continue
        wpos = w.get("positions") or []
        if not wpos:
            continue
        ok = True
        for pn in wpos:
            p = pos_by_num.get(pn)
            if not p or not p.get("read") or p.get("erased") or p.get("certain") is False:
                ok = False
                break
        if not ok:
            continue
        first_i = pos_idx.get(wpos[0])
        last_i = pos_idx.get(wpos[-1])
        if first_i is not None and first_i > 0:
            lp = pos_by_num.get(ordered_pos[first_i - 1])
            if lp and (not lp.get("read") or lp.get("erased")):
                ok = False
        if last_i is not None and last_i + 1 < len(ordered_pos):
            rp = pos_by_num.get(ordered_pos[last_i + 1])
            if rp and (not rp.get("read") or rp.get("erased")):
                ok = False
        if not ok:
            continue
        out.append({"word": wn, "is_first_word": int(wi == 0)})
    return out


def classify_doc_logograms(rec: dict, sig_doc: dict | None) -> tuple[bool, bool]:
    has_pers = False
    has_ag = False
    for sg in (rec.get("signs") or []):
        t = str(sg.get("type") or "")
        if any(t.startswith(c) for c in PERSONNEL_CODES):
            has_pers = True
        if any(t.startswith(c) for c in AG_COMMODITY_CODES):
            has_ag = True
    if sig_doc:
        for p in (sig_doc.get("positions") or []):
            for sg in (p.get("signs") or []):
                c = str(sg.get("code") or sg.get("sign_id") or "")
                n = str(sg.get("name") or "")
                if c.startswith("AB100") or c.startswith("AB102") or n in ("VIR", "MUL"):
                    has_pers = True
                if any(c.startswith(k) for k in AG_COMMODITY_CODES) or n in ("GRA", "VIN", "OLIV", "FIC", "OLE", "CYP"):
                    has_ag = True
    return has_pers, has_ag


def object_clustered_perm_p(
    tokens: list[dict],
    rule_fn,
    outcome_key: str,
    n_perm: int = 10000,
    seed: int = 20261203,
) -> tuple[float, float]:
    """Permute outcome labels at the parent_object level (for doc-level outcomes) or token level (for slot outcomes)."""
    # Check if outcome is constant within parent_object
    by_obj: dict[str, list[dict]] = collections.defaultdict(list)
    for t in tokens:
        by_obj[t["parent_object"]].append(t)

    is_obj_const = all(len({t[outcome_key] for t in rows}) == 1 for rows in by_obj.values())
    obs_hits = sum(1 for t in tokens if rule_fn(t["word"]) and t[outcome_key] == 1)

    rng = random.Random(seed)
    ge = 0
    if is_obj_const:
        objs = sorted(by_obj.keys())
        obj_rule_cnt = [sum(1 for t in by_obj[o] if rule_fn(t["word"])) for o in objs]
        obj_y = [by_obj[o][0][outcome_key] for o in objs]
        for _ in range(n_perm):
            shuf = list(obj_y)
            rng.shuffle(shuf)
            sim = sum(c for c, y in zip(obj_rule_cnt, shuf) if y == 1)
            if sim >= obs_hits:
                ge += 1
    else:
        # Word-slot outcome (e.g. doc_initial): permute outcome within each parent_object
        obj_data = []
        for o in sorted(by_obj.keys()):
            rows = by_obj[o]
            r_flags = [1 if rule_fn(t["word"]) else 0 for t in rows]
            ys = [t[outcome_key] for t in rows]
            obj_data.append((r_flags, ys))
        for _ in range(n_perm):
            sim = 0
            for r_flags, ys in obj_data:
                shuf = list(ys)
                rng.shuffle(shuf)
                sim += sum(1 for rf, y in zip(r_flags, shuf) if rf == 1 and y == 1)
            if sim >= obs_hits:
                ge += 1

    p_perm = (1 + ge) / (n_perm + 1)
    # Also compute exact token-level Fisher for comparison
    a = obs_hits
    b = sum(1 for t in tokens if rule_fn(t["word"]) and t[outcome_key] == 0)
    c = sum(1 for t in tokens if not rule_fn(t["word"]) and t[outcome_key] == 1)
    d = sum(1 for t in tokens if not rule_fn(t["word"]) and t[outcome_key] == 0)
    return p_perm, fisher_exact_right(a, b, c, d)


def eval_layer(tokens: list[dict], layer_name: str) -> tuple[list[dict], dict]:
    """Scan initial/final 1-sign affixes against contextual outcomes on a single word_source layer."""
    n_tok = len(tokens)
    types_by_init: dict[str, set[str]] = collections.defaultdict(set)
    types_by_final: dict[str, set[str]] = collections.defaultdict(set)
    for t in tokens:
        parts = t["word"].split("-")
        types_by_init[parts[0]].add(t["word"])
        types_by_final[parts[-1]].add(t["word"])

    rules: list[tuple[str, str, object]] = []
    for sgn, wset in sorted(types_by_init.items()):
        if len(wset) >= 5:
            rules.append((f"init:{sgn}-", "initial", lambda w, s=sgn: w.split("-")[0] == s))
    for sgn, wset in sorted(types_by_final.items()):
        if len(wset) >= 5:
            rules.append((f"final:-{sgn}", "final", lambda w, s=sgn: w.split("-")[-1] == s))

    outcomes = [
        "supp_tablet",
        "supp_stone_vessel",
        "supp_nodule",
        "supp_roundel",
        "logo_personnel",
        "logo_ag_commodity",
        "slot_doc_initial",
        "site_HT",
        "site_KH",
        "site_ZA",
        "site_PH",
    ]

    candidates = []
    for rname, rkind, rfn in rules:
        matched_words = [t["word"] for t in tokens if rfn(t["word"])]
        w_counts = collections.Counter(matched_words)
        top_word = w_counts.most_common(1)[0][0] if w_counts else None
        n_rule = len(matched_words)
        if n_rule < 6:
            continue

        for out_k in outcomes:
            n_pos = sum(t[out_k] for t in tokens)
            if n_pos < 6 or n_pos > n_tok - 6:
                continue
            a = sum(1 for t in tokens if rfn(t["word"]) and t[out_k] == 1)
            b = n_rule - a
            c = n_pos - a
            d = n_tok - n_rule - c
            p_raw = fisher_exact_right(a, b, c, d)
            if p_raw >= 0.01:
                continue

            # Drop single most frequent matched word type
            toks_drop = [t for t in tokens if t["word"] != top_word]
            a_d = sum(1 for t in toks_drop if rfn(t["word"]) and t[out_k] == 1)
            n_r_d = sum(1 for t in toks_drop if rfn(t["word"]))
            n_p_d = sum(t[out_k] for t in toks_drop)
            p_drop_fisher = fisher_exact_right(a_d, n_r_d - a_d, n_p_d - a_d, len(toks_drop) - n_r_d - n_p_d + a_d)

            # Object-clustered permutation (10,000 draws) on full & drop-top
            p_perm, _ = object_clustered_perm_p(tokens, rfn, out_k, n_perm=10000, seed=20261203)
            p_perm_drop, _ = object_clustered_perm_p(toks_drop, rfn, out_k, n_perm=5000, seed=20261204)

            # Projected 30% held-out attainable Fisher p-value floor (scaled by 30/70)
            scale = 30.0 / 70.0
            proj_n_rule = max(1, round(n_rule * scale))
            proj_n_pos = max(1, round(n_pos * scale))
            proj_n_tot = max(proj_n_rule + proj_n_pos, round(n_tok * scale))
            proj_floor = min_attainable_fisher(proj_n_rule, proj_n_pos, proj_n_tot)

            candidates.append(
                {
                    "layer": layer_name,
                    "rule": rname,
                    "kind": rkind,
                    "outcome": out_k,
                    "n_rule_tokens": n_rule,
                    "n_rule_types": len(w_counts),
                    "rule_pos_hits": a,
                    "rule_rate": round(a / n_rule, 4),
                    "base_rate": round(n_pos / n_tok, 4),
                    "p_fisher_raw": float(f"{p_raw:.3e}"),
                    "p_perm_obj_clustered": round(p_perm, 6),
                    "top_word_dropped": top_word,
                    "top_word_freq": w_counts[top_word] if top_word else 0,
                    "p_fisher_drop_top": float(f"{p_drop_fisher:.3e}"),
                    "p_perm_drop_top": round(p_perm_drop, 6),
                    "proj_30pct_attainable_floor": float(f"{proj_floor:.3e}"),
                    "top_5_words": w_counts.most_common(5),
                }
            )

    candidates.sort(key=lambda x: (x["p_perm_drop_top"], x["p_perm_obj_clustered"], x["p_fisher_drop_top"]))
    summary = {
        "layer": layer_name,
        "n_tokens": n_tok,
        "n_types": len({t["word"] for t in tokens}),
        "n_objects": len({t["parent_object"] for t in tokens}),
        "n_rules_tested": len(rules),
        "n_candidates_raw_p_lt_001": len(candidates),
    }
    return candidates, summary


def main() -> None:
    corpus = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    sigla_db = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))
    splits = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))

    sp = splits["splits"]["stratified_70_30"]
    disc_faces = set(sp["discovery_faces"])
    held_faces = set(sp["held_out_faces"])
    assert len(disc_faces & held_faces) == 0

    sig_idx = build_sigla_index(sigla_db)

    sigla_tokens: list[dict] = []
    lineara_tokens: list[dict] = []
    seen_ids: set[str] = set()
    raw_sigla_word_count = 0
    raw_lineara_word_count = 0

    for fid in sorted(disc_faces):
        assert fid in disc_faces and fid not in held_faces
        seen_ids.add(fid)
        rec = corpus[fid]
        pobj = rec.get("parent_object") or fid
        ws = rec.get("word_source")
        supp = str(rec.get("type") or "").lower()
        site = str(rec.get("site") or "").upper()
        sig_doc = sig_idx.get(rec.get("sigla_id") or "") or sig_idx.get(fid) or sig_idx.get(fid.replace(" ", ""))
        has_pers, has_ag = classify_doc_logograms(rec, sig_doc)

        base_ctx = {
            "face_id": fid,
            "parent_object": pobj,
            "supp_tablet": int("tablet" in supp),
            "supp_stone_vessel": int("stone" in supp or "vessel" in supp or "libation" in supp),
            "supp_nodule": int("nodule" in supp),
            "supp_roundel": int("roundel" in supp),
            "logo_personnel": int(has_pers),
            "logo_ag_commodity": int(has_ag),
            "site_HT": int("HAGHIA TRIADA" in site or "AGIA TRIADA" in site or fid.startswith("HT ")),
            "site_KH": int("KHANIA" in site or fid.startswith("KH ")),
            "site_ZA": int("ZAKRO" in site or fid.startswith("ZA ")),
            "site_PH": int("PHAISTOS" in site or fid.startswith("PH ")),
        }

        if ws == "sigla":
            raw_sigla_word_count += len(rec.get("words") or [])
            for item in extract_sigla_intact_words(sig_doc):
                sigla_tokens.append({**base_ctx, "word": item["word"], "slot_doc_initial": item["is_first_word"]})
        elif ws == "lineara":
            raw_words = rec.get("words") or []
            raw_lineara_word_count += len(raw_words)
            for wi, rw in enumerate(raw_words):
                nw = norm_la_word(rw)
                if not nw:
                    continue
                lineara_tokens.append({**base_ctx, "word": nw, "slot_doc_initial": int(wi == 0)})

    assert len(seen_ids & held_faces) == 0, "LEAKAGE GUARD FAILED!"

    sig_cands, sig_sum = eval_layer(sigla_tokens, "sigla")
    lin_cands, lin_sum = eval_layer(lineara_tokens, "lineara")

    # Cross-layer replication map
    lin_map = {(c["rule"], c["outcome"]): c for c in lin_cands}
    sig_map = {(c["rule"], c["outcome"]): c for c in sig_cands}
    for c in sig_cands:
        rep = lin_map.get((c["rule"], c["outcome"]))
        c["replicates_in_other_layer"] = bool(rep)
        c["other_layer_p_perm"] = rep["p_perm_obj_clustered"] if rep else None
    for c in lin_cands:
        rep = sig_map.get((c["rule"], c["outcome"]))
        c["replicates_in_other_layer"] = bool(rep)
        c["other_layer_p_perm"] = rep["p_perm_obj_clustered"] if rep else None

    # Also build stem-sharing alternation summary on SigLA discovery
    sig_types = sorted({t["word"] for t in sigla_tokens})
    type_set = set(sig_types)
    stem_pairs = []
    for w in sig_types:
        parts = w.split("-")
        if len(parts) >= 3:
            s_pref = "-".join(parts[1:])
            s_suf = "-".join(parts[:-1])
            if s_pref in type_set:
                stem_pairs.append(("prefix", parts[0], s_pref, w))
            if s_suf in type_set:
                stem_pairs.append(("suffix", parts[-1], s_suf, w))

    report = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "split_used": "stratified_70_30 (DISCOVERY ONLY; held_out untouched)",
        "held_out_faces_touched": 0,
        "edge_filter_counts": {
            "sigla_raw_words": raw_sigla_word_count,
            "sigla_edge_intact_tokens": len(sigla_tokens),
            "lineara_raw_words": raw_lineara_word_count,
            "lineara_clean_tokens": len(lineara_tokens),
        },
        "sigla_summary": sig_sum,
        "lineara_summary": lin_sum,
        "stem_containment_counts_sigla": {
            "total_pairs": len(stem_pairs),
            "prefix_pairs": sum(1 for x in stem_pairs if x[0] == "prefix"),
            "suffix_pairs": sum(1 for x in stem_pairs if x[0] == "suffix"),
            "top_prefixes": collections.Counter(x[1] for x in stem_pairs if x[0] == "prefix").most_common(10),
            "top_suffixes": collections.Counter(x[1] for x in stem_pairs if x[0] == "suffix").most_common(10),
        },
        "sigla_top_candidates": sig_cands[:25],
        "lineara_top_candidates": lin_cands[:25],
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        "# Branch 1B Discovery Report — Edge-Intact Morphological Alternations",
        "",
        f"- **Created (UTC):** `{report['created_utc']}`",
        f"- **Split:** `stratified_70_30` — **DISCOVERY ONLY** (`{len(seen_ids)}` faces, **0 held-out touched**)",
        f"- **Edge-intact filter (Trap #1):** SigLA `{raw_sigla_word_count}` raw → `{len(sigla_tokens)}` edge-intact tokens (`{sig_sum['n_types']}` types across `{sig_sum['n_objects']}` objects); `lineara` `{raw_lineara_word_count}` raw → `{len(lineara_tokens)}` clean tokens (`{lin_sum['n_types']}` types across `{lin_sum['n_objects']}` objects).",
        "",
        "## Top Candidates — `sigla` Layer (Sorted by Drop-Top Object-Clustered `p_perm`)",
        "",
        "| Rule | Outcome | Hits/Rule (Rate vs Base) | Obj-Perm `p` | Drop-Top `p` | Top Word (freq) | Proj 30% Floor | Replicates in `lineara`? |",
        "|---|---|---|---:|---:|---|---:|---|",
    ]
    for c in sig_cands[:15]:
        md.append(
            f"| `{c['rule']}` | `{c['outcome']}` | {c['rule_pos_hits']}/{c['n_rule_tokens']} "
            f"({c['rule_rate']:.2f} vs {c['base_rate']:.2f}) | `{c['p_perm_obj_clustered']}` | "
            f"`{c['p_perm_drop_top']}` | `{c['top_word_dropped']}` ({c['top_word_freq']}) | "
            f"`{c['proj_30pct_attainable_floor']:.1e}` | `{c['replicates_in_other_layer']}` |"
        )

    md.extend([
        "",
        "## Top Candidates — `lineara` Layer",
        "",
        "| Rule | Outcome | Hits/Rule (Rate vs Base) | Obj-Perm `p` | Drop-Top `p` | Top Word (freq) | Proj 30% Floor | Replicates in `sigla`? |",
        "|---|---|---|---:|---:|---|---:|---|",
    ])
    for c in lin_cands[:15]:
        md.append(
            f"| `{c['rule']}` | `{c['outcome']}` | {c['rule_pos_hits']}/{c['n_rule_tokens']} "
            f"({c['rule_rate']:.2f} vs {c['base_rate']:.2f}) | `{c['p_perm_obj_clustered']}` | "
            f"`{c['p_perm_drop_top']}` | `{c['top_word_dropped']}` ({c['top_word_freq']}) | "
            f"`{c['proj_30pct_attainable_floor']:.1e}` | `{c['replicates_in_other_layer']}` |"
        )

    md.extend([
        "",
        "## Edge-Intact Stem-Containment Summary (`sigla` discovery)",
        f"- Total pairs: `{len(stem_pairs)}` (`prefix={report['stem_containment_counts_sigla']['prefix_pairs']}`, `suffix={report['stem_containment_counts_sigla']['suffix_pairs']}`)",
        f"- Top prefixes: `{report['stem_containment_counts_sigla']['top_prefixes']}`",
        f"- Top suffixes: `{report['stem_containment_counts_sigla']['top_suffixes']}`",
        "",
        "> **Novelty warning:** Stone-vessel `A-`/`JA-` and libation-formula patterns are already well known in the literature (e.g., Davis 2014). Any candidate shortlisted for freezing must be checked for novelty before unlocking `held_out`.",
    ])
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} and {OUT_JSON}")
    print("SIGLA SUMMARY:", json.dumps(sig_sum))
    print("LINEARA SUMMARY:", json.dumps(lin_sum))
    print("TOP 5 SIGLA:")
    for c in sig_cands[:5]:
        print(" ", c["rule"], c["outcome"], f"rate={c['rule_rate']}/{c['base_rate']}", f"p_perm={c['p_perm_obj_clustered']}", f"p_drop={c['p_perm_drop_top']}", f"floor={c['proj_30pct_attainable_floor']:.1e}", f"rep={c['replicates_in_other_layer']}")
    print("TOP 5 LINEARA:")
    for c in lin_cands[:5]:
        print(" ", c["rule"], c["outcome"], f"rate={c['rule_rate']}/{c['base_rate']}", f"p_perm={c['p_perm_obj_clustered']}", f"p_drop={c['p_perm_drop_top']}", f"floor={c['proj_30pct_attainable_floor']:.1e}", f"rep={c['replicates_in_other_layer']}")


if __name__ == "__main__":
    main()
