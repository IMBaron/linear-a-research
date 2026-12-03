"""Controlled Audit of Kaphtor v1.3.2 Tests D, J, and K.

Implements 5 controlled experiments with Linear B (Mycenaean Greek positive control)
and Linear A evaluated side-by-side:
  1. Exp 1: DEFICIT regex audit (R0_kaphtor, R1_strict, R2_accounting_fair) on Tests J & K
  2. Exp 2: Synset-size equalization & cap audit (cap=40, cap=0, equalized_min_cap_top,
            equalized_min_cap_rand20) on Test J
  3. Exp 3: Strict pre-linguistic anchor hygiene & wanderwort stratification on Test J
  4. Exp 4: Trade-loan contamination negative control on real Linear B Greek (Test J)
  5. Exp 5: Test D hand-curated synsets audit (kilu -> kalu, anchor hygiene, wanderwörter)

Writes structured results to reports/branch3_audit_djk.json.
Does not modify any vendored Kaphtor file.
"""
from __future__ import annotations

import copy
import json
import math
import random
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KERNEL_DIR = Path(__file__).resolve().parent / "vendor_kaphtor" / "models" / "language-id-kernel"
sys.path.insert(0, str(KERNEL_DIR))
sys.path.insert(0, str(KERNEL_DIR / "render"))

import anchors_d as ad  # noqa: E402
import auto_anchors_j as aj  # noqa: E402
import c_align as a  # noqa: E402
import c_render as r  # noqa: E402
import fractions_k as fk  # noqa: E402
import lid  # noqa: E402

OUT_JSON = ROOT / "reports" / "branch3_audit_djk.json"
Word = tuple[tuple[str, str], ...]

# ---- Experiment 1 DEFICIT regex variants ----
DEFICIT_REGEXES: dict[str, str] = {
    "R0_kaphtor": r"\b(deficit|owe|debt|missing|shortfall|lack|lacking|finished|complete|end|schuld|mangel|fehlbetrag)\b",
    "R1_strict": r"\b(deficit|owe|debt|missing|shortfall|lack|lacking|schuld|mangel|fehlbetrag)\b",
    "R2_accounting_fair": r"\b(deficit|owe|owed|debt|missing|shortfall|shortage|lack|lacking|remainder|balance|due|withhold|arrears|schuld|mangel|fehlbetrag)\b",
}

# ---- Experiment 3 Clean Anchor Tiers ----
CLEAN_STRICT_7: list[tuple[str, str]] = [
    ("KU-RO", "TOTAL"),
    ("KI-RO", "DEFICIT"),
    ("SU-PU", "JAR"),
    ("PA-TA-QE", "BOWL"),
    ("DA-RO-PA", "JAR"),
    ("KU-NI-SU", "WHEAT"),
    ("KA-DI", "JAR"),
]
CLEAN_STRICT_10_PA3: list[tuple[str, str]] = CLEAN_STRICT_7 + [
    ("QA-PA₃", "BOWL"),
    ("KA-RO-PA₃", "JAR"),
    ("SU-PA₃-RA", "BOWL"),
]
NON_WANDERWORT_4: list[tuple[str, str]] = [
    ("KU-RO", "TOTAL"),
    ("KI-RO", "DEFICIT"),
    ("PA-TA-QE", "BOWL"),
    ("DA-RO-PA", "JAR"),
]
NON_WANDERWORT_7_PA3: list[tuple[str, str]] = NON_WANDERWORT_4 + [
    ("QA-PA₃", "BOWL"),
    ("KA-RO-PA₃", "JAR"),
    ("SU-PA₃-RA", "BOWL"),
]

# ---- Experiment 4 Trade-Loan Contamination Controls on Real Linear B Greek ----
LB_PLUS_2_LOANS: list[tuple[str, str]] = [
    ("TO-SO", "TOTAL"),
    ("O-PE-RO", "DEFICIT"),
    ("TI-RI-PO", "TRIPOD"),
    ("KA-DI", "JAR"),        # replaced A-PI-PO-RE-WE
    ("PA-KA-NA", "SWORD"),
    ("KU-NI-SU", "WHEAT"),   # replaced SI-TO
]
LB_PLUS_3_LOANS_JAR: list[tuple[str, str]] = [
    ("TO-SO", "TOTAL"),
    ("O-PE-RO", "DEFICIT"),
    ("SU-PU", "JAR"),        # replaced TI-RI-PO
    ("KA-DI", "JAR"),        # replaced A-PI-PO-RE-WE
    ("PA-KA-NA", "SWORD"),
    ("KU-NI-SU", "WHEAT"),   # replaced SI-TO
]
LB_PLUS_3_LOANS_BOWL: list[tuple[str, str]] = [
    ("TO-SO", "TOTAL"),
    ("O-PE-RO", "DEFICIT"),
    ("SU-PU", "BOWL"),       # replaced TI-RI-PO
    ("KA-DI", "JAR"),        # replaced A-PI-PO-RE-WE
    ("PA-KA-NA", "SWORD"),
    ("KU-NI-SU", "WHEAT"),   # replaced SI-TO
]

# ---- Experiment 5 Test D Anchor Subsets ----
D_STRICT_6: list[tuple[str, str]] = [
    ("KU-RO", "TOTAL"),
    ("KI-RO", "DEFICIT"),
    ("SU-PU", "VESSEL_CUP"),
    ("PA-TA-QE", "VESSEL_CUP"),
    ("KA-DI", "VESSEL_CUP"),
    ("KU-NI-SU", "GRAIN"),
]
D_NON_WANDERWORT_3: list[tuple[str, str]] = [
    ("KU-RO", "TOTAL"),
    ("KI-RO", "DEFICIT"),
    ("PA-TA-QE", "VESSEL_CUP"),
]


def build_patterns(deficit_regex: str) -> dict[str, re.Pattern]:
    pats = dict(aj.CONCEPT_PATTERNS)
    pats["DEFICIT"] = re.compile(deficit_regex, re.I)
    return pats


def extract_auto_synsets_with_meta(
    tables: r.Tables,
    signs: set,
    patterns: dict[str, re.Pattern],
) -> tuple[dict[str, dict[str, list[Word]]], dict[str, dict[str, int]], dict[str, dict[str, list[dict]]]]:
    """Exact replica of aj.extract_auto_synsets (uncapped) that also retains headword metadata."""
    greek_path = aj.CONTACT_DIR / "greek_lexicon.jsonl"
    if not greek_path.is_file():
        greek_path = aj.LSJ_GLOSSES
    sources: dict[str, list[Path]] = {
        "semitic": [
            aj.CONTACT_DIR / "akkadian_lexicon.jsonl",
            aj.CONTACT_DIR / "ugaritic_lexicon.jsonl",
            aj.CONTACT_DIR / "hebrew_lexicon.jsonl",
        ],
        "greek": [greek_path],
        "sumerian": [aj.SUMERIAN_LEX],
        "anatolian": [aj.CONTACT_DIR / "anatolian_lexicon.jsonl"],
        "hurrian": [aj.CONTACT_DIR / "hurrian_lexicon.jsonl"],
        "egyptian": [aj.CONTACT_DIR / "egyptian_lexicon.jsonl"],
    }
    active_sources = {
        lang: [p for p in paths if p.is_file()]
        for lang, paths in sources.items()
    }
    active_sources = {lang: paths for lang, paths in active_sources.items() if paths}

    raw_hits: dict[str, dict[str, dict[Word, tuple[int, int]]]] = {
        c: {l: {} for l in active_sources} for c in patterns
    }
    raw_meta: dict[str, dict[str, dict[Word, dict]]] = {
        c: {l: {} for l in active_sources} for c in patterns
    }

    for lang, paths in active_sources.items():
        for p in paths:
            src_name = p.name
            with p.open("r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    meaning = str(rec.get("meaning") or "")
                    if not meaning:
                        continue
                    matched_concepts = [c for c, pat in patterns.items() if pat.search(meaning)]
                    if not matched_concepts:
                        continue
                    w = aj._word_to_cv_keys(rec, lang, tables, signs)
                    if not w:
                        continue
                    headword = (
                        rec.get("lemma")
                        or rec.get("vocalization")
                        or rec.get("normalized")
                        or rec.get("form_original")
                        or rec.get("lb_key")
                        or ""
                    )
                    for c in matched_concepts:
                        spec = aj._gloss_specificity(meaning, patterns[c])
                        prev = raw_hits[c][lang].get(w)
                        if prev is None or spec < prev:
                            raw_hits[c][lang][w] = spec
                            raw_meta[c][lang][w] = {
                                "headword": str(headword),
                                "cv_keys": ["-".join(f"{k[0]}{k[1]}" for k in w)],
                                "cv_tuple": [list(k) for k in w],
                                "meaning": meaning[:160],
                                "specificity": list(spec),
                                "source": src_name,
                            }

    synsets: dict[str, dict[str, list[Word]]] = {}
    counts: dict[str, dict[str, int]] = {}
    meta: dict[str, dict[str, list[dict]]] = {}
    for c in patterns:
        synsets[c] = {}
        counts[c] = {}
        meta[c] = {}
        for lang in active_sources:
            ordered = sorted(raw_hits[c][lang].items(), key=lambda kv: (kv[1], kv[0]))
            words = [w for w, _ in ordered]
            synsets[c][lang] = words
            counts[c][lang] = len(words)
            meta[c][lang] = [raw_meta[c][lang][w] for w in words]
    return synsets, counts, meta


def cap_synsets(
    raw_synsets: dict[str, dict[str, list[Word]]],
    cap: int | None,
) -> dict[str, dict[str, list[Word]]]:
    if cap is None:
        return {c: {l: list(ws) for l, ws in by_l.items()} for c, by_l in raw_synsets.items()}
    return {c: {l: list(ws[:cap]) for l, ws in by_l.items()} for c, by_l in raw_synsets.items()}


def equalize_synsets_top(
    raw_synsets: dict[str, dict[str, list[Word]]],
) -> tuple[dict[str, dict[str, list[Word]]], dict[str, int]]:
    """For each concept c, cap EVERY language at M_c = min(|C_l| for all active languages)."""
    eq: dict[str, dict[str, list[Word]]] = {}
    m_map: dict[str, int] = {}
    for c, by_l in raw_synsets.items():
        m_c = min(len(ws) for ws in by_l.values())
        m_map[c] = m_c
        eq[c] = {l: list(ws[:m_c]) for l, ws in by_l.items()}
    return eq, m_map


def equalize_synsets_random(
    raw_synsets: dict[str, dict[str, list[Word]]],
    rng: random.Random,
) -> tuple[dict[str, dict[str, list[Word]]], dict[str, int]]:
    eq: dict[str, dict[str, list[Word]]] = {}
    m_map: dict[str, int] = {}
    for c, by_l in raw_synsets.items():
        m_c = min(len(ws) for ws in by_l.values())
        m_map[c] = m_c
        eq[c] = {}
        for l, ws in by_l.items():
            if m_c == 0:
                eq[c][l] = []
            elif len(ws) <= m_c:
                eq[c][l] = list(ws)
            else:
                eq[c][l] = rng.sample(ws, m_c)
    return eq, m_map


def run_battery_fast(
    raw_anchors: list[tuple[str, str]],
    synsets: dict[str, dict[str, list[Word]]],
    sign_table: dict,
    n_perm: int = 5000,
    seed: int = 20261123,
    beta: float = 6.0,
) -> dict:
    """Bit-for-bit exact equivalent of aj.run_battery with per-(word, concept, lang) memoization."""
    parsed = [(tuple(a.keys(aj._normalize_doublet(w), sign_table)), c) for w, c in raw_anchors]
    first_c = next(iter(synsets))
    langs = tuple(
        l for l in ("semitic", "greek", "sumerian", "anatolian", "hurrian", "egyptian")
        if l in synsets[first_c]
    )
    rng = random.Random(seed)
    perms: list[dict[str, str]] = []
    for _ in range(n_perm):
        shuf = list(aj.CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(aj.CONSONANT_SERIES, shuf)))

    res: dict[str, dict] = {}
    for lang in langs:
        cache: dict[tuple[Word, str], float] = {}

        def _score_one(w: Word, concept: str) -> float:
            key = (w, concept)
            v = cache.get(key)
            if v is None:
                v = aj._score_one_anchor(w, synsets[concept][lang], beta=beta)
                cache[key] = v
            return v

        obs = sum(_score_one(w, c) for w, c in parsed)
        nulls: list[float] = []
        for pm in perms:
            tot = 0.0
            for w, c in parsed:
                pw = tuple((pm.get(ch, ch), v) for ch, v in w)
                tot += _score_one(pw, c)
            nulls.append(tot)

        mu = sum(nulls) / len(nulls)
        sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / len(nulls))
        z = (obs - mu) / sd if sd > 0 else 0.0
        ge = sum(1 for x in nulls if x >= obs - 1e-12)
        p = (ge + 1) / (n_perm + 1)
        c_res = aj.exact_concept_shuffle(parsed, synsets, lang, beta=beta, n_mc=max(n_perm, 10000), seed=seed)

        # Also record per-anchor LL for transparency
        per_anchor = []
        for (raw_w, raw_c), (pw, pc) in zip(raw_anchors, parsed):
            cands = synsets[pc][lang]
            best_d = min((ad.cv_distance(pw, cand) for cand in cands), default=1.0)
            per_anchor.append({
                "word": raw_w,
                "concept": raw_c,
                "ll": round(_score_one(pw, pc), 4),
                "best_dist": round(best_d, 3),
                "n_cands": len(cands),
            })

        res[lang] = {
            "ll": round(obs, 4),
            "null_mean": round(mu, 4),
            "null_sd": round(sd, 4),
            "z_perm": round(z, 3),
            "p_perm": round(p, 5),
            **c_res,
            "per_anchor": per_anchor,
        }
    ranked = sorted(res.items(), key=lambda kv: -kv[1]["ll"])
    return {
        "n_anchors": len(raw_anchors),
        "winner": ranked[0][0],
        "runner_up": ranked[1][0],
        "delta_ll": round(ranked[0][1]["ll"] - ranked[1][1]["ll"], 4),
        "languages": res,
    }


def inspect_deficit_matches(
    raw_synsets: dict[str, dict[str, list[Word]]],
    raw_meta: dict[str, dict[str, list[dict]]],
    sign_table: dict,
    cap: int = 40,
) -> dict:
    kiro = tuple(a.keys("KI-RO", sign_table))
    opero = tuple(a.keys("O-PE-RO", sign_table))
    out: dict = {}
    for lang in ("semitic", "greek", "sumerian"):
        ws = raw_synsets["DEFICIT"][lang]
        ms = raw_meta["DEFICIT"][lang]
        capped_entries = []
        for idx, (w, m) in enumerate(zip(ws[:cap], ms[:cap])):
            d_kiro = round(ad.cv_distance(kiro, w), 3)
            d_opero = round(ad.cv_distance(opero, w), 3)
            capped_entries.append({
                "rank": idx + 1,
                "headword": m["headword"],
                "cv": m["cv_keys"][0],
                "meaning": m["meaning"],
                "source": m["source"],
                "dist_kiro": d_kiro,
                "dist_opero": d_opero,
            })
        # Also find closest match in full uncapped synset
        best_kiro_all = min(
            ((round(ad.cv_distance(kiro, w), 3), idx + 1, m["headword"], m["cv_keys"][0], m["meaning"])
             for idx, (w, m) in enumerate(zip(ws, ms))),
            default=None,
        )
        best_opero_all = min(
            ((round(ad.cv_distance(opero, w), 3), idx + 1, m["headword"], m["cv_keys"][0], m["meaning"])
             for idx, (w, m) in enumerate(zip(ws, ms))),
            default=None,
        )
        out[lang] = {
            "raw_count": len(ws),
            "capped_count": len(capped_entries),
            "best_kiro_uncapped": best_kiro_all,
            "best_opero_uncapped": best_opero_all,
            "capped_headwords": capped_entries,
        }
    return out


def run_exp1(
    tables: r.Tables,
    signs: set,
    sign_table: dict,
    n_perm: int = 5000,
) -> tuple[dict, dict[str, dict[str, dict[str, list[Word]]]], dict[str, dict[str, dict[str, int]]]]:
    print("[Exp 1] Running DEFICIT regex audit (Tests J & K)...", flush=True)
    raw_by_regex: dict[str, dict[str, dict[str, list[Word]]]] = {}
    counts_by_regex: dict[str, dict[str, dict[str, int]]] = {}
    results: dict = {"n_perm": n_perm, "cap": 40, "regexes": DEFICIT_REGEXES, "runs": {}}

    k_sets = {
        "LB_ACCOUNTING_PAIR": fk.LB_ACCOUNTING_PAIR,
        "LA_ACCOUNTING_PAIR": fk.LA_ACCOUNTING_PAIR,
        "LA_ACCOUNTING_TRIAD": fk.LA_ACCOUNTING_TRIAD,
    }
    j_sets = {
        "LB_ANCHORS": aj.LB_ANCHORS,
        "LB_ANCHORS_EXT9": aj.LB_ANCHORS_EXT9,
        "LA_ANCHORS": aj.LA_ANCHORS,
        "LA_DEDUP_7": aj.LA_DEDUP_7,
        "LA_DEDUP_9": aj.LA_DEDUP_9,
        "LA_DEDUP_12": aj.LA_DEDUP_12,
    }

    for rname, rpat in DEFICIT_REGEXES.items():
        t0 = time.time()
        pats = build_patterns(rpat)
        raw_syn, cnt, meta = extract_auto_synsets_with_meta(tables, signs, pats)
        raw_by_regex[rname] = raw_syn
        counts_by_regex[rname] = cnt
        syn40 = cap_synsets(raw_syn, 40)

        deficit_audit = inspect_deficit_matches(raw_syn, meta, sign_table, cap=40)
        k_res = {
            name: run_battery_fast(anchors, syn40, sign_table, n_perm=n_perm, seed=20261124)
            for name, anchors in k_sets.items()
        }
        j_res = {
            name: run_battery_fast(anchors, syn40, sign_table, n_perm=n_perm, seed=20261123)
            for name, anchors in j_sets.items()
        }
        results["runs"][rname] = {
            "synset_raw_counts": cnt,
            "deficit_headwords": deficit_audit,
            "test_k": k_res,
            "test_j": j_res,
        }
        print(
            f"  {rname} done in {time.time() - t0:.1f}s | "
            f"DEFICIT raw counts={cnt['DEFICIT']} | "
            f"K(LA_PAIR)={k_res['LA_ACCOUNTING_PAIR']['winner']} dLL={k_res['LA_ACCOUNTING_PAIR']['delta_ll']:+.3f} "
            f"p={k_res['LA_ACCOUNTING_PAIR']['languages'][k_res['LA_ACCOUNTING_PAIR']['winner']]['p_perm']:.4f}",
            flush=True,
        )
    return results, raw_by_regex, counts_by_regex


def run_exp2(
    raw_by_regex: dict[str, dict[str, dict[str, list[Word]]]],
    sign_table: dict,
    n_perm: int = 5000,
    n_rand_draws: int = 20,
    n_perm_rand: int = 1000,
) -> dict:
    print("[Exp 2] Running Synset-Size Equalization & Cap Audit...", flush=True)
    eval_sets = {
        "LB_ANCHORS": aj.LB_ANCHORS,
        "LB_ANCHORS_EXT9": aj.LB_ANCHORS_EXT9,
        "LA_DEDUP_7": aj.LA_DEDUP_7,
        "LA_DEDUP_9": aj.LA_DEDUP_9,
        "LA_DEDUP_12": aj.LA_DEDUP_12,
    }
    out: dict = {
        "n_perm": n_perm,
        "n_rand_draws": n_rand_draws,
        "n_perm_rand": n_perm_rand,
        "runs": {},
    }

    for rname in ("R0_kaphtor", "R2_accounting_fair"):
        t0 = time.time()
        raw_syn = raw_by_regex[rname]
        syn_cap40 = cap_synsets(raw_syn, 40)
        syn_cap0 = cap_synsets(raw_syn, None)
        syn_eq_top, m_map = equalize_synsets_top(raw_syn)

        reg_out: dict = {
            "equalized_M_c": m_map,
            "cap_40": {},
            "cap_0_uncapped": {},
            "equalized_min_cap_top": {},
            "equalized_min_cap_rand20": {},
        }

        for sname, anchors in eval_sets.items():
            reg_out["cap_40"][sname] = run_battery_fast(anchors, syn_cap40, sign_table, n_perm=n_perm, seed=20261123)
            reg_out["cap_0_uncapped"][sname] = run_battery_fast(anchors, syn_cap0, sign_table, n_perm=n_perm, seed=20261123)
            reg_out["equalized_min_cap_top"][sname] = run_battery_fast(anchors, syn_eq_top, sign_table, n_perm=n_perm, seed=20261123)

        # 20 random equal-size draws (same 20 draws shared across all anchor sets for fairness)
        draw_rng = random.Random(20261203)
        draw_synsets = [equalize_synsets_random(raw_syn, draw_rng)[0] for _ in range(n_rand_draws)]
        for sname, anchors in eval_sets.items():
            draws_res = [
                run_battery_fast(anchors, ds, sign_table, n_perm=n_perm_rand, seed=20261123 + i)
                for i, ds in enumerate(draw_synsets)
            ]
            langs = list(draws_res[0]["languages"].keys())
            winner_counts: dict[str, int] = {l: 0 for l in langs}
            for dr in draws_res:
                winner_counts[dr["winner"]] += 1

            agg_langs: dict[str, dict] = {}
            for l in langs:
                lls = [dr["languages"][l]["ll"] for dr in draws_res]
                zps = [dr["languages"][l]["z_perm"] for dr in draws_res]
                pps = [dr["languages"][l]["p_perm"] for dr in draws_res]
                pcs = [dr["languages"][l]["p_concept"] for dr in draws_res if dr["languages"][l]["p_concept"] is not None]
                zcs = [dr["languages"][l]["z_concept"] for dr in draws_res if dr["languages"][l]["z_concept"] is not None]
                agg_langs[l] = {
                    "ll_mean": round(statistics.mean(lls), 4),
                    "ll_sd": round(statistics.stdev(lls), 4) if len(lls) > 1 else 0.0,
                    "z_perm_mean": round(statistics.mean(zps), 3),
                    "p_perm_mean": round(statistics.mean(pps), 5),
                    "p_perm_median": round(statistics.median(pps), 5),
                    "p_perm_le_005_frac": round(sum(1 for x in pps if x <= 0.05) / len(pps), 3),
                    "z_concept_mean": round(statistics.mean(zcs), 3) if zcs else None,
                    "p_concept_mean": round(statistics.mean(pcs), 5) if pcs else None,
                    "p_concept_median": round(statistics.median(pcs), 5) if pcs else None,
                    "p_concept_le_005_frac": round(sum(1 for x in pcs if x <= 0.05) / len(pcs), 3) if pcs else None,
                }
            dlls = [dr["delta_ll"] for dr in draws_res]
            sem_minus_grk = [dr["languages"]["semitic"]["ll"] - dr["languages"]["greek"]["ll"] for dr in draws_res]
            reg_out["equalized_min_cap_rand20"][sname] = {
                "n_anchors": len(anchors),
                "winner_counts": winner_counts,
                "modal_winner": max(winner_counts, key=lambda k: winner_counts[k]),
                "delta_ll_mean": round(statistics.mean(dlls), 4),
                "delta_ll_sd": round(statistics.stdev(dlls), 4) if len(dlls) > 1 else 0.0,
                "ll_semitic_minus_greek_mean": round(statistics.mean(sem_minus_grk), 4),
                "ll_semitic_minus_greek_sd": round(statistics.stdev(sem_minus_grk), 4) if len(sem_minus_grk) > 1 else 0.0,
                "languages": agg_langs,
            }
        out["runs"][rname] = reg_out
        print(f"  Exp 2 {rname} done in {time.time() - t0:.1f}s | M_c={m_map}", flush=True)
    return out


def run_exp3(
    raw_by_regex: dict[str, dict[str, dict[str, list[Word]]]],
    sign_table: dict,
    n_perm: int = 5000,
) -> dict:
    print("[Exp 3] Running Strict Anchor Hygiene & Wanderwort Stratification...", flush=True)
    tiers = {
        "LB_ANCHORS": aj.LB_ANCHORS,
        "LB_ANCHORS_EXT9": aj.LB_ANCHORS_EXT9,
        "CLEAN_STRICT_7": CLEAN_STRICT_7,
        "CLEAN_STRICT_10_PA3": CLEAN_STRICT_10_PA3,
        "NON_WANDERWORT_4": NON_WANDERWORT_4,
        "NON_WANDERWORT_7_PA3": NON_WANDERWORT_7_PA3,
    }
    out: dict = {"n_perm": n_perm, "tiers": {k: v for k, v in tiers.items()}, "runs": {}}
    for rname in ("R0_kaphtor", "R1_strict", "R2_accounting_fair"):
        t0 = time.time()
        raw_syn = raw_by_regex[rname]
        syn40 = cap_synsets(raw_syn, 40)
        syn_eq, m_map = equalize_synsets_top(raw_syn)
        out["runs"][rname] = {
            "equalized_M_c": m_map,
            "cap_40": {
                tname: run_battery_fast(anchors, syn40, sign_table, n_perm=n_perm, seed=20261123)
                for tname, anchors in tiers.items()
            },
            "equalized_min_cap_top": {
                tname: run_battery_fast(anchors, syn_eq, sign_table, n_perm=n_perm, seed=20261123)
                for tname, anchors in tiers.items()
            },
        }
        print(f"  Exp 3 {rname} done in {time.time() - t0:.1f}s", flush=True)
    return out


def run_exp4(
    raw_by_regex: dict[str, dict[str, dict[str, list[Word]]]],
    sign_table: dict,
    n_perm: int = 5000,
) -> dict:
    print("[Exp 4] Running Trade-Loan Contamination Negative Control on Linear B Greek...", flush=True)
    sets = {
        "LB_ANCHORS_CLEAN": aj.LB_ANCHORS,
        "LB_PLUS_2_LOANS": LB_PLUS_2_LOANS,
        "LB_PLUS_3_LOANS_JAR": LB_PLUS_3_LOANS_JAR,
        "LB_PLUS_3_LOANS_BOWL": LB_PLUS_3_LOANS_BOWL,
    }
    out: dict = {"n_perm": n_perm, "cap": 40, "sets": sets, "runs": {}}
    for rname in ("R0_kaphtor", "R2_accounting_fair"):
        syn40 = cap_synsets(raw_by_regex[rname], 40)
        out["runs"][rname] = {
            sname: run_battery_fast(anchors, syn40, sign_table, n_perm=n_perm, seed=20261123)
            for sname, anchors in sets.items()
        }
        for sname, res in out["runs"][rname].items():
            w = res["winner"]
            wl = res["languages"][w]
            print(
                f"  [{rname}] {sname:<22} winner={w:<8} dLL={res['delta_ll']:+.3f} "
                f"p_perm={wl['p_perm']:.5f} p_concept={wl['p_concept']}",
                flush=True,
            )
    return out


def run_test_d_custom(
    anchors: list[tuple[str, str]],
    synsets_def: dict,
    tables: r.Tables,
    sign_table: dict,
    signs: set,
    n_perm: int = 5000,
    seed: int = 20261122,
    beta: float = 6.0,
) -> dict:
    """Exact replica of anchors_d.run_battery using a custom SYNSETS dict."""
    orig_synsets = ad.SYNSETS
    try:
        ad.SYNSETS = synsets_def
        res = ad.run_battery(anchors, tables, sign_table, signs, n_perm=n_perm, seed=seed, beta=beta)
    finally:
        ad.SYNSETS = orig_synsets

    langs = list(res["languages"].keys())
    ranked_ll = sorted(langs, key=lambda l: -res["languages"][l]["ll"])
    ranked_z = sorted(langs, key=lambda l: -res["languages"][l]["z_perm"])
    res["n_anchors"] = len(anchors)
    res["winner_by_z"] = ranked_z[0]
    res["winner_by_ll"] = ranked_ll[0]
    res["runner_up_by_ll"] = ranked_ll[1]
    res["delta_ll"] = round(res["languages"][ranked_ll[0]]["ll"] - res["languages"][ranked_ll[1]]["ll"], 4)
    res["delta_z"] = round(res["languages"][ranked_z[0]]["z_perm"] - res["languages"][ranked_z[1]]["z_perm"], 3)
    return res


def run_exp5(tables: r.Tables, sign_table: dict, signs: set, n_perm: int = 5000) -> dict:
    print("[Exp 5] Running Test D Hand-Curated Synsets Audit...", flush=True)
    syn_d0 = copy.deepcopy(ad.SYNSETS)
    syn_d1 = copy.deepcopy(ad.SYNSETS)
    # Replace ("kilu", ("k", "i", "l", "u"), ...) with attested Akkadian kalû ("k", "a", "l", "u")
    syn_d1["DEFICIT"]["semitic"][0] = ("kalu", ("k", "a", "l", "u"), "Akk. kalû 'withhold'")

    # Inspect exact CV renderings and distances of KI-RO to kilu vs kalu
    kiro = a.keys("KI-RO", sign_table)
    spelled_d0 = ad.spell_synsets(tables, signs)
    orig = ad.SYNSETS
    try:
        ad.SYNSETS = syn_d1
        spelled_d1 = ad.spell_synsets(tables, signs)
    finally:
        ad.SYNSETS = orig

    kilu_forms = spelled_d0["DEFICIT"]["semitic"][0][1]
    kalu_forms = spelled_d1["DEFICIT"]["semitic"][0][1]
    kilu_audit = {
        "kiro_keys": [list(k) for k in kiro],
        "kilu_original_entry": list(syn_d0["DEFICIT"]["semitic"][0]),
        "kilu_spelled_forms": [[list(k) for k in f] for f in kilu_forms],
        "kilu_dist_to_kiro": round(min(ad.cv_distance(kiro, f) for f in kilu_forms), 4),
        "kalu_fixed_entry": list(syn_d1["DEFICIT"]["semitic"][0]),
        "kalu_spelled_forms": [[list(k) for k in f] for f in kalu_forms],
        "kalu_dist_to_kiro": round(min(ad.cv_distance(kiro, f) for f in kalu_forms), 4),
    }

    ablations = {
        "D0_verbatim": (syn_d0, ad.LINEAR_B_ANCHORS, ad.LINEAR_A_ANCHORS_STRICT),
        "D1_fix_kilu_to_kalu": (syn_d1, ad.LINEAR_B_ANCHORS, ad.LINEAR_A_ANCHORS_STRICT),
        "D2_drop_akanu_para": (syn_d0, ad.LINEAR_B_ANCHORS, D_STRICT_6),
        "D3_non_wanderwort": (syn_d0, ad.LINEAR_B_ANCHORS, D_NON_WANDERWORT_3),
        "D4_clean_combined_6": (syn_d1, ad.LINEAR_B_ANCHORS, D_STRICT_6),
        "D4_clean_combined_3": (syn_d1, ad.LINEAR_B_ANCHORS, D_NON_WANDERWORT_3),
    }

    runs: dict = {}
    # Compute Linear B once for syn_d0 and once for syn_d1 (identical across anchor-subset ablations)
    lb_d0 = run_test_d_custom(ad.LINEAR_B_ANCHORS, syn_d0, tables, sign_table, signs, n_perm=n_perm)
    lb_d1 = run_test_d_custom(ad.LINEAR_B_ANCHORS, syn_d1, tables, sign_table, signs, n_perm=n_perm)

    for name, (sdef, _lb_anc, la_anc) in ablations.items():
        lb_res = lb_d0 if sdef is syn_d0 else lb_d1
        la_res = run_test_d_custom(la_anc, sdef, tables, sign_table, signs, n_perm=n_perm)
        runs[name] = {
            "linear_b_anchors": _lb_anc,
            "linear_a_anchors": la_anc,
            "linear_b": lb_res,
            "linear_a": la_res,
        }
        w_ll = la_res["winner_by_ll"]
        w_z = la_res["winner_by_z"]
        print(
            f"  {name:<22} | LB: win_ll={lb_res['winner_by_ll']} dLL={lb_res['delta_ll']:+.3f} p={lb_res['languages']['greek']['p_perm']:.5f} "
            f"| LA: win_ll={w_ll} win_z={w_z} dLL={la_res['delta_ll']:+.3f} "
            f"sem_p={la_res['languages']['semitic']['p_perm']:.5f}",
            flush=True,
        )
    return {"n_perm": n_perm, "seed": 20261122, "kilu_audit": kilu_audit, "runs": runs}


def main() -> int:
    t_start = time.time()
    tables = r.load_tables()
    signs = lid.sign_keys()
    sign_table = a.load_signs()
    signs_d = {k for k in sign_table.values() if isinstance(k, tuple)}

    # Quick sanity check that run_battery_fast matches aj.run_battery bit-for-bit
    syn_check, _ = aj.extract_auto_synsets(tables, signs, max_per_concept=40)
    b_orig = aj.run_battery(aj.LB_ANCHORS, syn_check, sign_table, n_perm=100, seed=20261123)
    b_fast = run_battery_fast(aj.LB_ANCHORS, syn_check, sign_table, n_perm=100, seed=20261123)
    for l in b_orig["languages"]:
        assert b_orig["languages"][l]["ll"] == b_fast["languages"][l]["ll"], f"LL mismatch on {l}"
        assert b_orig["languages"][l]["z_perm"] == b_fast["languages"][l]["z_perm"], f"Z mismatch on {l}"
        assert b_orig["languages"][l]["p_perm"] == b_fast["languages"][l]["p_perm"], f"p mismatch on {l}"
    print("[Sanity Check] run_battery_fast matches aj.run_battery bit-for-bit.", flush=True)

    exp1, raw_by_regex, _ = run_exp1(tables, signs, sign_table, n_perm=5000)
    exp2 = run_exp2(raw_by_regex, sign_table, n_perm=5000, n_rand_draws=20, n_perm_rand=1000)
    exp3 = run_exp3(raw_by_regex, sign_table, n_perm=5000)
    exp4 = run_exp4(raw_by_regex, sign_table, n_perm=5000)
    exp5 = run_exp5(tables, sign_table, signs_d, n_perm=5000)

    payload = {
        "metadata": {
            "kaphtor_kernel_dir": str(KERNEL_DIR),
            "elapsed_seconds": round(time.time() - t_start, 2),
        },
        "exp1_deficit_regex_audit": exp1,
        "exp2_synset_equalization_cap_audit": exp2,
        "exp3_anchor_hygiene_wanderwort": exp3,
        "exp4_trade_loan_contamination": exp4,
        "exp5_test_d_hand_curated_audit": exp5,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nWrote {OUT_JSON} in {time.time() - t_start:.1f}s.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
