"""Branch 3 Kaphtor Audit — Test I (Bound-Affix Morphology & Prefix/Suffix Polarity).

Audits vendored Kaphtor v1.3.2 `morphology_i.py` across five parts, always reporting
BOTH Linear B (Mycenaean Greek positive control) AND Linear A side-by-side:

  1. Step B1 — 10-Seed Verbatim Baseline (`omission` vs `plene`, seeds 20261123..20261132,
     n_perm=1000) on Linear B and Linear A (`corpus.json`, 505 strict-LB types).
  2. Audit 1 — Issue #373 Trap #1 (Edge-Intact Filtering on Linear A from
     `data/pinned/kaphtor_sigla_db.json` vs raw `sigla_db.json` vs raw `corpus.json`;
     5 seeds 20261123..20261127, n_perm=2000, `omission` & `plene`).
  3. Audit 2 — Component Decomposition (`joint_cv` vs `cv_only` vs `cons_only`,
     n_perm=3000, seed 20261123) on Linear B, raw Linear A, and edge-intact Linear A.
  4. Audit 3 — Register, Site & Exact Pair Autopsy (`omission` & `plene`, n_perm=2000):
     top prefix/suffix CV signs + concrete word pairs driving Semitic's LL advantage,
     plus `votive` vs `admin`, `HT` vs `non-HT`, and dropping libation-formula words.
  5. Audit 4 — Training Cap Sensitivity (`_cap_types` in {500, 1000, 2500, None/uncapped},
     `omission`, seed 20261123, n_perm=2000) on Linear B and Linear A.

Outputs:
  - reports/branch3_audit_i.json
  - reports/branch3_audit_i.md
"""
from __future__ import annotations

import collections
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "branch3_kaphtor_audit" / "vendor_kaphtor"
KDIR = VENDOR / "models" / "language-id-kernel"
sys.path.insert(0, str(KDIR))
sys.path.insert(0, str(KDIR / "render"))
sys.path.insert(0, str(VENDOR / "tools" / "core"))

import c_align as a            # noqa: E402
import c_render as r           # noqa: E402
import kaphtor_kernel as kk    # noqa: E402
import lid                     # noqa: E402
import morphology_i as mi      # noqa: E402
import pilot                   # noqa: E402

SIGLA_DB_PATH = ROOT / "data" / "pinned" / "kaphtor_sigla_db.json"
OUT_JSON = ROOT / "reports" / "branch3_audit_i.json"
OUT_MD = ROOT / "reports" / "branch3_audit_i.md"

VOTIVE_SERIES = ("Za", "Zb", "Zc", "Zf", "Zg")
LIBATION_WORDS_RAW = (
    "SA-SA-RA-ME",
    "A-SA-SA-RA-ME",
    "JA-SA-SA-RA-ME",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
    "SI-RU-TE",
    "A-TA-I-*301-WA-JA",
)


def fmt_key(k: tuple[str, str]) -> str:
    return (k[0] + k[1]).upper()


def fmt_word(w: tuple[tuple[str, str], ...]) -> str:
    return "-".join(fmt_key(k) for k in w)


def cap_types_flex(words: list[tuple], max_types: int | None = 2500, seed: int = 20261123) -> list[tuple]:
    types = sorted(set(words))
    if max_types is None or len(types) <= max_types:
        return types
    return random.Random(seed).sample(types, max_types)


def build_models(
    fam_train: dict[str, list[tuple]],
    alphabet: list[tuple[str, str]],
    seed: int = 20261123,
    max_types: int | None = 2500,
) -> tuple[dict[str, mi.BoundAffixModel], dict[str, dict]]:
    models: dict[str, mi.BoundAffixModel] = {}
    meta: dict[str, dict] = {}
    for fam, words in sorted(fam_train.items()):
        capped = cap_types_flex(words, max_types=max_types, seed=seed)
        feats = mi.extract_bound_affixes(capped)
        m = mi.BoundAffixModel(feats, alphabet)
        models[fam] = m
        meta[fam] = {
            "total_distinct_types": len(set(words)),
            "used_types": len(capped),
            "train_n_pre": m.train_n_pre,
            "train_n_suf": m.train_n_suf,
            "train_p_pre": round(m.p_pre, 4),
        }
    return models, meta


def load_sigla_corpora(
    sign_table: dict,
    valid_signs: set,
) -> dict:
    """Load both raw (unscreened edges) and strict edge-intact corpora from kaphtor_sigla_db.json."""
    raw_db = json.loads(SIGLA_DB_PATH.read_text(encoding="utf-8"))
    documents = raw_db["documents"]

    raw_docs: list[tuple[str, str, list[tuple]]] = []      # (doc_id, site, words)
    intact_docs: list[tuple[str, str, list[tuple]]] = []

    stats = {
        "total_docs": len(documents),
        "total_words_in_db": 0,
        "raw_kept_tokens": 0,
        "intact_kept_tokens": 0,
        "dropped_for_internal_reading_or_erased": 0,
        "dropped_for_damaged_neighbor": 0,
    }

    for doc_id, doc in sorted(documents.items()):
        site = doc.get("site") or ""
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        doc_raw: list[tuple] = []
        doc_intact: list[tuple] = []

        for w in doc.get("words", []):
            stats["total_words_in_db"] += 1
            txt = w.get("text", "")
            wk = a.keys(txt, sign_table)
            is_valid_strict_lb = lid.valid(wk, valid_signs)
            if is_valid_strict_lb:
                doc_raw.append(wk)
                stats["raw_kept_tokens"] += 1

            wpos = w.get("positions", [])
            if not wpos:
                continue
            internal_ok = True
            for pnum in wpos:
                p = pos_map.get(pnum)
                if not p or p.get("read") is not True or p.get("certain") is False or p.get("erased"):
                    internal_ok = False
                    break
            if not internal_ok:
                if is_valid_strict_lb:
                    stats["dropped_for_internal_reading_or_erased"] += 1
                continue

            left_p = pos_map.get(min(wpos) - 1)
            right_p = pos_map.get(max(wpos) + 1)
            left_bad = left_p is not None and (left_p.get("read") is not True or bool(left_p.get("erased")))
            right_bad = right_p is not None and (right_p.get("read") is not True or bool(right_p.get("erased")))
            if left_bad or right_bad:
                if is_valid_strict_lb:
                    stats["dropped_for_damaged_neighbor"] += 1
                continue

            if is_valid_strict_lb:
                doc_intact.append(wk)
                stats["intact_kept_tokens"] += 1

        if doc_raw:
            raw_docs.append((doc_id, site, doc_raw))
        if doc_intact:
            intact_docs.append((doc_id, site, doc_intact))

    raw_words = [w for _, _, ws in raw_docs for w in ws]
    intact_words = [w for _, _, ws in intact_docs for w in ws]
    stats["raw_docs_with_words"] = len(raw_docs)
    stats["raw_distinct_types"] = len(set(raw_words))
    stats["intact_docs_with_words"] = len(intact_docs)
    stats["intact_distinct_types"] = len(set(intact_words))

    return {
        "raw_docs": raw_docs,
        "intact_docs": intact_docs,
        "raw_words": raw_words,
        "intact_words": intact_words,
        "stats": stats,
    }


def extract_bound_affixes_detailed(words: list[tuple]) -> dict:
    """Same exact algorithm as `morphology_i.extract_bound_affixes`, also recording concrete pairs."""
    types = sorted(set(w for w in words if len(w) >= 2))
    type_set = set(types)
    seen_pairs: set[tuple[tuple, tuple]] = set()
    pre_pairs: list[dict] = []
    suf_pairs: list[dict] = []

    for w in types:
        lw = len(w)
        for alen in (1, 2):
            if lw - alen < 2:
                continue
            stem_p = w[alen:]
            if stem_p in type_set:
                pair = (stem_p, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    pre_pairs.append({
                        "kind": f"containment_{alen}",
                        "w1": fmt_word(stem_p),
                        "w2": fmt_word(w),
                        "keys": [w[0]],
                    })
            stem_s = w[:-alen]
            if stem_s in type_set:
                pair = (stem_s, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    suf_pairs.append({
                        "kind": f"containment_{alen}",
                        "w1": fmt_word(stem_s),
                        "w2": fmt_word(w),
                        "keys": [w[-1]],
                    })

    by_tail3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    by_head3: dict[tuple, list[tuple]] = collections.defaultdict(list)
    for w in types:
        if len(w) >= 4:
            by_tail3[w[1:]].append(w)
            by_head3[w[:-1]].append(w)

    for grp in by_tail3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        pre_pairs.append({
                            "kind": "alternation_tail3",
                            "w1": fmt_word(grp[i]),
                            "w2": fmt_word(grp[j]),
                            "keys": [grp[i][0], grp[j][0]],
                        })

    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        suf_pairs.append({
                            "kind": "alternation_head3",
                            "w1": fmt_word(grp[i]),
                            "w2": fmt_word(grp[j]),
                            "keys": [grp[i][-1], grp[j][-1]],
                        })

    return {
        "n_types": len(types),
        "n_pre": len(pre_pairs),
        "n_suf": len(suf_pairs),
        "pre_rate": round(len(pre_pairs) / (len(pre_pairs) + len(suf_pairs)), 4) if (pre_pairs or suf_pairs) else 0.0,
        "pre_pairs": pre_pairs,
        "suf_pairs": suf_pairs,
    }


def evaluate_decomposed(
    words: list[tuple],
    models: dict[str, mi.BoundAffixModel],
    n_perm: int = 3000,
    seed: int = 20261123,
    max_types: int = 2500,
) -> dict:
    """Compute discriminative margin M, Z_M, p_M separately for joint_cv, cv_only, cons_only, plus ll_pol."""
    capped = cap_types_flex(words, max_types=max_types, seed=seed)
    feats = mi.extract_bound_affixes(capped)
    rng = random.Random(seed)
    perms: list[dict[str, str]] = []
    for _ in range(n_perm):
        shuf = list(mi.CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(mi.CONSONANT_SERIES, shuf)))

    fams = list(models.keys())
    obs_pol: dict[str, float] = {}
    obs_cv: dict[str, float] = {}
    obs_joint: dict[str, float] = {}
    obs_cons: dict[str, float] = {}

    null_cv: dict[str, list[float]] = {}
    null_joint: dict[str, list[float]] = {}
    null_cons: dict[str, list[float]] = {}

    for fam, m in models.items():
        lp, lcv, lc = m.score_all(feats)
        obs_pol[fam] = lp
        obs_cv[fam] = lcv
        obs_joint[fam] = lp + lcv
        obs_cons[fam] = lc

        ncv = []
        njoint = []
        ncons = []
        for p in perms:
            _, p_cv, p_c = m.score_all(feats, p)
            ncv.append(p_cv)
            njoint.append(lp + p_cv)
            ncons.append(p_c)
        null_cv[fam] = ncv
        null_joint[fam] = njoint
        null_cons[fam] = ncons

    def summarize_channel(obs_map: dict[str, float], null_map: dict[str, list[float]] | None) -> dict:
        ranked = sorted(obs_map.items(), key=lambda kv: -kv[1])
        fam_out = {}
        for fam in fams:
            obs_m = obs_map[fam] - max(obs_map[r] for r in fams if r != fam)
            rec = {
                "ll": round(obs_map[fam], 3),
                "margin_obs": round(obs_m, 3),
            }
            if null_map is not None:
                null_m = [
                    null_map[fam][i] - max(null_map[r][i] for r in fams if r != fam)
                    for i in range(n_perm)
                ]
                mu_m = sum(null_m) / n_perm
                sd_m = math.sqrt(sum((x - mu_m) ** 2 for x in null_m) / n_perm)
                z_m = (obs_m - mu_m) / sd_m if sd_m > 0 else 0.0
                p_m = (sum(1 for x in null_m if x >= obs_m - 1e-12) + 1) / (n_perm + 1)

                # Also single-family permutation Z/p
                nf = null_map[fam]
                mu_f = sum(nf) / n_perm
                sd_f = math.sqrt(sum((x - mu_f) ** 2 for x in nf) / n_perm)
                z_f = (obs_map[fam] - mu_f) / sd_f if sd_f > 0 else 0.0
                p_f = (sum(1 for x in nf if x >= obs_map[fam] - 1e-12) + 1) / (n_perm + 1)

                rec.update({
                    "z_margin_perm": round(z_m, 3),
                    "p_margin_perm": round(p_m, 5),
                    "z_single_perm": round(z_f, 3),
                    "p_single_perm": round(p_f, 5),
                })
            fam_out[fam] = rec
        return {
            "winner": ranked[0][0],
            "runner_up": ranked[1][0],
            "delta_ll": round(ranked[0][1] - ranked[1][1], 3),
            "families": fam_out,
        }

    return {
        "n_types": len(capped),
        "n_pre": feats["n_pre"],
        "n_suf": feats["n_suf"],
        "n_pre_cv": feats["n_pre_cv"],
        "n_suf_cv": feats["n_suf_cv"],
        "n_pre_c": feats["n_pre_c"],
        "n_suf_c": feats["n_suf_c"],
        "observed_pre_rate": round(feats["pre_rate"], 4),
        "pol_only": summarize_channel(obs_pol, None),
        "joint_cv": summarize_channel(obs_joint, null_joint),
        "cv_only": summarize_channel(obs_cv, null_cv),
        "cons_only": summarize_channel(obs_cons, null_cons),
    }


def summarize_seed_runs(runs: list[dict], target_fam: str) -> dict:
    ms = [x["target_M"] for x in runs]
    zms = [x["target_Z_M"] for x in runs]
    pms = [x["target_p_M"] for x in runs]
    pcvs = [x["target_p_cv"] for x in runs]
    winners = dict(collections.Counter(x["winner"] for x in runs))
    return {
        "n_seeds": len(runs),
        "target_family": target_fam,
        "wins": sum(1 for x in runs if x["winner"] == target_fam),
        "winner_counts": winners,
        "mean_M": round(statistics.mean(ms), 3),
        "median_M": round(statistics.median(ms), 3),
        "min_M": round(min(ms), 3),
        "max_M": round(max(ms), 3),
        "mean_Z_M": round(statistics.mean(zms), 3),
        "median_Z_M": round(statistics.median(zms), 3),
        "mean_p_M": round(statistics.mean(pms), 5),
        "median_p_M": round(statistics.median(pms), 5),
        "pass_p_M_le_005": sum(1 for p in pms if p <= 0.05),
        "pass_p_cv_le_005": sum(1 for p in pcvs if p <= 0.05),
        "runs": runs,
    }


def run_seed_sweep(
    words: list[tuple],
    target_fam: str,
    fam_train: dict[str, list[tuple]],
    alphabet: list[tuple[str, str]],
    seeds: list[int],
    n_perm: int,
    models_by_seed: dict[int, dict[str, mi.BoundAffixModel]],
) -> dict:
    runs = []
    for s in seeds:
        models = models_by_seed[s]
        res = mi.evaluate_corpus(words, models, n_perm=n_perm, seed=s)
        tf = res["families"][target_fam]
        runs.append({
            "seed": s,
            "n_types": res["n_types"],
            "n_pre": res["n_pre"],
            "n_suf": res["n_suf"],
            "pre_rate": res["observed_pre_rate"],
            "winner": res["winner_joint_cv"],
            "target_M": tf["margin_obs"],
            "target_Z_M": tf["z_margin_perm"],
            "target_p_M": tf["p_margin_perm"],
            "target_Z_cv": tf["z_cv_perm"],
            "target_p_cv": tf["p_cv_perm"],
            "target_Z_c": tf["z_c_perm"],
            "target_p_c": tf["p_c_perm"],
        })
    return summarize_seed_runs(runs, target_fam)


def pair_autopsy(
    words: list[tuple],
    models: dict[str, mi.BoundAffixModel],
    top_k: int = 12,
) -> dict:
    """Identify top prefix & suffix CV signs and concrete Linear A word pairs driving Semitic's LL advantage."""
    detailed = extract_bound_affixes_detailed(words)
    feats = mi.extract_bound_affixes(words)
    sem = models["semitic"]

    # Determine overall runner-up family on ll_joint_cv
    scores = {}
    for fam, m in models.items():
        lp, lcv, _ = m.score_all(feats)
        scores[fam] = lp + lcv
    non_sem = sorted(((f, sc) for f, sc in scores.items() if f != "semitic"), key=lambda kv: -kv[1])
    runner_fam = non_sem[0][0]
    runner = models[runner_fam]

    # Map each CV key -> concrete pairs
    pre_key_pairs: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for p in detailed["pre_pairs"]:
        for k in p["keys"]:
            pre_key_pairs[k].append(f"{p['w1']} ~ {p['w2']} ({p['kind']})")

    suf_key_pairs: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for p in detailed["suf_pairs"]:
        for k in p["keys"]:
            suf_key_pairs[k].append(f"{p['w1']} ~ {p['w2']} ({p['kind']})")

    def build_sign_table(counts: dict, sem_dist: dict, sem_floor: float, run_dist: dict, run_floor: float, pair_map: dict):
        rows = []
        for k, cnt in counts.items():
            p_s = sem_dist.get(k, sem_floor)
            p_r = run_dist.get(k, run_floor)
            ll_diff = cnt * (math.log(p_s) - math.log(p_r))
            rows.append({
                "sign": fmt_key(k),
                "is_pure_vowel": k[0] == "",
                "count": cnt,
                "semitic_prob": round(p_s, 5),
                "runner_prob": round(p_r, 5),
                "delta_ll_vs_runner": round(ll_diff, 3),
                "example_pairs": pair_map[k][:8],
            })
        rows.sort(key=lambda x: -x["delta_ll_vs_runner"])
        return rows

    pre_rows = build_sign_table(
        feats["pre_cv_counts"], sem.pre_cv_dist, sem.floor_pre_cv,
        runner.pre_cv_dist, runner.floor_pre_cv, pre_key_pairs,
    )
    suf_rows = build_sign_table(
        feats["suf_cv_counts"], sem.suf_cv_dist, sem.floor_suf_cv,
        runner.suf_cv_dist, runner.floor_suf_cv, suf_key_pairs,
    )

    pure_vowel_pre_delta = round(sum(x["delta_ll_vs_runner"] for x in pre_rows if x["is_pure_vowel"]), 3)
    pure_vowel_suf_delta = round(sum(x["delta_ll_vs_runner"] for x in suf_rows if x["is_pure_vowel"]), 3)
    total_pre_delta = round(sum(x["delta_ll_vs_runner"] for x in pre_rows), 3)
    total_suf_delta = round(sum(x["delta_ll_vs_runner"] for x in suf_rows), 3)

    return {
        "runner_up_family": runner_fam,
        "semitic_ll_pol": round(sem.score_all(feats)[0], 3),
        "runner_ll_pol": round(runner.score_all(feats)[0], 3),
        "delta_ll_pol_vs_runner": round(sem.score_all(feats)[0] - runner.score_all(feats)[0], 3),
        "total_pre_cv_delta_vs_runner": total_pre_delta,
        "pure_vowel_pre_cv_delta_vs_runner": pure_vowel_pre_delta,
        "total_suf_cv_delta_vs_runner": total_suf_delta,
        "pure_vowel_suf_cv_delta_vs_runner": pure_vowel_suf_delta,
        "top_prefix_signs": pre_rows[:top_k],
        "top_suffix_signs": suf_rows[:top_k],
        "bottom_prefix_signs": pre_rows[-5:],
        "bottom_suffix_signs": suf_rows[-5:],
    }


def write_markdown_report(out: dict) -> None:
    lines: list[str] = []
    lines.append("# Branch 3 Audit — Kaphtor Test I (Bound-Affix Morphology)")
    lines.append("")
    lines.append(f"Generated: `{out['timestamp']}` | Runtime: `{out['runtime_sec']:.1f}s`")
    lines.append("")
    lines.append("Every audit reports **Linear B (Mycenaean Greek positive control)** and **Linear A** side-by-side.")
    lines.append("")

    # --- Executive Summary ---
    b1_om_lb = out["part1_baseline_10seed"]["omission"]["linear_b"]
    b1_om_la = out["part1_baseline_10seed"]["omission"]["linear_a"]
    b1_pl_lb = out["part1_baseline_10seed"]["plene"]["linear_b"]
    b1_pl_la = out["part1_baseline_10seed"]["plene"]["linear_a"]

    a1_om_ei = out["part2_edge_intact"]["omission"]["linear_a_edge_intact"]
    a1_pl_ei = out["part2_edge_intact"]["plene"]["linear_a_edge_intact"]

    a2_om_lb = out["part3_decomposition"]["omission"]["linear_b"]
    a2_om_la = out["part3_decomposition"]["omission"]["linear_a_corpus"]
    a2_om_ei = out["part3_decomposition"]["omission"]["linear_a_edge_intact"]

    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"- **Step B1 (10-seed verbatim baseline, `n_perm=1000`):**")
    lines.append(f"  - **Linear B → Greek:** `omission` {b1_om_lb['wins']}/10 wins (`p_M <= 0.05`: {b1_om_lb['pass_p_M_le_005']}/10, mean `M={b1_om_lb['mean_M']:+.2f}`), `plene` {b1_pl_lb['wins']}/10 wins (`p_M <= 0.05`: {b1_pl_lb['pass_p_M_le_005']}/10, mean `M={b1_pl_lb['mean_M']:+.2f}`).")
    lines.append(f"  - **Linear A → Semitic (`corpus.json`, 505 types):** `omission` {b1_om_la['wins']}/10 wins (`p_M <= 0.05`: {b1_om_la['pass_p_M_le_005']}/10, `p_cv <= 0.05`: {b1_om_la['pass_p_cv_le_005']}/10, mean `M={b1_om_la['mean_M']:+.2f}`), `plene` {b1_pl_la['wins']}/10 wins (`p_M <= 0.05`: {b1_pl_la['pass_p_M_le_005']}/10, `p_cv <= 0.05`: {b1_pl_la['pass_p_cv_le_005']}/10, mean `M={b1_pl_la['mean_M']:+.2f}`).")
    lines.append(f"- **Audit 1 (Issue #373 Trap #1 — Edge-Intact `sigla_db.json`, 5 seeds, `n_perm=2000`):**")
    c_stats = out["part2_edge_intact"]["corpus_comparison"]
    lines.append(f"  - Edge-intact filtering reduces Linear A from `{c_stats['raw_corpus']['n_types']}` types (`n_pre={c_stats['raw_corpus']['n_pre']}`, `n_suf={c_stats['raw_corpus']['n_suf']}`) and raw `sigla_db` `{c_stats['raw_sigla_db']['n_types']}` types (`n_pre={c_stats['raw_sigla_db']['n_pre']}`, `n_suf={c_stats['raw_sigla_db']['n_suf']}`) down to `{c_stats['edge_intact_sigla_db']['n_types']}` types (`n_pre={c_stats['edge_intact_sigla_db']['n_pre']}`, `n_suf={c_stats['edge_intact_sigla_db']['n_suf']}`).")
    lines.append(f"  - On **edge-intact Linear A**, Semitic wins `{a1_om_ei['wins']}/5` in `omission` (`p_M <= 0.05`: `{a1_om_ei['pass_p_M_le_005']}/5`, mean `M={a1_om_ei['mean_M']:+.2f}`) and `{a1_pl_ei['wins']}/5` in `plene` (`p_M <= 0.05`: `{a1_pl_ei['pass_p_M_le_005']}/5`, mean `M={a1_pl_ei['mean_M']:+.2f}`).")
    lines.append(f"- **Audit 2 (Component Decomposition, `omission`, seed `20261123`, `n_perm=3000`):**")
    lines.append(f"  - **Linear B → Greek:** `joint_cv` win=`{a2_om_lb['joint_cv']['winner']}` (`M={a2_om_lb['joint_cv']['families']['greek']['margin_obs']:+.2f}`, `p_M={a2_om_lb['joint_cv']['families']['greek']['p_margin_perm']:.5f}`); `cv_only` win=`{a2_om_lb['cv_only']['winner']}` (`M={a2_om_lb['cv_only']['families']['greek']['margin_obs']:+.2f}`, `p_M={a2_om_lb['cv_only']['families']['greek']['p_margin_perm']:.5f}`); `cons_only` win=`{a2_om_lb['cons_only']['winner']}` (`M={a2_om_lb['cons_only']['families']['greek']['margin_obs']:+.2f}`, `p_M={a2_om_lb['cons_only']['families']['greek']['p_margin_perm']:.5f}`).")
    lines.append(f"  - **Linear A (raw `corpus.json`) → Semitic:** `joint_cv` win=`{a2_om_la['joint_cv']['winner']}` (`M={a2_om_la['joint_cv']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_la['joint_cv']['families']['semitic']['p_margin_perm']:.5f}`); `cv_only` win=`{a2_om_la['cv_only']['winner']}` (`M={a2_om_la['cv_only']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_la['cv_only']['families']['semitic']['p_margin_perm']:.5f}`); `cons_only` win=`{a2_om_la['cons_only']['winner']}` (`M={a2_om_la['cons_only']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_la['cons_only']['families']['semitic']['p_margin_perm']:.5f}`).")
    lines.append(f"  - **Linear A (edge-intact `sigla_db`) → Semitic:** `joint_cv` win=`{a2_om_ei['joint_cv']['winner']}` (`M={a2_om_ei['joint_cv']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_ei['joint_cv']['families']['semitic']['p_margin_perm']:.5f}`); `cv_only` win=`{a2_om_ei['cv_only']['winner']}` (`M={a2_om_ei['cv_only']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_ei['cv_only']['families']['semitic']['p_margin_perm']:.5f}`); `cons_only` win=`{a2_om_ei['cons_only']['winner']}` (`M={a2_om_ei['cons_only']['families']['semitic']['margin_obs']:+.2f}`, `p_M={a2_om_ei['cons_only']['families']['semitic']['p_margin_perm']:.5f}`).")
    lines.append("")

    # --- Part 1 ---
    lines.append("## 1. Step B1 — 10-Seed Verbatim Baseline (`seeds 20261123..20261132`, `n_perm=1000`)")
    lines.append("")
    lines.append("| Mode | Corpus | Target | Wins (/10) | Mean M | Median M | Mean Z_M | p_M <= 0.05 | p_cv <= 0.05 | Winners |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for key, label in (("linear_b", "Linear B (control)"), ("linear_a", "Linear A (corpus.json, 505)")):
            s = out["part1_baseline_10seed"][mode][key]
            lines.append(
                f"| `{mode}` | {label} | `{s['target_family']}` | {s['wins']}/10 | {s['mean_M']:+.2f} | {s['median_M']:+.2f} | {s['mean_Z_M']:+.2f} | {s['pass_p_M_le_005']}/10 | {s['pass_p_cv_le_005']}/10 | `{s['winner_counts']}` |"
            )
    lines.append("")

    # --- Part 2 ---
    lines.append("## 2. Audit 1 — Issue #373 Trap #1 (Edge-Intact Filtering on Linear A)")
    lines.append("")
    lines.append("### Corpus Survival Counts")
    lines.append("")
    lines.append("| Linear A Variant | Distinct Types | `n_pre` | `n_suf` | `pre_rate` |")
    lines.append("|---|---:|---:|---:|---:|")
    for k, label in (
        ("raw_corpus", "Raw `corpus.json`"),
        ("raw_sigla_db", "Raw `sigla_db.json` (unscreened edges)"),
        ("edge_intact_sigla_db", "Strict Edge-Intact `sigla_db.json`"),
    ):
        cs = c_stats[k]
        lines.append(f"| {label} | {cs['n_types']} | {cs['n_pre']} | {cs['n_suf']} | {cs['pre_rate']:.4f} |")
    lines.append("")
    smeta = out["part2_edge_intact"]["sigla_filter_stats"]
    lines.append(
        f"SigLA DB filtering breakdown: `{smeta['raw_kept_tokens']}` strict-LB tokens (`{smeta['raw_distinct_types']}` types) → "
        f"dropped `{smeta['dropped_for_internal_reading_or_erased']}` for unread/uncertain/erased internal sign, "
        f"dropped `{smeta['dropped_for_damaged_neighbor']}` for unread/erased immediate neighbor → "
        f"`{smeta['intact_kept_tokens']}` edge-intact tokens (`{smeta['intact_distinct_types']}` types)."
    )
    lines.append("")
    lines.append("### 5-Seed Evaluation (`seeds 20261123..20261127`, `n_perm=2000`)")
    lines.append("")
    lines.append("| Mode | Corpus | Target | Wins (/5) | Mean M | Median M | Mean p_M | p_M <= 0.05 | p_cv <= 0.05 |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|")
    for mode in ("omission", "plene"):
        for k, label in (
            ("linear_b", "Linear B (control)"),
            ("linear_a_corpus", "Linear A: raw `corpus.json`"),
            ("linear_a_raw_sigla", "Linear A: raw `sigla_db.json`"),
            ("linear_a_edge_intact", "Linear A: **edge-intact `sigla_db.json`**"),
        ):
            s = out["part2_edge_intact"][mode][k]
            lines.append(
                f"| `{mode}` | {label} | `{s['target_family']}` | {s['wins']}/5 | {s['mean_M']:+.2f} | {s['median_M']:+.2f} | {s['mean_p_M']:.5f} | {s['pass_p_M_le_005']}/5 | {s['pass_p_cv_le_005']}/5 |"
            )
    lines.append("")

    # --- Part 3 ---
    lines.append("## 3. Audit 2 — Component Decomposition (`joint_cv` vs `cv_only` vs `cons_only`, `seed=20261123`, `n_perm=3000`)")
    lines.append("")
    lines.append("| Mode | Corpus | Target | Channel | Winner | Target M | Z_M | p_M | Runner-up |")
    lines.append("|---|---|---|---|---|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for k, label, tfam in (
            ("linear_b", "Linear B (control)", "greek"),
            ("linear_a_corpus", "Linear A (raw `corpus.json`)", "semitic"),
            ("linear_a_edge_intact", "Linear A (edge-intact `sigla_db`)", "semitic"),
        ):
            rec = out["part3_decomposition"][mode][k]
            pol = rec["pol_only"]
            lines.append(
                f"| `{mode}` | {label} | `{tfam}` | `pol_only` (static) | `{pol['winner']}` | {pol['families'][tfam]['margin_obs']:+.2f} | — | — | `{pol['runner_up']}` |"
            )
            for ch in ("joint_cv", "cv_only", "cons_only"):
                c = rec[ch]
                f = c["families"][tfam]
                lines.append(
                    f"| `{mode}` | {label} | `{tfam}` | `{ch}` | `{c['winner']}` | {f['margin_obs']:+.2f} | {f['z_margin_perm']:+.2f} | {f['p_margin_perm']:.5f} | `{c['runner_up']}` |"
                )
    lines.append("")

    # --- Part 4 ---
    lines.append("## 4. Audit 3 — Register, Site & Exact Pair Autopsy (`seed=20261123`, `n_perm=2000`)")
    lines.append("")
    lines.append("### Register, Site & Libation-Formula Ablations")
    lines.append("")
    lines.append("| Mode | Dataset | Subset | Types | `n_pre` | `n_suf` | `pre_rate` | `joint_cv` Win | Semitic M | Semitic p_M | `cv_only` Win | `cons_only` Win |")
    lines.append("|---|---|---|---:|---:|---:|---:|---|---:|---:|---|---|")
    for mode in ("omission", "plene"):
        for ds_key, ds_label in (("corpus_json", "raw `corpus.json`"), ("edge_intact_sigla", "edge-intact `sigla_db`")):
            for sub_key, sub_rec in out["part4_register_autopsy"][mode]["ablations"][ds_key].items():
                jc = sub_rec["joint_cv"]
                sf = jc["families"]["semitic"]
                lines.append(
                    f"| `{mode}` | {ds_label} | `{sub_key}` | {sub_rec['n_types']} | {sub_rec['n_pre']} | {sub_rec['n_suf']} | {sub_rec['observed_pre_rate']:.3f} | `{jc['winner']}` | {sf['margin_obs']:+.2f} | {sf['p_margin_perm']:.5f} | `{sub_rec['cv_only']['winner']}` | `{sub_rec['cons_only']['winner']}` |"
                )
    lines.append("")

    lines.append("### Exact Sign & Pair Autopsy (Semitic vs Runner-up, `omission`, seed `20261123`)")
    lines.append("")
    for ds_key, ds_label in (("corpus_json", "Raw `corpus.json`"), ("edge_intact_sigla", "Edge-Intact `sigla_db.json`")):
        aut = out["part4_register_autopsy"]["omission"]["pair_autopsy"][ds_key]
        lines.append(f"#### {ds_label} (Semitic vs `{aut['runner_up_family']}`)")
        lines.append("")
        lines.append(
            f"- Polarity `ll_pol` advantage vs `{aut['runner_up_family']}`: `{aut['delta_ll_pol_vs_runner']:+.3f}`"
        )
        lines.append(
            f"- Prefix CV total `ΔLL`: `{aut['total_pre_cv_delta_vs_runner']:+.3f}` (of which pure vowels `A/E/I/O/U`: `{aut['pure_vowel_pre_cv_delta_vs_runner']:+.3f}`)"
        )
        lines.append(
            f"- Suffix CV total `ΔLL`: `{aut['total_suf_cv_delta_vs_runner']:+.3f}` (of which pure vowels `A/E/I/O/U`: `{aut['pure_vowel_suf_cv_delta_vs_runner']:+.3f}`)"
        )
        lines.append("")
        lines.append("**Top Prefix CV Signs:**")
        lines.append("")
        lines.append("| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |")
        lines.append("|---|---|---:|---:|---:|---:|---|")
        for row in aut["top_prefix_signs"][:8]:
            ex = "; ".join(row["example_pairs"][:3])
            lines.append(f"| `{row['sign']}` | {row['is_pure_vowel']} | {row['count']} | {row['semitic_prob']:.4f} | {row['runner_prob']:.4f} | {row['delta_ll_vs_runner']:+.2f} | {ex} |")
        lines.append("")
        lines.append("**Top Suffix CV Signs:**")
        lines.append("")
        lines.append("| Sign | Pure V? | Count | P(Sem) | P(Run) | ΔLL | Example Linear A Pairs |")
        lines.append("|---|---|---:|---:|---:|---:|---|")
        for row in aut["top_suffix_signs"][:8]:
            ex = "; ".join(row["example_pairs"][:3])
            lines.append(f"| `{row['sign']}` | {row['is_pure_vowel']} | {row['count']} | {row['semitic_prob']:.4f} | {row['runner_prob']:.4f} | {row['delta_ll_vs_runner']:+.2f} | {ex} |")
        lines.append("")

    # --- Part 5 ---
    lines.append("## 5. Audit 4 — Training Cap Sensitivity (`omission`, `seed=20261123`, `n_perm=2000`)")
    lines.append("")
    lines.append("| Train Cap | Corpus | Target | `joint_cv` Win | Target M | Z_M | p_M | `cv_only` Win | `cons_only` Win |")
    lines.append("|---|---|---|---|---:|---:|---:|---|---|")
    for cap_key, cap_rec in out["part5_cap_sensitivity"]["caps"].items():
        for k, label, tfam in (
            ("linear_b", "Linear B (control)", "greek"),
            ("linear_a_corpus", "Linear A (raw `corpus.json`)", "semitic"),
            ("linear_a_edge_intact", "Linear A (edge-intact `sigla_db`)", "semitic"),
        ):
            r_c = cap_rec[k]
            jc = r_c["joint_cv"]
            tf = jc["families"][tfam]
            lines.append(
                f"| `{cap_key}` | {label} | `{tfam}` | `{jc['winner']}` | {tf['margin_obs']:+.2f} | {tf['z_margin_perm']:+.2f} | {tf['p_margin_perm']:.5f} | `{r_c['cv_only']['winner']}` | `{r_c['cons_only']['winner']}` |"
            )
    lines.append("")
    lines.append("### Trained Family Prefix Rates (`p_pre`) Across Caps")
    lines.append("")
    fams_hdr = sorted(next(iter(out["part5_cap_sensitivity"]["caps"].values()))["train_meta"].keys())
    lines.append("| Cap | " + " | ".join(f"`{f}`" for f in fams_hdr) + " |")
    lines.append("|---|" + "|".join(["---:"] * len(fams_hdr)) + "|")
    for cap_key, cap_rec in out["part5_cap_sensitivity"]["caps"].items():
        vals = [f"{cap_rec['train_meta'][f]['train_p_pre']:.3f} ({cap_rec['train_meta'][f]['used_types']})" for f in fams_hdr]
        lines.append(f"| `{cap_key}` | " + " | ".join(vals) + " |")
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    t0 = time.time()
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = lid.sign_keys()
    alphabet = sorted(signs)

    # Load Linear B (positive control) and Linear A (corpus.json + sigla_db.json)
    lb_docs, _ = lid.linear_b_docs(signs)
    lb_words = pilot.flat(lb_docs)

    la_corpus_docs, la_corpus_stats = kk.load_linear_a_strict_words()
    la_corpus_words = [w for _, ws in la_corpus_docs for w in ws]

    sigla = load_sigla_corpora(sign_table, signs)
    la_raw_sigla_words = sigla["raw_words"]
    la_intact_words = sigla["intact_words"]

    libation_keys = {a.keys(w, sign_table) for w in LIBATION_WORDS_RAW}
    libation_keys = {k for k in libation_keys if lid.valid(k, signs)}

    # Load fam_train once per mode
    fam_train_by_mode: dict[str, dict[str, list[tuple]]] = {}
    for mode in ("omission", "plene"):
        tm0 = time.time()
        fam_train, _ = mi.load_family_splits(tables, signs, mode=mode)
        fam_train_by_mode[mode] = fam_train
        print(f"[load] mode={mode} loaded in {time.time() - tm0:.1f}s", flush=True)

    # Pre-build models for seeds 20261123..20261132 (cap=2500)
    seeds_10 = list(range(20261123, 20261133))
    seeds_5 = list(range(20261123, 20261128))
    models_by_mode_seed: dict[str, dict[int, dict[str, mi.BoundAffixModel]]] = {}
    for mode in ("omission", "plene"):
        models_by_mode_seed[mode] = {}
        for s in seeds_10:
            m, _ = build_models(fam_train_by_mode[mode], alphabet, seed=s, max_types=2500)
            models_by_mode_seed[mode][s] = m

    # =========================================================================
    # PART 1: Step B1 — 10-Seed Verbatim Baseline (omission & plene, n_perm=1000)
    # =========================================================================
    print("[part1] Running 10-seed verbatim baseline...", flush=True)
    part1: dict = {}
    for mode in ("omission", "plene"):
        part1[mode] = {
            "linear_b": run_seed_sweep(
                lb_words, "greek", fam_train_by_mode[mode], alphabet,
                seeds_10, n_perm=1000, models_by_seed=models_by_mode_seed[mode],
            ),
            "linear_a": run_seed_sweep(
                la_corpus_words, "semitic", fam_train_by_mode[mode], alphabet,
                seeds_10, n_perm=1000, models_by_seed=models_by_mode_seed[mode],
            ),
        }

    # =========================================================================
    # PART 2: Audit 1 — Issue #373 Trap #1 (Edge-Intact Filtering, 5 seeds, n_perm=2000)
    # =========================================================================
    print("[part2] Running Issue #373 edge-intact audit...", flush=True)
    f_raw_corp = mi.extract_bound_affixes(la_corpus_words)
    f_raw_sig = mi.extract_bound_affixes(la_raw_sigla_words)
    f_intact = mi.extract_bound_affixes(la_intact_words)

    part2: dict = {
        "sigla_filter_stats": sigla["stats"],
        "corpus_comparison": {
            "raw_corpus": {
                "n_types": len(set(la_corpus_words)),
                "n_pre": f_raw_corp["n_pre"],
                "n_suf": f_raw_corp["n_suf"],
                "pre_rate": round(f_raw_corp["pre_rate"], 4),
            },
            "raw_sigla_db": {
                "n_types": len(set(la_raw_sigla_words)),
                "n_pre": f_raw_sig["n_pre"],
                "n_suf": f_raw_sig["n_suf"],
                "pre_rate": round(f_raw_sig["pre_rate"], 4),
            },
            "edge_intact_sigla_db": {
                "n_types": len(set(la_intact_words)),
                "n_pre": f_intact["n_pre"],
                "n_suf": f_intact["n_suf"],
                "pre_rate": round(f_intact["pre_rate"], 4),
            },
        },
    }
    for mode in ("omission", "plene"):
        part2[mode] = {
            "linear_b": run_seed_sweep(
                lb_words, "greek", fam_train_by_mode[mode], alphabet,
                seeds_5, n_perm=2000, models_by_seed=models_by_mode_seed[mode],
            ),
            "linear_a_corpus": run_seed_sweep(
                la_corpus_words, "semitic", fam_train_by_mode[mode], alphabet,
                seeds_5, n_perm=2000, models_by_seed=models_by_mode_seed[mode],
            ),
            "linear_a_raw_sigla": run_seed_sweep(
                la_raw_sigla_words, "semitic", fam_train_by_mode[mode], alphabet,
                seeds_5, n_perm=2000, models_by_seed=models_by_mode_seed[mode],
            ),
            "linear_a_edge_intact": run_seed_sweep(
                la_intact_words, "semitic", fam_train_by_mode[mode], alphabet,
                seeds_5, n_perm=2000, models_by_seed=models_by_mode_seed[mode],
            ),
        }

    # =========================================================================
    # PART 3: Audit 2 — Component Decomposition (seed=20261123, n_perm=3000)
    # =========================================================================
    print("[part3] Running component decomposition...", flush=True)
    part3: dict = {}
    for mode in ("omission", "plene"):
        m0 = models_by_mode_seed[mode][20261123]
        part3[mode] = {
            "linear_b": evaluate_decomposed(lb_words, m0, n_perm=3000, seed=20261123),
            "linear_a_corpus": evaluate_decomposed(la_corpus_words, m0, n_perm=3000, seed=20261123),
            "linear_a_edge_intact": evaluate_decomposed(la_intact_words, m0, n_perm=3000, seed=20261123),
        }

    # =========================================================================
    # PART 4: Audit 3 — Register, Site & Exact Pair Autopsy (n_perm=2000)
    # =========================================================================
    print("[part4] Running register, site & exact pair autopsy...", flush=True)
    # Build subsets for corpus.json
    corp_subsets = {
        "all": la_corpus_words,
        "votive": [w for doc_id, ws in la_corpus_docs if any(s in doc_id for s in VOTIVE_SERIES) for w in ws],
        "admin": [w for doc_id, ws in la_corpus_docs if not any(s in doc_id for s in VOTIVE_SERIES) for w in ws],
        "ht_only": [w for doc_id, ws in la_corpus_docs if doc_id.startswith("HT") for w in ws],
        "non_ht": [w for doc_id, ws in la_corpus_docs if not doc_id.startswith("HT") for w in ws],
        "drop_libation": [w for w in la_corpus_words if w not in libation_keys],
    }
    # Build subsets for edge-intact sigla_db.json
    intact_docs = sigla["intact_docs"]
    intact_subsets = {
        "all": la_intact_words,
        "votive": [w for doc_id, _, ws in intact_docs if any(s in doc_id for s in VOTIVE_SERIES) for w in ws],
        "admin": [w for doc_id, _, ws in intact_docs if not any(s in doc_id for s in VOTIVE_SERIES) for w in ws],
        "ht_only": [w for doc_id, site, ws in intact_docs if (doc_id.startswith("HT") or site == "Haghia Triada") for w in ws],
        "non_ht": [w for doc_id, site, ws in intact_docs if not (doc_id.startswith("HT") or site == "Haghia Triada") for w in ws],
        "drop_libation": [w for w in la_intact_words if w not in libation_keys],
    }

    part4: dict = {}
    for mode in ("omission", "plene"):
        m0 = models_by_mode_seed[mode][20261123]
        part4[mode] = {
            "pair_autopsy": {
                "corpus_json": pair_autopsy(la_corpus_words, m0),
                "edge_intact_sigla": pair_autopsy(la_intact_words, m0),
            },
            "ablations": {
                "corpus_json": {
                    name: evaluate_decomposed(ws, m0, n_perm=2000, seed=20261123)
                    for name, ws in corp_subsets.items()
                },
                "edge_intact_sigla": {
                    name: evaluate_decomposed(ws, m0, n_perm=2000, seed=20261123)
                    for name, ws in intact_subsets.items()
                },
            },
        }

    # =========================================================================
    # PART 5: Audit 4 — Training Cap Sensitivity (omission, seed=20261123, n_perm=2000)
    # =========================================================================
    print("[part5] Running training cap sensitivity...", flush=True)
    caps_out: dict = {}
    for cap in (500, 1000, 2500, None):
        cap_key = str(cap) if cap is not None else "uncapped"
        m_cap, meta_cap = build_models(fam_train_by_mode["omission"], alphabet, seed=20261123, max_types=cap)
        caps_out[cap_key] = {
            "train_meta": meta_cap,
            "linear_b": evaluate_decomposed(lb_words, m_cap, n_perm=2000, seed=20261123),
            "linear_a_corpus": evaluate_decomposed(la_corpus_words, m_cap, n_perm=2000, seed=20261123),
            "linear_a_edge_intact": evaluate_decomposed(la_intact_words, m_cap, n_perm=2000, seed=20261123),
        }

    out = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "runtime_sec": round(time.time() - t0, 2),
        "linear_b_stats": {"tokens": len(lb_words), "distinct_types": len(set(lb_words))},
        "linear_a_corpus_stats": la_corpus_stats,
        "libation_words_dropped": sorted(fmt_word(k) for k in libation_keys),
        "part1_baseline_10seed": part1,
        "part2_edge_intact": part2,
        "part3_decomposition": part3,
        "part4_register_autopsy": part4,
        "part5_cap_sensitivity": {"mode": "omission", "seed": 20261123, "n_perm": 2000, "caps": caps_out},
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    write_markdown_report(out)
    print(f"[done] Wrote {OUT_JSON} and {OUT_MD} in {out['runtime_sec']:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
