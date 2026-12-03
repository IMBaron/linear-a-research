"""Branch 1B: One-Shot Pre-Registered Held-Out Evaluator.

STRICT INTEGRITY & ANTI-LEAKAGE:
  1. Hard-verifies SHA-256 seals of:
     - data/splits/branch1_splits.json (via branch1_splits.sha256)
     - branch1_morphology/FROZEN_HYPOTHESES.json (via FROZEN_HYPOTHESES.sha256)
     - pinned corpus files (navarre_corpus.json, kaphtor_sigla_db.json)
     Aborts immediately on any mismatch.
  2. Loads ONLY `held_out_faces` of `stratified_70_30` and asserts zero overlap
     with `discovery_faces`.
  3. Evaluates the exact k=5 pre-registered hypotheses under:
     - Definition A (Strict Edge-Intact SigLA — primary)
     - Definition B (Standard Navarre-AI SigLA — baseline)
     - Cross-layer reference (`word_source == "lineara"` held-out faces)
  4. Runs exact Fisher (1-sided & 2-sided), 100,000-draw token permutation,
     100,000-draw parent_object-clustered permutation, distinct word-type Fisher,
     drop-single-most-frequent-matched-word-type survival, and physical edge /
     lacuna / lineara.xyz witness audit.
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from parse_lineara_js import parse_lineara_inscriptions  # noqa: E402

NAVARRE_PATH = ROOT / "data" / "pinned" / "navarre_corpus.json"
SIGLA_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"
SPLIT_PATH = ROOT / "data" / "splits" / "branch1_splits.json"
SPLIT_SHA_PATH = ROOT / "data" / "splits" / "branch1_splits.sha256"
HYP_PATH = ROOT / "branch1_morphology" / "FROZEN_HYPOTHESES.json"
HYP_SHA_PATH = ROOT / "branch1_morphology" / "FROZEN_HYPOTHESES.sha256"

OUT_JSON = ROOT / "reports" / "branch1_heldout_eval.json"
OUT_MD = ROOT / "reports" / "branch1_heldout_eval.md"

SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
LACUNA_CODEPOINTS = {chr(cp) for cp in range(0x1076B, 0x10770)}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def verify_sha256_seal(data_path: Path, sha_path: Path) -> str:
    if not data_path.exists() or not sha_path.exists():
        raise SystemExit(f"SEAL ERROR: Missing {data_path} or {sha_path}")
    expected = sha_path.read_text(encoding="utf-8").strip().split()[0].lower()
    actual = sha256_file(data_path)
    if actual != expected:
        raise SystemExit(
            f"SEAL MISMATCH for {data_path.name}: expected {expected}, got {actual}"
        )
    return actual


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


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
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


def min_attainable_fisher(n_rule: int, n_pos: int, n_total: int) -> float:
    if n_rule <= 0 or n_pos <= 0 or n_total <= max(n_rule, n_pos):
        return 1.0
    max_a = min(n_rule, n_pos)
    return fisher_exact_right(
        max_a, n_rule - max_a, n_pos - max_a, n_total - n_rule - n_pos + max_a
    )


def bonf(p: float, k: int) -> float:
    return min(1.0, p * k)


def token_perm_p(
    n_tok: int, n_rule: int, n_pos: int, obs_hits: int, n_perm: int, seed: int
) -> float:
    """Exact-distribution token-level permutation test (1-sided right-tail)."""
    if n_tok == 0 or n_rule == 0 or n_pos == 0:
        return 1.0
    if obs_hits <= 0:
        return 1.0
    rng = random.Random(seed)
    # Sampling min(n_rule, n_pos) indices without replacement from n_tok
    # and counting how many fall in < max(n_rule, n_pos) is identically
    # distributed to shuffling all n_tok binary labels.
    if n_rule <= n_pos:
        k_draw, thresh = n_rule, n_pos
    else:
        k_draw, thresh = n_pos, n_rule
    pop = range(n_tok)
    sample = rng.sample
    ge = 0
    for _ in range(n_perm):
        hits = 0
        for x in sample(pop, k_draw):
            if x < thresh:
                hits += 1
        if hits >= obs_hits:
            ge += 1
    return (1 + ge) / (n_perm + 1)


def obj_clustered_perm_p(
    tokens: list[dict], rule_fn, outcome_key: str, n_perm: int, seed: int
) -> float:
    """Exact-distribution parent_object-clustered permutation test (1-sided right-tail)."""
    by_obj: dict[str, list[dict]] = collections.defaultdict(list)
    for t in tokens:
        by_obj[t["parent_object"]].append(t)
    if not by_obj:
        return 1.0

    # Assert outcome is constant within each parent_object
    for pobj, rows in by_obj.items():
        ys = {r[outcome_key] for r in rows}
        if len(ys) != 1:
            raise ValueError(
                f"Outcome {outcome_key} not constant within parent_object {pobj}: {ys}"
            )

    objs = sorted(by_obj.keys())
    m_total = len(objs)
    obj_rule_cnt = [sum(1 for r in by_obj[o] if rule_fn(r["word"])) for o in objs]
    obj_y = [by_obj[o][0][outcome_key] for o in objs]
    m_pos = sum(obj_y)
    obs_hits = sum(c for c, y in zip(obj_rule_cnt, obj_y) if y == 1)

    if obs_hits <= 0 or m_pos == 0 or m_pos == m_total:
        return 1.0

    nonzero_cnts = [c for c in obj_rule_cnt if c > 0]
    k_nz = len(nonzero_cnts)
    if k_nz == 0:
        return 1.0

    rng = random.Random(seed)
    pop = range(m_total)
    sample = rng.sample
    ge = 0
    if k_nz <= m_pos:
        # Assign each nonzero-rule object a distinct uniform random slot in 0..m_total-1;
        # slots < m_pos receive y=1. Identical in distribution to shuffling obj_y.
        for _ in range(n_perm):
            sim = 0
            for slot, cnt in zip(sample(pop, k_nz), nonzero_cnts):
                if slot < m_pos:
                    sim += cnt
            if sim >= obs_hits:
                ge += 1
    else:
        # Sample m_pos positive objects directly
        for _ in range(n_perm):
            sim = 0
            for idx in sample(pop, m_pos):
                sim += obj_rule_cnt[idx]
            if sim >= obs_hits:
                ge += 1

    return (1 + ge) / (n_perm + 1)


def distinct_type_fisher(
    tokens: list[dict], rule_fn, outcome_key: str
) -> dict:
    """Distinct word-type Fisher exact test (each distinct word counted once).

    A distinct word type w has y(w) = 1 iff it occurs on >= 1 positive-outcome face.
    Also tracks n_overlap_types (words occurring in both positive and negative faces).
    """
    by_word: dict[str, set[int]] = collections.defaultdict(set)
    for t in tokens:
        by_word[t["word"]].add(t[outcome_key])

    a = b = c = d = 0
    overlap_matched = []
    overlap_all = 0
    for w, ys in by_word.items():
        if len(ys) > 1:
            overlap_all += 1
            if rule_fn(w):
                overlap_matched.append(w)
        y = 1 if 1 in ys else 0
        m = 1 if rule_fn(w) else 0
        if m and y:
            a += 1
        elif m and not y:
            b += 1
        elif not m and y:
            c += 1
        else:
            d += 1

    return {
        "n_types_total": len(by_word),
        "n_types_rule": a + b,
        "n_types_pos": a + c,
        "a": a,
        "b": b,
        "c": c,
        "d": d,
        "n_overlap_types_all": overlap_all,
        "overlap_matched_words": sorted(overlap_matched),
        "p_fisher_right": fisher_exact_right(a, b, c, d),
        "p_fisher_two_sided": fisher_exact_two_sided(a, b, c, d),
    }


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
    """Definition A: Strict edge-intact, certain-only words from sigla_db positions."""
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
        out.append({"word": wn, "is_first_word": int(wi == 0), "positions": wpos})
    return out


def extract_lineara_context(
    la_records: dict[str, dict], rec: dict, fid: str, target_word: str
) -> str:
    lid = rec.get("lineara_id") or fid.replace(" ", "")
    la = la_records.get(lid) or la_records.get(fid.replace(" ", "")) or la_records.get(fid)
    if not la:
        return "[no lineara.xyz record]"
    tw = la.get("transliteratedWords") or []
    if not tw:
        return "[empty transliteratedWords]"
    # Join lines cleanly
    parts = []
    for tok in tw:
        if tok == "\n":
            parts.append(" / ")
        else:
            parts.append(str(tok))
    joined = " ".join(parts).replace("  /  ", " / ").strip()
    # Try to find a window around target_word if long
    if len(joined) <= 180:
        return joined
    # Find normalized token position
    norm_tw = [norm_la_word(x) for x in tw]
    idxs = [i for i, nw in enumerate(norm_tw) if nw == target_word]
    if idxs:
        i0 = idxs[0]
        lo = max(0, i0 - 4)
        hi = min(len(tw), i0 + 5)
        snippet = " ".join(" / " if x == "\n" else str(x) for x in tw[lo:hi])
        prefix = "... " if lo > 0 else ""
        suffix = " ..." if hi < len(tw) else ""
        return f"{prefix}{snippet}{suffix}"
    return joined[:177] + "..."


def evaluate_hypothesis(
    tokens: list[dict],
    hyp: dict,
    k: int,
    n_perm: int,
    seed: int,
) -> dict:
    pat = re.compile(hyp["regex"])
    outcome_key = hyp["outcome"]

    def rule_fn(w: str) -> bool:
        return bool(pat.match(w))

    n_tok = len(tokens)
    matched = [t for t in tokens if rule_fn(t["word"])]
    n_rule = len(matched)
    n_pos = sum(t[outcome_key] for t in tokens)
    a = sum(1 for t in matched if t[outcome_key] == 1)
    b = n_rule - a
    c = n_pos - a
    d = n_tok - n_rule - c

    p_f_right = fisher_exact_right(a, b, c, d)
    p_f_two = fisher_exact_two_sided(a, b, c, d)
    p_floor = min_attainable_fisher(n_rule, n_pos, n_tok)
    p_tok_perm = token_perm_p(n_tok, n_rule, n_pos, a, n_perm=n_perm, seed=seed)
    p_obj_perm = obj_clustered_perm_p(tokens, rule_fn, outcome_key, n_perm=n_perm, seed=seed)
    dt_res = distinct_type_fisher(tokens, rule_fn, outcome_key)

    # Identify single most frequent matched word type (tie-break by pos_hits desc, then word asc)
    w_tot = collections.Counter(t["word"] for t in matched)
    w_pos = collections.Counter(t["word"] for t in matched if t[outcome_key] == 1)
    if w_tot:
        top_word = sorted(w_tot.keys(), key=lambda w: (-w_tot[w], -w_pos[w], w))[0]
    else:
        top_word = None

    if top_word is not None:
        toks_drop = [t for t in tokens if t["word"] != top_word]
        m_d = [t for t in toks_drop if rule_fn(t["word"])]
        a_d = sum(1 for t in m_d if t[outcome_key] == 1)
        n_r_d = len(m_d)
        n_p_d = sum(t[outcome_key] for t in toks_drop)
        b_d = n_r_d - a_d
        c_d = n_p_d - a_d
        d_d = len(toks_drop) - n_r_d - c_d
        p_d_f_right = fisher_exact_right(a_d, b_d, c_d, d_d)
        p_d_f_two = fisher_exact_two_sided(a_d, b_d, c_d, d_d)
        p_d_obj_perm = obj_clustered_perm_p(
            toks_drop, rule_fn, outcome_key, n_perm=n_perm, seed=seed + 1
        )
        dt_drop = distinct_type_fisher(toks_drop, rule_fn, outcome_key)
    else:
        a_d = b_d = c_d = d_d = n_r_d = n_p_d = 0
        p_d_f_right = p_d_f_two = p_d_obj_perm = 1.0
        dt_drop = {
            "n_types_total": 0,
            "n_types_rule": 0,
            "n_types_pos": 0,
            "a": 0,
            "b": 0,
            "c": 0,
            "d": 0,
            "p_fisher_right": 1.0,
            "p_fisher_two_sided": 1.0,
        }

    # Check if top positive-hit matched word differs from top overall matched word
    top_pos_word = (
        sorted(w_pos.keys(), key=lambda w: (-w_pos[w], -w_tot[w], w))[0]
        if w_pos
        else None
    )
    drop_top_pos_info = None
    if top_pos_word and top_pos_word != top_word:
        toks_dp = [t for t in tokens if t["word"] != top_pos_word]
        m_dp = [t for t in toks_dp if rule_fn(t["word"])]
        a_dp = sum(1 for t in m_dp if t[outcome_key] == 1)
        n_r_dp = len(m_dp)
        n_p_dp = sum(t[outcome_key] for t in toks_dp)
        b_dp = n_r_dp - a_dp
        c_dp = n_p_dp - a_dp
        d_dp = len(toks_dp) - n_r_dp - c_dp
        p_dp_f = fisher_exact_right(a_dp, b_dp, c_dp, d_dp)
        p_dp_obj = obj_clustered_perm_p(
            toks_dp, rule_fn, outcome_key, n_perm=n_perm, seed=seed + 2
        )
        dt_dp = distinct_type_fisher(toks_dp, rule_fn, outcome_key)
        drop_top_pos_info = {
            "word_dropped": top_pos_word,
            "word_total_freq": w_tot[top_pos_word],
            "word_pos_hits": w_pos[top_pos_word],
            "table": {"a": a_dp, "b": b_dp, "c": c_dp, "d": d_dp},
            "p_fisher_right": p_dp_f,
            "p_fisher_right_bonf": bonf(p_dp_f, k),
            "p_obj_perm": p_dp_obj,
            "p_obj_perm_bonf": bonf(p_dp_obj, k),
            "p_distinct_type_fisher_right": dt_dp["p_fisher_right"],
            "p_distinct_type_fisher_right_bonf": bonf(dt_dp["p_fisher_right"], k),
        }

    # Positive-hit object count
    pos_hit_objs = sorted({t["parent_object"] for t in matched if t[outcome_key] == 1})

    return {
        "id": hyp["id"],
        "label": hyp["label"],
        "rule": hyp["rule"],
        "outcome": outcome_key,
        "n_tokens_total": n_tok,
        "n_rule_tokens": n_rule,
        "n_rule_types": len(w_tot),
        "n_pos_tokens": n_pos,
        "table": {"a": a, "b": b, "c": c, "d": d},
        "pos_hit_objects": len(pos_hit_objs),
        "rule_rate": round(a / n_rule, 4) if n_rule else 0.0,
        "base_rate": round(n_pos / n_tok, 4) if n_tok else 0.0,
        "min_attainable_fisher_raw": p_floor,
        "min_attainable_fisher_bonf": bonf(p_floor, k),
        "p_fisher_right": p_f_right,
        "p_fisher_right_bonf": bonf(p_f_right, k),
        "p_fisher_two_sided": p_f_two,
        "p_fisher_two_sided_bonf": bonf(p_f_two, k),
        "p_token_perm": p_tok_perm,
        "p_token_perm_bonf": bonf(p_tok_perm, k),
        "p_obj_perm": p_obj_perm,
        "p_obj_perm_bonf": bonf(p_obj_perm, k),
        "distinct_type": {
            **dt_res,
            "p_fisher_right_bonf": bonf(dt_res["p_fisher_right"], k),
            "p_fisher_two_sided_bonf": bonf(dt_res["p_fisher_two_sided"], k),
        },
        "drop_top_word": {
            "word_dropped": top_word,
            "word_total_freq": w_tot[top_word] if top_word else 0,
            "word_pos_hits": w_pos[top_word] if top_word else 0,
            "table": {"a": a_d, "b": b_d, "c": c_d, "d": d_d},
            "p_fisher_right": p_d_f_right,
            "p_fisher_right_bonf": bonf(p_d_f_right, k),
            "p_fisher_two_sided": p_d_f_two,
            "p_fisher_two_sided_bonf": bonf(p_d_f_two, k),
            "p_obj_perm": p_d_obj_perm,
            "p_obj_perm_bonf": bonf(p_d_obj_perm, k),
            "distinct_type": {
                **dt_drop,
                "p_fisher_right_bonf": bonf(dt_drop["p_fisher_right"], k),
            },
        },
        "drop_top_pos_word_if_different": drop_top_pos_info,
        "matched_word_counts": w_tot.most_common(15),
        "pos_matched_word_counts": w_pos.most_common(15),
    }


def fmt_p(p: float) -> str:
    if p < 0.0001:
        return f"{p:.2e}"
    return f"{p:.5f}"


def main() -> None:
    # 1. Hard-verify SHA-256 seals BEFORE loading held-out
    actual_split_sha = verify_sha256_seal(SPLIT_PATH, SPLIT_SHA_PATH)
    actual_hyp_sha = verify_sha256_seal(HYP_PATH, HYP_SHA_PATH)

    frozen = json.loads(HYP_PATH.read_text(encoding="utf-8"))
    if frozen["split_sha256"].lower() != actual_split_sha:
        raise SystemExit(
            f"SEAL MISMATCH: FROZEN_HYPOTHESES.json split_sha256={frozen['split_sha256']} != {actual_split_sha}"
        )
    actual_navarre_sha = sha256_file(NAVARRE_PATH)
    actual_sigla_sha = sha256_file(SIGLA_PATH)
    if frozen["pinned_data_sha256"]["navarre_corpus.json"].lower() != actual_navarre_sha:
        raise SystemExit("SEAL MISMATCH: navarre_corpus.json SHA-256 mismatch")
    if frozen["pinned_data_sha256"]["kaphtor_sigla_db.json"].lower() != actual_sigla_sha:
        raise SystemExit("SEAL MISMATCH: kaphtor_sigla_db.json SHA-256 mismatch")

    try:
        git_head = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
        ).strip()
    except Exception:
        git_head = "unknown"

    # 2. Load ONLY held_out_faces and assert zero overlap with discovery_faces
    splits = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))
    sp = splits["splits"][frozen["split_name"]]
    disc_faces = set(sp["discovery_faces"])
    held_faces = set(sp["held_out_faces"])
    assert len(disc_faces & held_faces) == 0, "LEAKAGE ERROR: discovery & held_out overlap!"

    corpus = json.loads(NAVARRE_PATH.read_text(encoding="utf-8"))
    sigla_db = json.loads(SIGLA_PATH.read_text(encoding="utf-8"))
    sig_idx = build_sigla_index(sigla_db)
    la_records = parse_lineara_inscriptions()["records"]

    # 3. Extract held-out tokens for Def A, Def B, and lineara cross-layer
    def_a_tokens: list[dict] = []
    def_b_tokens: list[dict] = []
    lineara_tokens: list[dict] = []

    held_objs: set[str] = set()
    sigla_word_faces = 0
    lineara_word_faces = 0
    raw_sigla_words = 0

    for fid in sorted(held_faces):
        assert fid in held_faces and fid not in disc_faces
        rec = corpus[fid]
        pobj = rec.get("parent_object") or fid
        held_objs.add(pobj)
        ws = rec.get("word_source")
        supp = str(rec.get("type") or "").lower()
        site = str(rec.get("site") or "").upper()
        utext = str(rec.get("unicode_text") or "")
        lacuna_found = sorted({f"U+{ord(ch):05X}" for ch in utext if ch in LACUNA_CODEPOINTS})

        lid = rec.get("lineara_id") or fid.replace(" ", "")
        la_rec = la_records.get(lid) or la_records.get(fid.replace(" ", ""))
        scribe = (
            rec.get("scribe")
            or rec.get("gorila_scribe")
            or (la_rec.get("scribe") if la_rec else None)
            or "unknown"
        )
        gorila_ref = rec.get("gorila_ref") or "none"

        base_ctx = {
            "face_id": fid,
            "parent_object": pobj,
            "scribe": scribe,
            "gorila_ref": gorila_ref,
            "unicode_has_lacuna": bool(lacuna_found),
            "unicode_lacuna_cps": lacuna_found,
            "supp_roundel": int("roundel" in supp),
            "site_HT": int(
                "HAGHIA TRIADA" in site or "AGIA TRIADA" in site or fid.startswith("HT ")
            ),
            "site_KH": int("KHANIA" in site or fid.startswith("KH ")),
            "site_ZA": int("ZAKRO" in site or fid.startswith("ZA ")),
        }

        if ws == "sigla":
            raw_words = rec.get("words") or []
            if raw_words:
                sigla_word_faces += 1
            raw_sigla_words += len(raw_words)

            # Definition A: Strict edge-intact SigLA from kaphtor_sigla_db.json
            sig_doc = (
                sig_idx.get(rec.get("sigla_id") or "")
                or sig_idx.get(fid)
                or sig_idx.get(fid.replace(" ", ""))
            )
            for item in extract_sigla_intact_words(sig_doc):
                def_a_tokens.append({**base_ctx, "word": item["word"]})

            # Definition B: Standard Navarre-AI SigLA
            for rw in raw_words:
                nw = norm_la_word(rw)
                if nw:
                    def_b_tokens.append({**base_ctx, "word": nw})

        elif ws == "lineara":
            raw_words = rec.get("words") or []
            if raw_words:
                lineara_word_faces += 1
            for rw in raw_words:
                nw = norm_la_word(rw)
                if nw:
                    lineara_tokens.append({**base_ctx, "word": nw})

    k = int(frozen["k"])
    n_perm = int(frozen["n_perm"])
    seed = int(frozen["seed"])
    hyps = frozen["hypotheses"]

    results_def_a = []
    results_def_b = []
    results_lineara = []
    witness_audits: dict[str, dict] = {}

    for hi, hyp in enumerate(hyps):
        res_a = evaluate_hypothesis(def_a_tokens, hyp, k=k, n_perm=n_perm, seed=seed)
        res_b = evaluate_hypothesis(def_b_tokens, hyp, k=k, n_perm=n_perm, seed=seed)
        results_def_a.append(res_a)
        results_def_b.append(res_b)

        # Cross-layer lineara check (counts + Fisher)
        pat = re.compile(hyp["regex"])
        out_k = hyp["outcome"]
        m_lin = [t for t in lineara_tokens if pat.match(t["word"])]
        a_l = sum(1 for t in m_lin if t[out_k] == 1)
        n_r_l = len(m_lin)
        n_p_l = sum(t[out_k] for t in lineara_tokens)
        b_l = n_r_l - a_l
        c_l = n_p_l - a_l
        d_l = len(lineara_tokens) - n_r_l - c_l
        results_lineara.append(
            {
                "id": hyp["id"],
                "label": hyp["label"],
                "n_tokens_total": len(lineara_tokens),
                "table": {"a": a_l, "b": b_l, "c": c_l, "d": d_l},
                "rule_rate": round(a_l / n_r_l, 4) if n_r_l else 0.0,
                "base_rate": round(n_p_l / len(lineara_tokens), 4) if lineara_tokens else 0.0,
                "p_fisher_right": fisher_exact_right(a_l, b_l, c_l, d_l),
                "p_fisher_two_sided": fisher_exact_two_sided(a_l, b_l, c_l, d_l),
            }
        )

        # Trigger witness audit if raw p < 0.01 under Def A or Def B
        min_raw_p = min(
            res_a["p_fisher_right"],
            res_a["p_token_perm"],
            res_a["p_obj_perm"],
            res_b["p_fisher_right"],
            res_b["p_token_perm"],
            res_b["p_obj_perm"],
        )
        if min_raw_p < 0.01:
            def_a_pos_keys = collections.Counter(
                (t["face_id"], t["word"])
                for t in def_a_tokens
                if pat.match(t["word"]) and t[out_k] == 1
            )
            def_b_pos_keys = collections.Counter(
                (t["face_id"], t["word"])
                for t in def_b_tokens
                if pat.match(t["word"]) and t[out_k] == 1
            )
            all_keys = sorted(set(def_a_pos_keys.keys()) | set(def_b_pos_keys.keys()))
            rows = []
            for fid, word in all_keys:
                rec = corpus[fid]
                pobj = rec.get("parent_object") or fid
                utext = str(rec.get("unicode_text") or "")
                lac_cps = sorted(
                    {f"U+{ord(ch):05X}" for ch in utext if ch in LACUNA_CODEPOINTS}
                )
                lid = rec.get("lineara_id") or fid.replace(" ", "")
                la_rec = la_records.get(lid) or la_records.get(fid.replace(" ", ""))
                scribe = (
                    rec.get("scribe")
                    or rec.get("gorila_scribe")
                    or (la_rec.get("scribe") if la_rec else None)
                    or "unknown"
                )
                gorila_ref = rec.get("gorila_ref") or "none"
                rows.append(
                    {
                        "face_id": fid,
                        "parent_object": pobj,
                        "scribe": scribe,
                        "word": word,
                        "count_def_a": def_a_pos_keys[(fid, word)],
                        "count_def_b": def_b_pos_keys[(fid, word)],
                        "gorila_ref": gorila_ref,
                        "unicode_has_lacuna": bool(lac_cps),
                        "unicode_lacuna_cps": lac_cps,
                        "lineara_context": extract_lineara_context(
                            la_records, rec, fid, word
                        ),
                    }
                )
            witness_audits[hyp["id"]] = {
                "label": hyp["label"],
                "min_raw_p_observed": min_raw_p,
                "n_witness_rows": len(rows),
                "n_with_unicode_lacuna": sum(1 for r in rows if r["unicode_has_lacuna"]),
                "witnesses": rows,
            }

    # Classify outcomes against p1 (p_bonf < 0.01) and Full Win (p_bonf < 0.001)
    verdicts = []
    for ra, rb in zip(results_def_a, results_def_b):
        # Primary evaluation is Def A obj-clustered perm + drop-top survival; also report Def B
        def classify(r: dict) -> dict:
            fw_fisher = r["p_fisher_right_bonf"] < 0.001
            p1_fisher = r["p_fisher_right_bonf"] < 0.01
            fw_obj = r["p_obj_perm_bonf"] < 0.001
            p1_obj = r["p_obj_perm_bonf"] < 0.01
            survives_drop_p1 = (
                r["drop_top_word"]["p_fisher_right_bonf"] < 0.01
                and r["drop_top_word"]["p_obj_perm_bonf"] < 0.01
            )
            survives_drop_fw = (
                r["drop_top_word"]["p_fisher_right_bonf"] < 0.001
                and r["drop_top_word"]["p_obj_perm_bonf"] < 0.001
            )
            return {
                "full_win_fisher": fw_fisher,
                "p1_fisher": p1_fisher,
                "full_win_obj_perm": fw_obj,
                "p1_obj_perm": p1_obj,
                "survives_drop_top_p1": survives_drop_p1,
                "survives_drop_top_full_win": survives_drop_fw,
            }

        verdicts.append(
            {
                "id": ra["id"],
                "label": ra["label"],
                "def_a": classify(ra),
                "def_b": classify(rb),
            }
        )

    report = {
        "schema_version": "1.0.0",
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "seals": {
            "freeze_git_commit_sha": git_head,
            "frozen_hypotheses_sha256": actual_hyp_sha,
            "branch1_splits_sha256": actual_split_sha,
            "navarre_corpus_sha256": actual_navarre_sha,
            "kaphtor_sigla_db_sha256": actual_sigla_sha,
            "all_seals_verified": True,
        },
        "held_out_summary": {
            "split_name": frozen["split_name"],
            "n_held_out_objects": len(held_objs),
            "n_held_out_faces": len(held_faces),
            "overlap_with_discovery": 0,
            "sigla_word_bearing_faces": sigla_word_faces,
            "sigla_raw_words": raw_sigla_words,
            "def_a_strict_intact_tokens": len(def_a_tokens),
            "def_a_strict_intact_types": len({t["word"] for t in def_a_tokens}),
            "def_a_strict_intact_objects": len({t["parent_object"] for t in def_a_tokens}),
            "def_b_standard_tokens": len(def_b_tokens),
            "def_b_standard_types": len({t["word"] for t in def_b_tokens}),
            "def_b_standard_objects": len({t["parent_object"] for t in def_b_tokens}),
            "lineara_word_bearing_faces": lineara_word_faces,
            "lineara_clean_tokens": len(lineara_tokens),
        },
        "parameters": {"k": k, "n_perm": n_perm, "seed": seed},
        "results_def_a_strict_intact": results_def_a,
        "results_def_b_standard_navarre": results_def_b,
        "results_cross_layer_lineara": results_lineara,
        "verdicts": verdicts,
        "witness_audits_raw_p_lt_001": witness_audits,
    }

    OUT_JSON.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Build Markdown Report
    md: list[str] = [
        "# Branch 1B — Pre-Registered Held-Out Evaluation Report",
        "",
        "## Cryptographic Seals & Split Integrity",
        f"- **Evaluated (UTC):** `{report['created_utc']}`",
        f"- **Freeze Git Commit SHA:** `{git_head}`",
        f"- **`FROZEN_HYPOTHESES.json` SHA-256:** `{actual_hyp_sha}` (VERIFIED)",
        f"- **`branch1_splits.json` SHA-256:** `{actual_split_sha}` (VERIFIED)",
        f"- **Held-out split (`stratified_70_30`):** `{len(held_objs)}` physical objects / `{len(held_faces)}` faces / `{sigla_word_faces}` SigLA word-bearing faces / `{lineara_word_faces}` `lineara` word-bearing faces (**0** overlap with discovery).",
        f"- **Token counts:** Def A (Strict Edge-Intact SigLA) = `{len(def_a_tokens)}` tokens (`{report['held_out_summary']['def_a_strict_intact_types']}` types, `{report['held_out_summary']['def_a_strict_intact_objects']}` objects); Def B (Standard Navarre SigLA) = `{len(def_b_tokens)}` tokens (`{report['held_out_summary']['def_b_standard_types']}` types, `{report['held_out_summary']['def_b_standard_objects']}` objects); `lineara` cross-layer = `{len(lineara_tokens)}` tokens.",
        f"- **Parameters:** `k = {k}`, `n_perm = {n_perm:,}`, `seed = {seed}`. Full Win: `p_bonf < 0.001` (`raw < 0.0002`); Partial Win `p1`: `p_bonf < 0.01` (`raw < 0.002`).",
        "",
        "## Definition A — Strict Edge-Intact SigLA (Primary)",
        "",
        "| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s (Bonf) | Fisher 2-s (Bonf) | Tok-Perm (Bonf) | Obj-Perm (Bonf) | Type-Fisher (Bonf) | Min Floor | Drop-Top (`word`, Fisher / Obj-Perm / Type Bonf) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in results_def_a:
        t = r["table"]
        d = r["drop_top_word"]
        dt = r["distinct_type"]
        md.append(
            f"| `{r['id']}` | `{r['label']}` | {t['a']}/{r['n_rule_tokens']} ({r['rule_rate']:.2f} vs {r['base_rate']:.2f}) | "
            f"`{fmt_p(r['p_fisher_right'])}` (`{fmt_p(r['p_fisher_right_bonf'])}`) | "
            f"`{fmt_p(r['p_fisher_two_sided'])}` (`{fmt_p(r['p_fisher_two_sided_bonf'])}`) | "
            f"`{fmt_p(r['p_token_perm'])}` (`{fmt_p(r['p_token_perm_bonf'])}`) | "
            f"`{fmt_p(r['p_obj_perm'])}` (`{fmt_p(r['p_obj_perm_bonf'])}`) | "
            f"`{fmt_p(dt['p_fisher_right'])}` (`{fmt_p(dt['p_fisher_right_bonf'])}`) | "
            f"`{fmt_p(r['min_attainable_fisher_raw'])}` | "
            f"`{d['word_dropped']}` ({d['word_total_freq']}): `{fmt_p(d['p_fisher_right_bonf'])}` / `{fmt_p(d['p_obj_perm_bonf'])}` / `{fmt_p(d['distinct_type']['p_fisher_right_bonf'])}` |"
        )

    md.extend(
        [
            "",
            "## Definition B — Standard Navarre-AI SigLA (Baseline)",
            "",
            "| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s (Bonf) | Fisher 2-s (Bonf) | Tok-Perm (Bonf) | Obj-Perm (Bonf) | Type-Fisher (Bonf) | Min Floor | Drop-Top (`word`, Fisher / Obj-Perm / Type Bonf) |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for r in results_def_b:
        t = r["table"]
        d = r["drop_top_word"]
        dt = r["distinct_type"]
        md.append(
            f"| `{r['id']}` | `{r['label']}` | {t['a']}/{r['n_rule_tokens']} ({r['rule_rate']:.2f} vs {r['base_rate']:.2f}) | "
            f"`{fmt_p(r['p_fisher_right'])}` (`{fmt_p(r['p_fisher_right_bonf'])}`) | "
            f"`{fmt_p(r['p_fisher_two_sided'])}` (`{fmt_p(r['p_fisher_two_sided_bonf'])}`) | "
            f"`{fmt_p(r['p_token_perm'])}` (`{fmt_p(r['p_token_perm_bonf'])}`) | "
            f"`{fmt_p(r['p_obj_perm'])}` (`{fmt_p(r['p_obj_perm_bonf'])}`) | "
            f"`{fmt_p(dt['p_fisher_right'])}` (`{fmt_p(dt['p_fisher_right_bonf'])}`) | "
            f"`{fmt_p(r['min_attainable_fisher_raw'])}` | "
            f"`{d['word_dropped']}` ({d['word_total_freq']}): `{fmt_p(d['p_fisher_right_bonf'])}` / `{fmt_p(d['p_obj_perm_bonf'])}` / `{fmt_p(d['distinct_type']['p_fisher_right_bonf'])}` |"
        )

    md.extend(
        [
            "",
            "## Cross-Layer Reference — `lineara` Held-Out Faces (`70` word-bearing faces)",
            "",
            "| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s | Fisher 2-s |",
            "|---|---|---|---:|---:|",
        ]
    )
    for r in results_lineara:
        t = r["table"]
        n_r = t["a"] + t["b"]
        md.append(
            f"| `{r['id']}` | `{r['label']}` | {t['a']}/{n_r} ({r['rule_rate']:.2f} vs {r['base_rate']:.2f}) | "
            f"`{fmt_p(r['p_fisher_right'])}` | `{fmt_p(r['p_fisher_two_sided'])}` |"
        )

    md.extend(["", "## Physical Edge & Witness Audit (All Hypotheses with Raw `p < 0.01`)", ""])
    if not witness_audits:
        md.append("_No hypothesis achieved raw `p < 0.01` under either Definition A or Definition B._")
    else:
        for hid, aud in witness_audits.items():
            md.extend(
                [
                    f"### {hid}: `{aud['label']}` (`{aud['n_witness_rows']}` witness rows; `{aud['n_with_unicode_lacuna']}` faces with `U+1076B..U+1076F` lacuna)",
                    "",
                    "| Face ID | Parent Object | Scribe | Word | Def A / Def B | GORILA Ref | Unicode Lacuna? | `lineara.xyz` Transliteration Context |",
                    "|---|---|---|---|---|---|---|---|",
                ]
            )
            for w in aud["witnesses"]:
                lac_str = (
                    f"YES ({','.join(w['unicode_lacuna_cps'])})"
                    if w["unicode_has_lacuna"]
                    else "NO"
                )
                ctx_clean = w["lineara_context"].replace("|", "\\|")
                md.append(
                    f"| `{w['face_id']}` | `{w['parent_object']}` | {w['scribe']} | `{w['word']}` | "
                    f"{w['count_def_a']} / {w['count_def_b']} | {w['gorila_ref']} | {lac_str} | {ctx_clean} |"
                )
            md.append("")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    print(json.dumps(report["held_out_summary"], indent=2))
    print("VERDICTS:", json.dumps(verdicts, indent=2))


if __name__ == "__main__":
    main()
