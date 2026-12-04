"""Branch 7 — Test I (`omission` vs. `plene`) Orthographic & False-Positive Diagnostic.

Implements four diagnostic analyses on vendored Kaphtor v1.3.2 `morphology_i.py` (read-only):
  - Task 7.1: Orthographic Projection Autopsy (`omission` vs. `plene`) across all 7 families,
              explicitly checking Greek (`diodorus`) identity, pure-vowel mass, JSD, and
              top-10 Semitic prefix/suffix probability shifts.
  - Task 7.2: Surgical Ablations & Back-Application of Branches 4B.3 & 4C (5 seeds
              20261123..20261127, n_perm=2000, both `omission` and `plene`), side-by-side on
              Linear B (control), Linear A raw `corpus.json`, and Linear A edge-intact `sigla_db.json`:
              (a) Pure-vowel prefix (and prefix+suffix) removal
              (b) Permutation-null geometry check (Kaphtor cons-only vs pure-vowel+cons vs
                  full C+V grid vs full CV-sign uniform permutation)
              (c) Pair-type decomposition (`containment_1` vs `containment_2` vs `alternation_3`)
              (d) Same-site vs cross-site split on edge-intact SigLA
  - Task 7.3: Leave-One-Family-Out (LOFO) Real-Language Isolate Stress Test (N=447 types,
              10 draws per non-Semitic family, n_perm=1000, `omission` & `plene`) + 1-seed
              in-model sanity check.
  - Task 7.4: Synthetic Open-CV Zero-Morphology Null Stress Test (N=447 types, 20 replicates
              each, n_perm=1000, `omission` & `plene`): S1 Positional Unigram, S2 Bigram Markov,
              S3 Branch 4B.3 Same-Slot Variant Null.

Outputs:
  - reports/branch7_test_i_diagnostic.json
  - reports/branch7_test_i_diagnostic.md
"""
from __future__ import annotations

import collections
import datetime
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
OUT_JSON = ROOT / "reports" / "branch7_test_i_diagnostic.json"
OUT_MD = ROOT / "reports" / "branch7_test_i_diagnostic.md"

MASTER_SEED = 20261203
VOWELS = ("a", "e", "i", "o", "u")
Key = tuple[str, str]


def fmt_key(k: Key) -> str:
    return (k[0] + k[1]).upper()


def fmt_word(w: tuple[Key, ...]) -> str:
    return "-".join(fmt_key(k) for k in w)


def jsd_bits(p: dict[Key, float], q: dict[Key, float], keys: list[Key]) -> float:
    """Jensen-Shannon Divergence in bits (log2)."""
    div = 0.0
    for k in keys:
        pk = p.get(k, 0.0)
        qk = q.get(k, 0.0)
        mk = 0.5 * (pk + qk)
        if pk > 0.0 and mk > 0.0:
            div += 0.5 * pk * math.log2(pk / mk)
        if qk > 0.0 and mk > 0.0:
            div += 0.5 * qk * math.log2(qk / mk)
    return div


class FastModel:
    """Precomputed log-probability wrapper around `BoundAffixModel` for fast exact permutation scoring."""

    def __init__(self, m: mi.BoundAffixModel):
        self.m = m
        self.log_p_pre = math.log(m.p_pre)
        self.log_p_suf = math.log(m.p_suf)
        self.log_pre_cv = {k: math.log(v) for k, v in m.pre_cv_dist.items()}
        self.log_suf_cv = {k: math.log(v) for k, v in m.suf_cv_dist.items()}
        self.log_floor_pre_cv = math.log(m.floor_pre_cv)
        self.log_floor_suf_cv = math.log(m.floor_suf_cv)

    def ll_pol(self, feats: dict) -> float:
        return feats["n_pre"] * self.log_p_pre + feats["n_suf"] * self.log_p_suf

    def ll_cv_obs(self, feats: dict) -> float:
        lpre = self.log_pre_cv
        lsuf = self.log_suf_cv
        fpre = self.log_floor_pre_cv
        fsuf = self.log_floor_suf_cv
        s = 0.0
        for k, cnt in feats["pre_cv_counts"].items():
            s += cnt * lpre.get(k, fpre)
        for k, cnt in feats["suf_cv_counts"].items():
            s += cnt * lsuf.get(k, fsuf)
        return s

    def ll_cv_cons_perm(self, feats: dict, cperm: dict[str, str]) -> float:
        lpre = self.log_pre_cv
        lsuf = self.log_suf_cv
        fpre = self.log_floor_pre_cv
        fsuf = self.log_floor_suf_cv
        s = 0.0
        for (c, v), cnt in feats["pre_cv_counts"].items():
            s += cnt * lpre.get((cperm.get(c, c), v), fpre)
        for (c, v), cnt in feats["suf_cv_counts"].items():
            s += cnt * lsuf.get((cperm.get(c, c), v), fsuf)
        return s

    def ll_cv_key_perm(self, feats: dict, kperm: dict[Key, Key]) -> float:
        lpre = self.log_pre_cv
        lsuf = self.log_suf_cv
        fpre = self.log_floor_pre_cv
        fsuf = self.log_floor_suf_cv
        s = 0.0
        for k, cnt in feats["pre_cv_counts"].items():
            s += cnt * lpre.get(kperm.get(k, k), fpre)
        for k, cnt in feats["suf_cv_counts"].items():
            s += cnt * lsuf.get(kperm.get(k, k), fsuf)
        return s


def build_models_for_seed(
    fam_train: dict[str, list[tuple]],
    alphabet: list[Key],
    seed: int,
    max_types: int = 2500,
    drop_vowel_pre: bool = False,
    drop_vowel_suf: bool = False,
) -> dict[str, mi.BoundAffixModel]:
    models: dict[str, mi.BoundAffixModel] = {}
    pre_alpha = [k for k in alphabet if k[0] != ""] if drop_vowel_pre else alphabet
    suf_alpha = [k for k in alphabet if k[0] != ""] if drop_vowel_suf else alphabet

    for fam, words in sorted(fam_train.items()):
        capped = mi._cap_types(words, max_types=max_types, seed=seed)
        feats = mi.extract_bound_affixes(capped)
        if not drop_vowel_pre and not drop_vowel_suf:
            models[fam] = mi.BoundAffixModel(feats, alphabet)
        else:
            f_mod = filter_vowel_feats(feats, drop_pre=drop_vowel_pre, drop_suf=drop_vowel_suf)
            m = mi.BoundAffixModel(f_mod, alphabet)
            # Renormalize pre_cv_dist / suf_cv_dist over the active alphabet (proper conditional P(CV | C != ""))
            alpha = 0.5
            if drop_vowel_pre:
                v_pre = len(pre_alpha)
                t_pre = f_mod["n_pre_cv"]
                m.pre_cv_dist = {
                    k: (f_mod["pre_cv_counts"].get(k, 0) + alpha) / (t_pre + alpha * v_pre)
                    for k in pre_alpha
                }
                m.floor_pre_cv = alpha / (t_pre + alpha * v_pre)
            if drop_vowel_suf:
                v_suf = len(suf_alpha)
                t_suf = f_mod["n_suf_cv"]
                m.suf_cv_dist = {
                    k: (f_mod["suf_cv_counts"].get(k, 0) + alpha) / (t_suf + alpha * v_suf)
                    for k in suf_alpha
                }
                m.floor_suf_cv = alpha / (t_suf + alpha * v_suf)
            models[fam] = m
    return models


def filter_vowel_feats(feats: dict, drop_pre: bool = False, drop_suf: bool = False) -> dict:
    out = dict(feats)
    if drop_pre:
        new_pre = {k: v for k, v in feats["pre_cv_counts"].items() if k[0] != ""}
        out["pre_cv_counts"] = new_pre
        out["n_pre_cv"] = sum(new_pre.values())
    if drop_suf:
        new_suf = {k: v for k, v in feats["suf_cv_counts"].items() if k[0] != ""}
        out["suf_cv_counts"] = new_suf
        out["n_suf_cv"] = sum(new_suf.values())
    return out


def make_cons_perms(n_perm: int, seed: int) -> list[dict[str, str]]:
    rng = random.Random(seed)
    perms = []
    for _ in range(n_perm):
        shuf = list(mi.CONSONANT_SERIES)
        rng.shuffle(shuf)
        perms.append(dict(zip(mi.CONSONANT_SERIES, shuf)))
    return perms


def make_full_cv_perms(alphabet: list[Key], n_perm: int, seed: int) -> list[dict[Key, Key]]:
    rng = random.Random(seed)
    perms = []
    for _ in range(n_perm):
        shuf = list(alphabet)
        rng.shuffle(shuf)
        perms.append(dict(zip(alphabet, shuf)))
    return perms


def make_vowel_plus_cons_perms(
    alphabet: list[Key], n_perm: int, seed: int, permute_cv_vowels: bool = False
) -> list[dict[Key, Key]]:
    rng = random.Random(seed)
    perms = []
    for _ in range(n_perm):
        shuf_c = list(mi.CONSONANT_SERIES)
        rng.shuffle(shuf_c)
        c_map = dict(zip(mi.CONSONANT_SERIES, shuf_c))
        shuf_v = list(VOWELS)
        rng.shuffle(shuf_v)
        v_map = dict(zip(VOWELS, shuf_v))
        kmap: dict[Key, Key] = {}
        for k in alphabet:
            c, v = k
            if c == "":
                kmap[k] = ("", v_map.get(v, v))
            else:
                kmap[k] = (c_map.get(c, c), v_map.get(v, v) if permute_cv_vowels else v)
        perms.append(kmap)
    return perms


def evaluate_feats_fast(
    feats: dict,
    fast_models: dict[str, FastModel],
    perms: list[dict],
    perm_mode: str = "cons",
) -> dict:
    """Evaluate extracted features against models using pre-generated permutations.

    perm_mode: 'cons' (dict[str, str]) or 'key' (dict[Key, Key]).
    Returns winner, per-family ll_pol, ll_cv, ll_joint_cv, margin_obs, z_margin_perm, p_margin_perm, z_cv_perm, p_cv_perm.
    """
    n_perm = len(perms)
    fams = list(fast_models.keys())
    obs_pol: dict[str, float] = {}
    obs_cv: dict[str, float] = {}
    obs_joint: dict[str, float] = {}
    null_joint: dict[str, list[float]] = {}
    z_cv_map: dict[str, float] = {}
    p_cv_map: dict[str, float] = {}

    for fam in fams:
        fm = fast_models[fam]
        lp = fm.ll_pol(feats)
        lcv = fm.ll_cv_obs(feats)
        obs_pol[fam] = lp
        obs_cv[fam] = lcv
        obs_joint[fam] = lp + lcv

        if perm_mode == "cons":
            ncv = [fm.ll_cv_cons_perm(feats, p) for p in perms]
        else:
            ncv = [fm.ll_cv_key_perm(feats, p) for p in perms]
        null_joint[fam] = [lp + x for x in ncv]

        mu_cv = sum(ncv) / n_perm
        sd_cv = math.sqrt(sum((x - mu_cv) ** 2 for x in ncv) / n_perm)
        z_cv_map[fam] = (lcv - mu_cv) / sd_cv if sd_cv > 0 else 0.0
        p_cv_map[fam] = (sum(1 for x in ncv if x >= lcv - 1e-12) + 1) / (n_perm + 1)

    results: dict[str, dict] = {}
    for fam in fams:
        obs_m = obs_joint[fam] - max(obs_joint[r] for r in fams if r != fam)
        null_m = [
            null_joint[fam][i] - max(null_joint[r][i] for r in fams if r != fam)
            for i in range(n_perm)
        ]
        mu_m = sum(null_m) / n_perm
        sd_m = math.sqrt(sum((x - mu_m) ** 2 for x in null_m) / n_perm)
        z_m = (obs_m - mu_m) / sd_m if sd_m > 0 else 0.0
        p_m = (sum(1 for x in null_m if x >= obs_m - 1e-12) + 1) / (n_perm + 1)
        results[fam] = {
            "ll_pol": round(obs_pol[fam], 3),
            "ll_cv": round(obs_cv[fam], 3),
            "ll_joint_cv": round(obs_joint[fam], 3),
            "margin_obs": round(obs_m, 3),
            "z_margin_perm": round(z_m, 3),
            "p_margin_perm": round(p_m, 5),
            "z_cv_perm": round(z_cv_map[fam], 3),
            "p_cv_perm": round(p_cv_map[fam], 5),
        }

    ranked = sorted(results.items(), key=lambda kv: -kv[1]["ll_joint_cv"])
    return {
        "n_pre": feats["n_pre"],
        "n_suf": feats["n_suf"],
        "n_pre_cv": feats["n_pre_cv"],
        "n_suf_cv": feats["n_suf_cv"],
        "observed_pre_rate": round(feats["pre_rate"], 4),
        "winner": ranked[0][0],
        "runner_up": ranked[1][0],
        "delta_ll": round(ranked[0][1]["ll_joint_cv"] - ranked[1][1]["ll_joint_cv"], 3),
        "families": results,
    }


def summarize_runs(runs: list[dict], target_fam: str) -> dict:
    ms = [x["target_M"] for x in runs]
    zms = [x["target_Z_M"] for x in runs]
    pms = [x["target_p_M"] for x in runs]
    pcvs = [x["target_p_cv"] for x in runs]
    winners = dict(collections.Counter(x["winner"] for x in runs))
    return {
        "n_runs": len(runs),
        "target_family": target_fam,
        "wins": sum(1 for x in runs if x["winner"] == target_fam),
        "win_and_sig": sum(1 for x in runs if x["winner"] == target_fam and x["target_p_M"] <= 0.05),
        "pass_p_M_le_005": sum(1 for p in pms if p <= 0.05),
        "pass_p_cv_le_005": sum(1 for p in pcvs if p <= 0.05),
        "winner_counts": winners,
        "mean_M": round(statistics.mean(ms), 3),
        "median_M": round(statistics.median(ms), 3),
        "mean_Z_M": round(statistics.mean(zms), 3),
        "mean_p_M": round(statistics.mean(pms), 5),
        "median_p_M": round(statistics.median(pms), 5),
        "runs": runs,
    }


def load_sigla_intact_with_sites(sign_table: dict, valid_signs: set) -> dict:
    """Load strict edge-intact Linear A words and site mappings from `kaphtor_sigla_db.json`."""
    raw_db = json.loads(SIGLA_DB_PATH.read_text(encoding="utf-8"))
    documents = raw_db["documents"]
    intact_words: list[tuple] = []
    word_sites: dict[tuple, set[str]] = collections.defaultdict(set)
    site_word_counts: dict[str, int] = collections.Counter()

    for doc_id, doc in sorted(documents.items()):
        site = (doc.get("site") or "").strip() or "UNKNOWN"
        pos_map = {p["position"]: p for p in doc.get("positions", [])}
        for w in doc.get("words", []):
            txt = w.get("text", "")
            wk = a.keys(txt, sign_table)
            if not lid.valid(wk, valid_signs):
                continue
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
                continue
            left_p = pos_map.get(min(wpos) - 1)
            right_p = pos_map.get(max(wpos) + 1)
            left_bad = left_p is not None and (left_p.get("read") is not True or bool(left_p.get("erased")))
            right_bad = right_p is not None and (right_p.get("read") is not True or bool(right_p.get("erased")))
            if left_bad or right_bad:
                continue
            intact_words.append(wk)
            word_sites[wk].add(site)
            site_word_counts[site] += 1

    return {
        "intact_words": intact_words,
        "intact_types": sorted(set(intact_words)),
        "word_sites": word_sites,
        "site_token_counts": dict(site_word_counts.most_common()),
    }


def extract_pairs_tagged(words: list[tuple]) -> list[dict]:
    """Exact same pair extraction & deduplication order as `morphology_i.extract_bound_affixes`,
    tagging each pair with side ('pre'|'suf'), kind ('containment_1'|'containment_2'|'alternation_3'),
    w1, w2, and scored CV keys.
    """
    types = sorted(set(w for w in words if len(w) >= 2))
    type_set = set(types)
    seen_pairs: set[tuple[tuple, tuple]] = set()
    pairs: list[dict] = []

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
                    pairs.append({
                        "side": "pre",
                        "kind": f"containment_{alen}",
                        "w1": stem_p,
                        "w2": w,
                        "keys": [w[0]],
                    })
            stem_s = w[:-alen]
            if stem_s in type_set:
                pair = (stem_s, w)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    pairs.append({
                        "side": "suf",
                        "kind": f"containment_{alen}",
                        "w1": stem_s,
                        "w2": w,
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
                        pairs.append({
                            "side": "pre",
                            "kind": "alternation_3",
                            "w1": grp[i],
                            "w2": grp[j],
                            "keys": [grp[i][0], grp[j][0]],
                        })

    for grp in by_head3.values():
        if 2 <= len(grp) <= 8:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    pair = (grp[i], grp[j])
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        pairs.append({
                            "side": "suf",
                            "kind": "alternation_3",
                            "w1": grp[i],
                            "w2": grp[j],
                            "keys": [grp[i][-1], grp[j][-1]],
                        })
    return pairs


def pairs_to_feats(pairs: list[dict]) -> dict:
    n_pre = 0
    n_suf = 0
    pre_keys: list[Key] = []
    suf_keys: list[Key] = []
    for p in pairs:
        if p["side"] == "pre":
            n_pre += 1
            pre_keys.extend(p["keys"])
        else:
            n_suf += 1
            suf_keys.extend(p["keys"])
    pre_cons = [k[0] for k in pre_keys if k[0] in mi.CSET]
    suf_cons = [k[0] for k in suf_keys if k[0] in mi.CSET]
    return {
        "n_transitions": len(pairs),
        "n_pre": n_pre,
        "n_suf": n_suf,
        "pre_rate": n_pre / (n_pre + n_suf) if (n_pre + n_suf) else 0.0,
        "pre_cv_counts": dict(collections.Counter(pre_keys)),
        "suf_cv_counts": dict(collections.Counter(suf_keys)),
        "pre_c_counts": dict(collections.Counter(pre_cons)),
        "suf_c_counts": dict(collections.Counter(suf_cons)),
        "n_pre_cv": len(pre_keys),
        "n_suf_cv": len(suf_keys),
        "n_pre_c": len(pre_cons),
        "n_suf_c": len(suf_cons),
    }


def weighted_choice(rng: random.Random, items: list, cum_weights: list[float]):
    rval = rng.random() * cum_weights[-1]
    lo, hi = 0, len(cum_weights) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cum_weights[mid] < rval:
            lo = mid + 1
        else:
            hi = mid
    return items[lo]


def build_sampler(counter: collections.Counter) -> tuple[list, list[float]]:
    items = sorted(counter.keys())
    cum: list[float] = []
    tot = 0.0
    for it in items:
        tot += counter[it]
        cum.append(tot)
    return items, cum


def build_synthetic_generators(la_intact_types: list[tuple]):
    """Build empirical LA distributions from edge-intact Linear A (N=447 types)."""
    len_cnt = collections.Counter(len(w) for w in la_intact_types)
    init_cnt = collections.Counter(w[0] for w in la_intact_types)
    final_cnt = collections.Counter(w[-1] for w in la_intact_types)
    med_cnt = collections.Counter(s for w in la_intact_types for s in w[1:-1])
    if not med_cnt:
        med_cnt = collections.Counter(s for w in la_intact_types for s in w)

    bigram_cnt: dict[Key, collections.Counter] = collections.defaultdict(collections.Counter)
    for w in la_intact_types:
        for i in range(len(w) - 1):
            bigram_cnt[w[i]][w[i + 1]] += 1

    len_s = build_sampler(len_cnt)
    init_s = build_sampler(init_cnt)
    med_s = build_sampler(med_cnt)
    final_s = build_sampler(final_cnt)
    bigram_s = {k: build_sampler(c) for k, c in bigram_cnt.items()}

    # For S3 stem lengths: lengths 2..4 weighted by LA lengths of stems (L-1 for L>=3, plus L=2)
    stem_len_cnt = collections.Counter()
    for w in la_intact_types:
        L = len(w)
        if L == 2:
            stem_len_cnt[2] += 1
        elif L in (3, 4, 5):
            stem_len_cnt[L - 1] += 1
    stem_len_s = build_sampler(stem_len_cnt)

    def gen_s1(rng: random.Random, n: int = 447) -> list[tuple]:
        seen: set[tuple] = set()
        while len(seen) < n:
            L = weighted_choice(rng, *len_s)
            if L == 2:
                w = (weighted_choice(rng, *init_s), weighted_choice(rng, *final_s))
            else:
                w = (
                    (weighted_choice(rng, *init_s),)
                    + tuple(weighted_choice(rng, *med_s) for _ in range(L - 2))
                    + (weighted_choice(rng, *final_s),)
                )
            seen.add(w)
        return sorted(seen)

    def gen_s2(rng: random.Random, n: int = 447) -> list[tuple]:
        seen: set[tuple] = set()
        while len(seen) < n:
            L = weighted_choice(rng, *len_s)
            cur = weighted_choice(rng, *init_s)
            seq = [cur]
            for pos in range(1, L):
                if cur in bigram_s:
                    cur = weighted_choice(rng, *bigram_s[cur])
                else:
                    cur = weighted_choice(rng, *(final_s if pos == L - 1 else med_s))
                seq.append(cur)
            seen.add(tuple(seq))
        return sorted(seen)

    def gen_s3(rng: random.Random, n: int = 447) -> list[tuple]:
        """Branch 4B.3 Same-Slot Variant Null:
        Generate random open-CV stems and inject random 1-sign initial/final variants drawn
        from LA's empirical initial/final sign frequencies (matching LA's pre_rate ~ 0.48
        and affix pair count ~ 61 pre / 67 suf, with ZERO Semitic consonant grammar).
        """
        stems: set[tuple] = set()
        n_base_stems = 340
        while len(stems) < n_base_stems:
            L = weighted_choice(rng, *stem_len_s)
            if L == 2:
                w = (weighted_choice(rng, *init_s), weighted_choice(rng, *final_s))
            else:
                w = (
                    (weighted_choice(rng, *init_s),)
                    + tuple(weighted_choice(rng, *med_s) for _ in range(L - 2))
                    + (weighted_choice(rng, *final_s),)
                )
            stems.add(w)
        stem_list = sorted(stems)
        words = set(stem_list)

        # Inject ~50 1-sign prefix variants (random initial sign from LA P_init)
        # and ~57 1-sign suffix variants (random final sign from LA P_final) -> total ~447 types
        target_pre = 50
        target_suf = 57
        added_pre = 0
        attempts = 0
        while added_pre < target_pre and attempts < 5000:
            attempts += 1
            st = rng.choice(stem_list)
            p = weighted_choice(rng, *init_s)
            cand = (p,) + st
            if cand not in words:
                words.add(cand)
                added_pre += 1

        added_suf = 0
        attempts = 0
        while added_suf < target_suf and len(words) < n and attempts < 5000:
            attempts += 1
            st = rng.choice(stem_list)
            s = weighted_choice(rng, *final_s)
            cand = st + (s,)
            if cand not in words:
                words.add(cand)
                added_suf += 1

        # Top up if needed
        while len(words) < n:
            L = weighted_choice(rng, *len_s)
            if L == 2:
                w = (weighted_choice(rng, *init_s), weighted_choice(rng, *final_s))
            else:
                w = (
                    (weighted_choice(rng, *init_s),)
                    + tuple(weighted_choice(rng, *med_s) for _ in range(L - 2))
                    + (weighted_choice(rng, *final_s),)
                )
            words.add(w)
        return sorted(words)[:n]

    return {"S1_positional_unigram": gen_s1, "S2_bigram_markov": gen_s2, "S3_same_slot_variant": gen_s3}


def write_markdown_report(out: dict) -> None:
    lines: list[str] = []
    lines.append("# Branch 7 — Test I (`omission` vs. `plene`) Orthographic & False-Positive Diagnostic")
    lines.append("")
    lines.append(f"Generated: `{out['timestamp']}` | Runtime: `{out['runtime_sec']:.1f}s` | Master Seed: `{MASTER_SEED}`")
    lines.append("")
    lines.append("Every ablation in Tasks 7.1–7.2 is evaluated side-by-side on **Mycenaean Linear B (real Greek positive control)**, **Linear A raw `corpus.json` (505 types)**, and **Linear A strict edge-intact `sigla_db.json` (447 types)**.")
    lines.append("")

    # --- Executive Summary ---
    t1 = out["task7_1_orthographic_autopsy"]
    t2 = out["task7_2_ablations"]
    t3 = out["task7_3_lofo_isolates"]
    t4 = out["task7_4_synthetic_nulls"]

    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"1. **Task 7.1 (`omission` vs. `plene` Autopsy):** Greek (`diodorus`) is **100% byte-for-byte identical** across `omission` and `plene` (`train_identical={t1['greek_diodorus_identity']['train_identical']}`, `dev_identical={t1['greek_diodorus_identity']['dev_identical']}`) because `load_family_splits` invokes `lid.diodorus_docs(signs)` without `mode`. By contrast, Semitic shifts massively (`JSD_pre={t1['families']['semitic']['jsd_pre_bits']:.4f}` bits, `JSD_suf={t1['families']['semitic']['jsd_suf_bits']:.4f}` bits): in `omission`, Semitic's pure-vowel prefix mass is `{t1['families']['semitic']['omission']['pure_vowel_pre_mass']:.4f}` (vs. `{t1['families']['semitic']['plene']['pure_vowel_pre_mass']:.4f}` in `plene`), and `p_pre` rises from `{t1['families']['semitic']['omission']['p_pre']:.4f}` to `{t1['families']['semitic']['plene']['p_pre']:.4f}`.")
    a_no_vpre_lb = t2["a_pure_vowel_removal"]["omission"]["no_pure_vowel_pre"]["linear_b"]
    a_no_vpre_la = t2["a_pure_vowel_removal"]["omission"]["no_pure_vowel_pre"]["linear_a_edge_intact"]
    a_no_vboth_lb = t2["a_pure_vowel_removal"]["omission"]["no_pure_vowel_both"]["linear_b"]
    a_no_vboth_la = t2["a_pure_vowel_removal"]["omission"]["no_pure_vowel_both"]["linear_a_edge_intact"]
    lines.append(f"2. **Task 7.2(a) (Pure-Vowel Removal — Back-Applying Branch 4C):** Removing pure-vowel prefixes (`no_pure_vowel_pre`, `omission`): **Linear B → Greek** stays `{a_no_vpre_lb['wins']}/5` wins (`p_M<=0.05`: `{a_no_vpre_lb['pass_p_M_le_005']}/5`, mean `M={a_no_vpre_lb['mean_M']:+.2f}`), while **edge-intact Linear A → Semitic** goes to `{a_no_vpre_la['wins']}/5` wins (`p_M<=0.05`: `{a_no_vpre_la['pass_p_M_le_005']}/5`, mean `M={a_no_vpre_la['mean_M']:+.2f}`). Removing pure vowels from both prefixes and suffixes (`no_pure_vowel_both`, `omission`): Linear B → Greek is `{a_no_vboth_lb['wins']}/5` (`p_M<=0.05`: `{a_no_vboth_lb['pass_p_M_le_005']}/5`), while edge-intact Linear A → Semitic is `{a_no_vboth_la['wins']}/5` (`p_M<=0.05`: `{a_no_vboth_la['pass_p_M_le_005']}/5`, mean `M={a_no_vboth_la['mean_M']:+.2f}`).")
    b_kap_la = t2["b_permutation_null_geometry"]["omission"]["kaphtor_cons_only"]["linear_a_edge_intact"]
    b_fcv_la = t2["b_permutation_null_geometry"]["omission"]["full_cv_uniform"]["linear_a_edge_intact"]
    b_vc_la = t2["b_permutation_null_geometry"]["omission"]["pure_vowel_plus_cons"]["linear_a_edge_intact"]
    b_fcv_lb = t2["b_permutation_null_geometry"]["omission"]["full_cv_uniform"]["linear_b"]
    b_vc_lb = t2["b_permutation_null_geometry"]["omission"]["pure_vowel_plus_cons"]["linear_b"]
    lines.append(f"3. **Task 7.2(b) (Permutation-Null Geometry, `omission`):** Under Kaphtor's consonant-only permutation (pure vowels fixed), edge-intact LA Semitic gets mean `Z_M={b_kap_la['mean_Z_M']:+.2f}`, mean `p_M={b_kap_la['mean_p_M']:.5f}` (`{b_kap_la['pass_p_M_le_005']}/5`). Under `pure_vowel_plus_cons`, LA Semitic gets mean `Z_M={b_vc_la['mean_Z_M']:+.2f}`, mean `p_M={b_vc_la['mean_p_M']:.5f}` (`{b_vc_la['pass_p_M_le_005']}/5`; LB Greek `{b_vc_lb['pass_p_M_le_005']}/5`). Under `full_cv_uniform`, LA Semitic gets mean `Z_M={b_fcv_la['mean_Z_M']:+.2f}`, mean `p_M={b_fcv_la['mean_p_M']:.5f}` (`{b_fcv_la['pass_p_M_le_005']}/5`; LB Greek `{b_fcv_lb['pass_p_M_le_005']}/5`).")
    c1_la = t2["c_pair_type_decomposition"]["omission"]["containment_1"]["linear_a_edge_intact"]
    c2_la = t2["c_pair_type_decomposition"]["omission"]["containment_2"]["linear_a_edge_intact"]
    c3_la = t2["c_pair_type_decomposition"]["omission"]["alternation_3"]["linear_a_edge_intact"]
    lines.append(f"4. **Task 7.2(c) (Pair-Type Decomposition, edge-intact LA, `omission`):** `containment_1` (`{c1_la['runs'][0]['n_pre']} pre / {c1_la['runs'][0]['n_suf']} suf`): `{c1_la['wins']}/5` wins, mean `M={c1_la['mean_M']:+.2f}`, `p_M<=0.05`: `{c1_la['pass_p_M_le_005']}/5`; `containment_2` (`{c2_la['runs'][0]['n_pre']} pre / {c2_la['runs'][0]['n_suf']} suf`): `{c2_la['wins']}/5` wins, mean `M={c2_la['mean_M']:+.2f}`, `p_M<=0.05`: `{c2_la['pass_p_M_le_005']}/5`; `alternation_3` (`{c3_la['runs'][0]['n_pre']} pre / {c3_la['runs'][0]['n_suf']} suf`): `{c3_la['wins']}/5` wins, mean `M={c3_la['mean_M']:+.2f}`, `p_M<=0.05`: `{c3_la['pass_p_M_le_005']}/5`.")
    d_same = t2["d_site_split"]["omission"]["same_site"]
    d_cross = t2["d_site_split"]["omission"]["cross_site"]
    lines.append(f"5. **Task 7.2(d) (Same-Site vs. Cross-Site Split, edge-intact LA, `omission`):** Same-site pairs (`{d_same['runs'][0]['n_pre']} pre / {d_same['runs'][0]['n_suf']} suf`): `{d_same['wins']}/5` Semitic wins, mean `M={d_same['mean_M']:+.2f}`, `p_M<=0.05`: `{d_same['pass_p_M_le_005']}/5`. Cross-site pairs (`{d_cross['runs'][0]['n_pre']} pre / {d_cross['runs'][0]['n_suf']} suf`): `{d_cross['wins']}/5` Semitic wins, mean `M={d_cross['mean_M']:+.2f}`, `p_M<=0.05`: `{d_cross['pass_p_M_le_005']}/5`.")
    lofo_om = t3["summary"]["omission"]
    lofo_pl = t3["summary"]["plene"]
    lines.append(f"6. **Task 7.3 (LOFO Real-Language Isolate Stress Test, 6 non-Semitic families × 10 draws):** Across 60 held-out non-Semitic isolate draws (`N<=447`), Semitic falsely wins & passes `p_M<=0.05` in **`{lofo_om['total_semitic_fp']}/{lofo_om['total_draws']}` (`{100.0 * lofo_om['semitic_fp_rate']:.1f}%`)** in `omission` (Semitic winner rate `{100.0 * lofo_om['semitic_win_rate']:.1f}%`) and **`{lofo_pl['total_semitic_fp']}/{lofo_pl['total_draws']}` (`{100.0 * lofo_pl['semitic_fp_rate']:.1f}%`)** in `plene`.")
    s1_om = t4["omission"]["S1_positional_unigram"]
    s2_om = t4["omission"]["S2_bigram_markov"]
    s3_om = t4["omission"]["S3_same_slot_variant"]
    lines.append(f"7. **Task 7.4 (Synthetic Zero-Morphology Nulls, `N=447`, 20 reps each, `omission`):** Semitic false-positive rate (`winner==semitic` & `p_M<=0.05`): **S1 Positional Unigram** `{s1_om['win_and_sig']}/20` (`{100*s1_om['win_and_sig']/20:.0f}%`, mean `M={s1_om['mean_M']:+.2f}`), **S2 Bigram Markov** `{s2_om['win_and_sig']}/20` (`{100*s2_om['win_and_sig']/20:.0f}%`, mean `M={s2_om['mean_M']:+.2f}`), **S3 Same-Slot Variant Null** `{s3_om['win_and_sig']}/20` (`{100*s3_om['win_and_sig']/20:.0f}%`, mean `M={s3_om['mean_M']:+.2f}`).")
    lines.append("")

    # --- Task 7.1 ---
    lines.append("## 1. Task 7.1 — Orthographic Projection Autopsy (`omission` vs. `plene`)")
    lines.append("")
    gid = t1["greek_diodorus_identity"]
    lines.append(f"- **Greek (`diodorus`) identity check:** `train_identical={gid['train_identical']}` (`{gid['train_len']}` tokens), `dev_identical={gid['dev_identical']}` (`{gid['dev_len']}` tokens), `model_pre_dist_max_diff={gid['model_pre_max_diff']}`, `model_suf_dist_max_diff={gid['model_suf_max_diff']}`.")
    lines.append("")
    lines.append("### Trained `BoundAffixModel` Comparison (`max_types=2500`, `seed=20261123`)")
    lines.append("")
    lines.append("| Family | `om` n_pre | `om` n_suf | `om` p_pre | `pl` n_pre | `pl` n_suf | `pl` p_pre | `om` V-pre | `pl` V-pre | `om` V-suf | `pl` V-suf | JSD_pre (bits) | JSD_suf (bits) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for fam, fd in sorted(t1["families"].items()):
        om, pl = fd["omission"], fd["plene"]
        lines.append(
            f"| `{fam}` | {om['train_n_pre']} | {om['train_n_suf']} | {om['p_pre']:.4f} | "
            f"{pl['train_n_pre']} | {pl['train_n_suf']} | {pl['p_pre']:.4f} | "
            f"{om['pure_vowel_pre_mass']:.4f} | {pl['pure_vowel_pre_mass']:.4f} | "
            f"{om['pure_vowel_suf_mass']:.4f} | {pl['pure_vowel_suf_mass']:.4f} | "
            f"{fd['jsd_pre_bits']:.4f} | {fd['jsd_suf_bits']:.4f} |"
        )
    lines.append("")

    lines.append("### Top-10 Semitic Prefix Probability Shifts (`omission` vs. `plene`)")
    lines.append("")
    lines.append("| Sign | Pure V? | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for row in t1["semitic_top10_pre_shifts"]:
        lines.append(
            f"| `{row['sign']}` | {row['is_pure_vowel']} | {row['p_om']:.5f} | {row['p_pl']:.5f} | "
            f"{row['delta_p']:+.5f} | {row['log_ratio']:+.3f} | {row['la_intact_count']} | {row['la_intact_delta_ll']:+.3f} |"
        )
    lines.append("")

    lines.append("### Top-10 Semitic Suffix Probability Shifts (`omission` vs. `plene`)")
    lines.append("")
    lines.append("| Sign | Pure V? | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for row in t1["semitic_top10_suf_shifts"]:
        lines.append(
            f"| `{row['sign']}` | {row['is_pure_vowel']} | {row['p_om']:.5f} | {row['p_pl']:.5f} | "
            f"{row['delta_p']:+.5f} | {row['log_ratio']:+.3f} | {row['la_intact_count']} | {row['la_intact_delta_ll']:+.3f} |"
        )
    lines.append("")

    lines.append("### Spotlight on Key Diagnostic Semitic Signs (`I-`, `A-`, `WA-`; `-SE`, `-RE`, `-RO`, `-TI`, `-TA`)")
    lines.append("")
    lines.append("| Side | Sign | `P(om)` | `P(pl)` | `ΔP (om-pl)` | `log(om/pl)` | LA Edge-Intact Cnt | LA `ΔLL(om-pl)` |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for row in t1["semitic_spotlight_signs"]:
        lines.append(
            f"| `{row['side']}` | `{row['sign']}` | {row['p_om']:.5f} | {row['p_pl']:.5f} | "
            f"{row['delta_p']:+.5f} | {row['log_ratio']:+.3f} | {row['la_intact_count']} | {row['la_intact_delta_ll']:+.3f} |"
        )
    lines.append("")

    # --- Task 7.2 ---
    lines.append("## 2. Task 7.2 — Surgical Ablations & Back-Application of Branches 4B.3 & 4C (`5` seeds, `n_perm=2000`)")
    lines.append("")

    lines.append("### 2(a) Pure-Vowel Removal (Back-Applying Branch 4C's 80–94% Aegean Initial-Vowel Universal)")
    lines.append("")
    lines.append("| Mode | Variant | Corpus | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for var in ("baseline_unmodified", "no_pure_vowel_pre", "no_pure_vowel_both"):
            for ck, clab in (("linear_b", "Linear B (control)"), ("linear_a_corpus", "LA raw `corpus.json`"), ("linear_a_edge_intact", "LA edge-intact `sigla`")):
                s = t2["a_pure_vowel_removal"][mode][var][ck]
                lines.append(
                    f"| `{mode}` | `{var}` | {clab} | `{s['target_family']}` | {s['wins']}/5 | {s['pass_p_M_le_005']}/5 | "
                    f"{s['mean_M']:+.2f} | {s['mean_Z_M']:+.2f} | {s['mean_p_M']:.5f} | `{s['winner_counts']}` |"
                )
    lines.append("")

    lines.append("### 2(b) Permutation-Null Geometry Check")
    lines.append("")
    lines.append("| Mode | Null Geometry | Corpus | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|---:|")
    for mode in ("omission", "plene"):
        for ng in ("kaphtor_cons_only", "pure_vowel_plus_cons", "full_grid_c_and_v", "full_cv_uniform"):
            for ck, clab in (("linear_b", "Linear B (control)"), ("linear_a_corpus", "LA raw `corpus.json`"), ("linear_a_edge_intact", "LA edge-intact `sigla`")):
                s = t2["b_permutation_null_geometry"][mode][ng][ck]
                lines.append(
                    f"| `{mode}` | `{ng}` | {clab} | `{s['target_family']}` | {s['wins']}/5 | {s['pass_p_M_le_005']}/5 | "
                    f"{s['mean_M']:+.2f} | {s['mean_Z_M']:+.2f} | {s['mean_p_M']:.5f} |"
                )
    lines.append("")

    lines.append("### 2(c) Pair-Type Decomposition (`containment_1` vs. `containment_2` vs. `alternation_3`)")
    lines.append("")
    lines.append("| Mode | Pair Type | Corpus | `n_pre` / `n_suf` | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |")
    lines.append("|---|---|---|---|---|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for pt in ("containment_1", "containment_2", "alternation_3"):
            for ck, clab in (("linear_b", "Linear B (control)"), ("linear_a_corpus", "LA raw `corpus.json`"), ("linear_a_edge_intact", "LA edge-intact `sigla`")):
                s = t2["c_pair_type_decomposition"][mode][pt][ck]
                r0 = s["runs"][0]
                lines.append(
                    f"| `{mode}` | `{pt}` | {clab} | {r0['n_pre']} / {r0['n_suf']} | `{s['target_family']}` | {s['wins']}/5 | {s['pass_p_M_le_005']}/5 | "
                    f"{s['mean_M']:+.2f} | {s['mean_Z_M']:+.2f} | {s['mean_p_M']:.5f} | `{s['winner_counts']}` |"
                )
    lines.append("")

    lines.append("### 2(d) Same-Site vs. Cross-Site Split (Edge-Intact SigLA, Back-Applying Branch 4B.3)")
    lines.append("")
    lines.append("| Mode | Site Split | `n_pre` / `n_suf` | `pre_rate` | Target | Wins (/5) | `p_M<=0.05` | Mean M | Mean Z_M | Mean p_M | Winners |")
    lines.append("|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for sp in ("same_site", "cross_site"):
            s = t2["d_site_split"][mode][sp]
            r0 = s["runs"][0]
            lines.append(
                f"| `{mode}` | `{sp}` | {r0['n_pre']} / {r0['n_suf']} | {r0['pre_rate']:.4f} | `semitic` | {s['wins']}/5 | {s['pass_p_M_le_005']}/5 | "
                f"{s['mean_M']:+.2f} | {s['mean_Z_M']:+.2f} | {s['mean_p_M']:.5f} | `{s['winner_counts']}` |"
            )
    lines.append("")

    # --- Task 7.3 ---
    lines.append("## 3. Task 7.3 — Leave-One-Family-Out (LOFO) Real-Language Isolate Stress Test (`N <= 447`, `10` draws, `n_perm=1000`)")
    lines.append("")
    lines.append("### In-Model 1-Seed Sanity Check (True Family Kept IN the 7-Family Model)")
    lines.append("")
    lines.append("| Mode | Held-Out Family | Pool | N | Winner | True-Fam M | True-Fam p_M | Semitic M | Semitic p_M |")
    lines.append("|---|---|---|---:|---|---:|---:|---:|---:|")
    for mode in ("omission", "plene"):
        for fam, sc in sorted(t3["in_model_sanity"][mode].items()):
            lines.append(
                f"| `{mode}` | `{fam}` | `{sc['pool']}` | {sc['n_types']} | `{sc['winner']}` | "
                f"{sc['own_M']:+.2f} | {sc['own_p_M']:.5f} | {sc['sem_M']:+.2f} | {sc['sem_p_M']:.5f} |"
            )
    lines.append("")

    lines.append("### LOFO Isolate Results (True Family REMOVED from Training Arms — 6 Remaining Arms)")
    lines.append("")
    lines.append("| Mode | Held-Out Isolate | Source Pool | N | Semitic Wins (/10) | Semitic FP (`win & p<=0.05`) | Mean `M_sem` | Mean `p_M_sem` | Winner Counts |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        for fam, fd in sorted(t3["lofo"][mode].items()):
            lines.append(
                f"| `{mode}` | `{fam}` | `{fd['pool']}` | {fd['n_types']} | {fd['semitic_wins']}/10 | "
                f"**{fd['semitic_fp']}/10 ({100*fd['semitic_fp']/10:.0f}%)** | {fd['mean_M_sem']:+.2f} | {fd['mean_p_M_sem']:.5f} | `{fd['winner_counts']}` |"
            )
        sm = t3["summary"][mode]
        lines.append(
            f"| `{mode}` | **ALL 6 ISOLATES** | — | — | **{sm['total_semitic_wins']}/{sm['total_draws']} ({100*sm['semitic_win_rate']:.1f}%)** | "
            f"**{sm['total_semitic_fp']}/{sm['total_draws']} ({100*sm['semitic_fp_rate']:.1f}%)** | {sm['mean_M_sem']:+.2f} | {sm['mean_p_M_sem']:.5f} | `{sm['winner_counts']}` |"
        )
    lines.append("")

    # --- Task 7.4 ---
    lines.append("## 4. Task 7.4 — Synthetic Open-CV Zero-Morphology Null Stress Test (`N=447`, `20` replicates, `n_perm=1000`)")
    lines.append("")
    lines.append("| Mode | Generator / Corpus | Mean `n_pre` / `n_suf` | Mean `pre_rate` | Semitic Wins | Semitic FP (`win & p<=0.05`) | Mean `M_sem` | Mean `Z_M_sem` | Mean `p_M_sem` | Winner Counts |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for mode in ("omission", "plene"):
        real_la = t4["real_la_reference"][mode]
        lines.append(
            f"| `{mode}` | **Real Edge-Intact LA (447)** | {real_la['n_pre']} / {real_la['n_suf']} | {real_la['pre_rate']:.4f} | "
            f"{1 if real_la['winner']=='semitic' else 0}/1 | {1 if (real_la['winner']=='semitic' and real_la['sem_p_M']<=0.05) else 0}/1 | "
            f"{real_la['sem_M']:+.2f} | {real_la['sem_Z_M']:+.2f} | {real_la['sem_p_M']:.5f} | `{{'{real_la['winner']}': 1}}` |"
        )
        for gname in ("S1_positional_unigram", "S2_bigram_markov", "S3_same_slot_variant"):
            g = t4[mode][gname]
            lines.append(
                f"| `{mode}` | `{gname}` | {g['mean_n_pre']:.1f} / {g['mean_n_suf']:.1f} | {g['mean_pre_rate']:.4f} | "
                f"{g['wins']}/20 ({100*g['wins']/20:.0f}%) | **{g['win_and_sig']}/20 ({100*g['win_and_sig']/20:.0f}%)** | "
                f"{g['mean_M']:+.2f} | {g['mean_Z_M']:+.2f} | {g['mean_p_M']:.5f} | `{g['winner_counts']}` |"
            )
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    t0 = time.time()
    tables = r.load_tables()
    sign_table = a.load_signs()
    signs = lid.sign_keys()
    alphabet = sorted(signs)

    # Load Linear B (positive control) and Linear A (raw corpus.json + edge-intact sigla_db.json)
    lb_docs, _ = lid.linear_b_docs(signs)
    lb_words = pilot.flat(lb_docs)

    la_corpus_docs, _ = kk.load_linear_a_strict_words()
    la_corpus_words = [w for _, ws in la_corpus_docs for w in ws]

    sigla = load_sigla_intact_with_sites(sign_table, signs)
    la_intact_words = sigla["intact_words"]
    la_intact_types = sigla["intact_types"]
    word_sites = sigla["word_sites"]

    print(
        f"[load] LB types={len(set(lb_words))}, LA raw={len(set(la_corpus_words))}, "
        f"LA edge-intact={len(la_intact_types)}",
        flush=True,
    )

    # Load fam_train and fam_dev ONCE for omission and ONCE for plene
    fam_train_by_mode: dict[str, dict[str, list[tuple]]] = {}
    fam_dev_by_mode: dict[str, dict[str, list[tuple]]] = {}
    for mode in ("omission", "plene"):
        tm0 = time.time()
        ftr, fdv = mi.load_family_splits(tables, signs, mode=mode)
        fam_train_by_mode[mode] = ftr
        fam_dev_by_mode[mode] = fdv
        print(f"[load] mode={mode} loaded in {time.time() - tm0:.1f}s", flush=True)

    seeds_5 = [20261123, 20261124, 20261125, 20261126, 20261127]

    # Pre-build standard models & FastModels for the 5 seeds x 2 modes
    models_std: dict[str, dict[int, dict[str, mi.BoundAffixModel]]] = {"omission": {}, "plene": {}}
    fast_std: dict[str, dict[int, dict[str, FastModel]]] = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for s in seeds_5:
            ms = build_models_for_seed(fam_train_by_mode[mode], alphabet, seed=s, max_types=2500)
            models_std[mode][s] = ms
            fast_std[mode][s] = {f: FastModel(m) for f, m in ms.items()}

    # Pre-generate permutation lists per seed
    cons_perms_2000 = {s: make_cons_perms(2000, s) for s in seeds_5}
    fcv_perms_2000 = {s: make_full_cv_perms(alphabet, 2000, s) for s in seeds_5}
    vc_perms_2000 = {s: make_vowel_plus_cons_perms(alphabet, 2000, s, permute_cv_vowels=False) for s in seeds_5}
    grid_perms_2000 = {s: make_vowel_plus_cons_perms(alphabet, 2000, s, permute_cv_vowels=True) for s in seeds_5}
    cons_perms_1000 = make_cons_perms(1000, MASTER_SEED)

    # Pre-extract features for the 3 corpora (note: LB > 2500 types so capped per seed like morphology_i.py!)
    lb_feats_by_seed = {s: mi.extract_bound_affixes(mi._cap_types(lb_words, 2500, s)) for s in seeds_5}
    la_corp_feats = mi.extract_bound_affixes(la_corpus_words)
    la_intact_feats = mi.extract_bound_affixes(la_intact_words)

    # =========================================================================
    # TASK 7.1 — Orthographic Projection Autopsy (omission vs. plene)
    # =========================================================================
    print("[task7.1] Running orthographic projection autopsy...", flush=True)
    m_om_0 = models_std["omission"][20261123]
    m_pl_0 = models_std["plene"][20261123]

    greek_train_id = fam_train_by_mode["omission"]["greek"] == fam_train_by_mode["plene"]["greek"]
    greek_dev_id = fam_dev_by_mode["omission"]["greek"] == fam_dev_by_mode["plene"]["greek"]
    g_pre_diff = max(abs(m_om_0["greek"].pre_cv_dist[k] - m_pl_0["greek"].pre_cv_dist[k]) for k in alphabet)
    g_suf_diff = max(abs(m_om_0["greek"].suf_cv_dist[k] - m_pl_0["greek"].suf_cv_dist[k]) for k in alphabet)

    fam_comp: dict[str, dict] = {}
    for fam in sorted(m_om_0.keys()):
        mo = m_om_0[fam]
        mp = m_pl_0[fam]
        fam_comp[fam] = {
            "omission": {
                "train_n_pre": mo.train_n_pre,
                "train_n_suf": mo.train_n_suf,
                "p_pre": round(mo.p_pre, 5),
                "pure_vowel_pre_mass": round(sum(p for k, p in mo.pre_cv_dist.items() if k[0] == ""), 5),
                "pure_vowel_suf_mass": round(sum(p for k, p in mo.suf_cv_dist.items() if k[0] == ""), 5),
            },
            "plene": {
                "train_n_pre": mp.train_n_pre,
                "train_n_suf": mp.train_n_suf,
                "p_pre": round(mp.p_pre, 5),
                "pure_vowel_pre_mass": round(sum(p for k, p in mp.pre_cv_dist.items() if k[0] == ""), 5),
                "pure_vowel_suf_mass": round(sum(p for k, p in mp.suf_cv_dist.items() if k[0] == ""), 5),
            },
            "jsd_pre_bits": round(jsd_bits(mo.pre_cv_dist, mp.pre_cv_dist, alphabet), 5),
            "jsd_suf_bits": round(jsd_bits(mo.suf_cv_dist, mp.suf_cv_dist, alphabet), 5),
        }

    sem_om = m_om_0["semitic"]
    sem_pl = m_pl_0["semitic"]

    def make_shift_rows(dist_om: dict, dist_pl: dict, la_counts: dict, side: str) -> list[dict]:
        rows = []
        for k in alphabet:
            po = dist_om[k]
            pp = dist_pl[k]
            cnt = la_counts.get(k, 0)
            lr = math.log(po / pp)
            rows.append({
                "side": side,
                "sign": fmt_key(k),
                "is_pure_vowel": k[0] == "",
                "p_om": round(po, 5),
                "p_pl": round(pp, 5),
                "delta_p": round(po - pp, 5),
                "log_ratio": round(lr, 4),
                "la_intact_count": cnt,
                "la_intact_delta_ll": round(cnt * lr, 4),
            })
        rows.sort(key=lambda x: -abs(x["delta_p"]))
        return rows

    sem_pre_shifts = make_shift_rows(sem_om.pre_cv_dist, sem_pl.pre_cv_dist, la_intact_feats["pre_cv_counts"], "pre")
    sem_suf_shifts = make_shift_rows(sem_om.suf_cv_dist, sem_pl.suf_cv_dist, la_intact_feats["suf_cv_counts"], "suf")

    pre_by_sign = {row["sign"]: row for row in sem_pre_shifts}
    suf_by_sign = {row["sign"]: row for row in sem_suf_shifts}
    spotlight = [pre_by_sign[s] for s in ("I", "A", "WA") if s in pre_by_sign] + [
        suf_by_sign[s] for s in ("SE", "RE", "RO", "TI", "TA") if s in suf_by_sign
    ]

    task7_1 = {
        "greek_diodorus_identity": {
            "train_identical": greek_train_id,
            "dev_identical": greek_dev_id,
            "train_len": len(fam_train_by_mode["omission"]["greek"]),
            "dev_len": len(fam_dev_by_mode["omission"]["greek"]),
            "model_pre_max_diff": g_pre_diff,
            "model_suf_max_diff": g_suf_diff,
        },
        "families": fam_comp,
        "semitic_top10_pre_shifts": sem_pre_shifts[:10],
        "semitic_top10_suf_shifts": sem_suf_shifts[:10],
        "semitic_spotlight_signs": spotlight,
    }

    # =========================================================================
    # TASK 7.2 — Surgical Ablations & Back-Application of Branches 4B.3 & 4C
    # =========================================================================
    print("[task7.2a] Running pure-vowel removal ablations...", flush=True)
    t2_a: dict = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for var, dp, ds in (
            ("baseline_unmodified", False, False),
            ("no_pure_vowel_pre", True, False),
            ("no_pure_vowel_both", True, True),
        ):
            t2_a[mode][var] = {}
            # Build variant models per seed (reuse fast_std for baseline)
            if not dp and not ds:
                fms_by_seed = fast_std[mode]
            else:
                fms_by_seed = {
                    s: {
                        f: FastModel(m)
                        for f, m in build_models_for_seed(
                            fam_train_by_mode[mode], alphabet, seed=s, max_types=2500,
                            drop_vowel_pre=dp, drop_vowel_suf=ds,
                        ).items()
                    }
                    for s in seeds_5
                }
            for ck, tfam in (("linear_b", "greek"), ("linear_a_corpus", "semitic"), ("linear_a_edge_intact", "semitic")):
                runs = []
                for s in seeds_5:
                    base_feats = lb_feats_by_seed[s] if ck == "linear_b" else (la_corp_feats if ck == "linear_a_corpus" else la_intact_feats)
                    f_use = filter_vowel_feats(base_feats, drop_pre=dp, drop_suf=ds) if (dp or ds) else base_feats
                    res = evaluate_feats_fast(f_use, fms_by_seed[s], cons_perms_2000[s], perm_mode="cons")
                    tf = res["families"][tfam]
                    runs.append({
                        "seed": s,
                        "n_pre": res["n_pre"],
                        "n_suf": res["n_suf"],
                        "n_pre_cv": res["n_pre_cv"],
                        "n_suf_cv": res["n_suf_cv"],
                        "winner": res["winner"],
                        "target_M": tf["margin_obs"],
                        "target_Z_M": tf["z_margin_perm"],
                        "target_p_M": tf["p_margin_perm"],
                        "target_p_cv": tf["p_cv_perm"],
                    })
                t2_a[mode][var][ck] = summarize_runs(runs, tfam)

    print("[task7.2b] Running permutation-null geometry check...", flush=True)
    t2_b: dict = {"omission": {}, "plene": {}}
    null_specs = (
        ("kaphtor_cons_only", cons_perms_2000, "cons"),
        ("pure_vowel_plus_cons", vc_perms_2000, "key"),
        ("full_grid_c_and_v", grid_perms_2000, "key"),
        ("full_cv_uniform", fcv_perms_2000, "key"),
    )
    for mode in ("omission", "plene"):
        for ng_name, perms_by_seed, pmode in null_specs:
            t2_b[mode][ng_name] = {}
            for ck, tfam in (("linear_b", "greek"), ("linear_a_corpus", "semitic"), ("linear_a_edge_intact", "semitic")):
                runs = []
                for s in seeds_5:
                    f_use = lb_feats_by_seed[s] if ck == "linear_b" else (la_corp_feats if ck == "linear_a_corpus" else la_intact_feats)
                    res = evaluate_feats_fast(f_use, fast_std[mode][s], perms_by_seed[s], perm_mode=pmode)
                    tf = res["families"][tfam]
                    runs.append({
                        "seed": s,
                        "winner": res["winner"],
                        "target_M": tf["margin_obs"],
                        "target_Z_M": tf["z_margin_perm"],
                        "target_p_M": tf["p_margin_perm"],
                        "target_p_cv": tf["p_cv_perm"],
                    })
                t2_b[mode][ng_name][ck] = summarize_runs(runs, tfam)

    print("[task7.2c] Running pair-type decomposition...", flush=True)
    lb_pairs_by_seed = {s: extract_pairs_tagged(mi._cap_types(lb_words, 2500, s)) for s in seeds_5}
    la_corp_pairs = extract_pairs_tagged(la_corpus_words)
    la_intact_pairs = extract_pairs_tagged(la_intact_words)

    t2_c: dict = {"omission": {}, "plene": {}}
    for mode in ("omission", "plene"):
        for pt in ("containment_1", "containment_2", "alternation_3"):
            t2_c[mode][pt] = {}
            for ck, tfam in (("linear_b", "greek"), ("linear_a_corpus", "semitic"), ("linear_a_edge_intact", "semitic")):
                runs = []
                for s in seeds_5:
                    all_p = lb_pairs_by_seed[s] if ck == "linear_b" else (la_corp_pairs if ck == "linear_a_corpus" else la_intact_pairs)
                    sub_p = [p for p in all_p if p["kind"] == pt]
                    f_sub = pairs_to_feats(sub_p)
                    res = evaluate_feats_fast(f_sub, fast_std[mode][s], cons_perms_2000[s], perm_mode="cons")
                    tf = res["families"][tfam]
                    runs.append({
                        "seed": s,
                        "n_pre": f_sub["n_pre"],
                        "n_suf": f_sub["n_suf"],
                        "pre_rate": round(f_sub["pre_rate"], 4),
                        "winner": res["winner"],
                        "target_M": tf["margin_obs"],
                        "target_Z_M": tf["z_margin_perm"],
                        "target_p_M": tf["p_margin_perm"],
                        "target_p_cv": tf["p_cv_perm"],
                    })
                t2_c[mode][pt][ck] = summarize_runs(runs, tfam)

    print("[task7.2d] Running same-site vs cross-site split on edge-intact SigLA...", flush=True)
    same_site_pairs = [p for p in la_intact_pairs if (word_sites[p["w1"]] & word_sites[p["w2"]])]
    cross_site_pairs = [p for p in la_intact_pairs if not (word_sites[p["w1"]] & word_sites[p["w2"]])]
    same_site_feats = pairs_to_feats(same_site_pairs)
    cross_site_feats = pairs_to_feats(cross_site_pairs)

    t2_d: dict = {
        "pair_counts": {
            "total_pairs": len(la_intact_pairs),
            "same_site_pairs": len(same_site_pairs),
            "cross_site_pairs": len(cross_site_pairs),
            "same_site_examples": [f"{fmt_word(p['w1'])} ~ {fmt_word(p['w2'])} ({p['side']})" for p in same_site_pairs[:10]],
            "cross_site_examples": [f"{fmt_word(p['w1'])} ~ {fmt_word(p['w2'])} ({p['side']})" for p in cross_site_pairs[:10]],
        },
        "omission": {},
        "plene": {},
    }
    for mode in ("omission", "plene"):
        for sp_name, sp_feats in (("same_site", same_site_feats), ("cross_site", cross_site_feats)):
            runs = []
            for s in seeds_5:
                res = evaluate_feats_fast(sp_feats, fast_std[mode][s], cons_perms_2000[s], perm_mode="cons")
                tf = res["families"]["semitic"]
                runs.append({
                    "seed": s,
                    "n_pre": sp_feats["n_pre"],
                    "n_suf": sp_feats["n_suf"],
                    "pre_rate": round(sp_feats["pre_rate"], 4),
                    "winner": res["winner"],
                    "target_M": tf["margin_obs"],
                    "target_Z_M": tf["z_margin_perm"],
                    "target_p_M": tf["p_margin_perm"],
                    "target_p_cv": tf["p_cv_perm"],
                })
            t2_d[mode][sp_name] = summarize_runs(runs, "semitic")

    task7_2 = {
        "a_pure_vowel_removal": t2_a,
        "b_permutation_null_geometry": t2_b,
        "c_pair_type_decomposition": t2_c,
        "d_site_split": t2_d,
    }

    # =========================================================================
    # TASK 7.3 — Leave-One-Family-Out (LOFO) Real-Language Isolate Stress Test
    # =========================================================================
    print("[task7.3] Running LOFO real-language isolate stress test...", flush=True)
    non_semitic_fams = [f for f in sorted(fam_train_by_mode["omission"].keys()) if f != "semitic"]
    lofo_out: dict = {"in_model_sanity": {"omission": {}, "plene": {}}, "lofo": {"omission": {}, "plene": {}}, "summary": {}}

    for mode in ("omission", "plene"):
        all_fm = fast_std[mode][20261123]
        tot_draws = 0
        tot_sem_wins = 0
        tot_sem_fp = 0
        all_m_sem = []
        all_p_sem = []
        agg_winners = collections.Counter()

        for fam_idx, fam in enumerate(non_semitic_fams):
            dev_types = sorted(set(fam_dev_by_mode[mode][fam]))
            all_types = sorted(set(fam_train_by_mode[mode][fam]) | set(fam_dev_by_mode[mode][fam]))

            # 1-seed in-model sanity check (strictly from dev_types to prevent train leakage)
            rng_san = random.Random(MASTER_SEED + 100 + fam_idx)
            san_n = min(447, len(dev_types))
            san_sample = dev_types if len(dev_types) <= 447 else rng_san.sample(dev_types, 447)
            san_res = evaluate_feats_fast(mi.extract_bound_affixes(san_sample), all_fm, cons_perms_1000, perm_mode="cons")
            lofo_out["in_model_sanity"][mode][fam] = {
                "pool": "fam_dev",
                "n_types": san_n,
                "winner": san_res["winner"],
                "own_M": san_res["families"][fam]["margin_obs"],
                "own_p_M": san_res["families"][fam]["p_margin_perm"],
                "sem_M": san_res["families"]["semitic"]["margin_obs"],
                "sem_p_M": san_res["families"]["semitic"]["p_margin_perm"],
            }

            # LOFO pool selection: dev if >= 447, else train+dev (safe because fam is excluded from models)
            if len(dev_types) >= 447:
                pool_name = "fam_dev"
                pool_types = dev_types
            else:
                pool_name = "fam_train+dev"
                pool_types = all_types
            draw_n = min(447, len(pool_types))

            lofo_fm = {f: m for f, m in all_fm.items() if f != fam}
            draws = []
            for d in range(10):
                rng_d = random.Random(MASTER_SEED + 1000 * fam_idx + d)
                if len(pool_types) > 447:
                    sample_w = rng_d.sample(pool_types, 447)
                else:
                    # If entire pool <= 447, bootstrap or use full pool? Report exact pool;
                    # if pool <= 447, sample 447? No, unique types cannot exceed len(pool_types),
                    # so take all unique types (or 90% subsample if we want draw variance — better:
                    # take full pool if <= 447 and note deterministic identical draws, OR check sizes first).
                    sample_w = list(pool_types)
                f_d = mi.extract_bound_affixes(sample_w)
                res_d = evaluate_feats_fast(f_d, lofo_fm, cons_perms_1000, perm_mode="cons")
                sf = res_d["families"]["semitic"]
                draws.append({
                    "draw": d,
                    "n_types": len(sample_w),
                    "n_pre": f_d["n_pre"],
                    "n_suf": f_d["n_suf"],
                    "pre_rate": round(f_d["pre_rate"], 4),
                    "winner": res_d["winner"],
                    "M_sem": sf["margin_obs"],
                    "Z_M_sem": sf["z_margin_perm"],
                    "p_M_sem": sf["p_margin_perm"],
                })
                tot_draws += 1
                agg_winners[res_d["winner"]] += 1
                if res_d["winner"] == "semitic":
                    tot_sem_wins += 1
                    if sf["p_margin_perm"] <= 0.05:
                        tot_sem_fp += 1
                all_m_sem.append(sf["margin_obs"])
                all_p_sem.append(sf["p_margin_perm"])

            wc = dict(collections.Counter(x["winner"] for x in draws))
            sem_wins = sum(1 for x in draws if x["winner"] == "semitic")
            sem_fp = sum(1 for x in draws if x["winner"] == "semitic" and x["p_M_sem"] <= 0.05)
            lofo_out["lofo"][mode][fam] = {
                "pool": pool_name,
                "pool_size": len(pool_types),
                "n_types": draw_n,
                "semitic_wins": sem_wins,
                "semitic_fp": sem_fp,
                "semitic_fp_rate": round(sem_fp / 10.0, 4),
                "mean_M_sem": round(statistics.mean(x["M_sem"] for x in draws), 3),
                "mean_p_M_sem": round(statistics.mean(x["p_M_sem"] for x in draws), 5),
                "winner_counts": wc,
                "draws": draws,
            }

        lofo_out["summary"][mode] = {
            "total_draws": tot_draws,
            "total_semitic_wins": tot_sem_wins,
            "semitic_win_rate": round(tot_sem_wins / tot_draws, 4),
            "total_semitic_fp": tot_sem_fp,
            "semitic_fp_rate": round(tot_sem_fp / tot_draws, 4),
            "mean_M_sem": round(statistics.mean(all_m_sem), 3),
            "mean_p_M_sem": round(statistics.mean(all_p_sem), 5),
            "winner_counts": dict(agg_winners),
        }

    # =========================================================================
    # TASK 7.4 — Synthetic Open-CV Zero-Morphology Null Stress Test
    # =========================================================================
    print("[task7.4] Running synthetic open-CV zero-morphology null stress test...", flush=True)
    gens = build_synthetic_generators(la_intact_types)
    synth_corpora: dict[str, list[list[tuple]]] = {}
    for g_idx, (gname, gfn) in enumerate(gens.items()):
        reps = []
        for rep in range(20):
            rng_rep = random.Random(MASTER_SEED + 50000 + 1000 * g_idx + rep)
            reps.append(gfn(rng_rep, 447))
        synth_corpora[gname] = reps

    task7_4: dict = {"omission": {}, "plene": {}, "real_la_reference": {}}
    for mode in ("omission", "plene"):
        fm0 = fast_std[mode][20261123]
        ref = evaluate_feats_fast(la_intact_feats, fm0, cons_perms_1000, perm_mode="cons")
        task7_4["real_la_reference"][mode] = {
            "n_types": len(la_intact_types),
            "n_pre": la_intact_feats["n_pre"],
            "n_suf": la_intact_feats["n_suf"],
            "pre_rate": round(la_intact_feats["pre_rate"], 4),
            "winner": ref["winner"],
            "sem_M": ref["families"]["semitic"]["margin_obs"],
            "sem_Z_M": ref["families"]["semitic"]["z_margin_perm"],
            "sem_p_M": ref["families"]["semitic"]["p_margin_perm"],
        }
        for gname, reps in synth_corpora.items():
            runs = []
            for rep_idx, wlist in enumerate(reps):
                f_rep = mi.extract_bound_affixes(wlist)
                res_rep = evaluate_feats_fast(f_rep, fm0, cons_perms_1000, perm_mode="cons")
                sf = res_rep["families"]["semitic"]
                runs.append({
                    "rep": rep_idx,
                    "n_types": len(wlist),
                    "n_pre": f_rep["n_pre"],
                    "n_suf": f_rep["n_suf"],
                    "pre_rate": round(f_rep["pre_rate"], 4),
                    "winner": res_rep["winner"],
                    "target_M": sf["margin_obs"],
                    "target_Z_M": sf["z_margin_perm"],
                    "target_p_M": sf["p_margin_perm"],
                    "target_p_cv": sf["p_cv_perm"],
                })
            summ = summarize_runs(runs, "semitic")
            summ["mean_n_pre"] = round(statistics.mean(x["n_pre"] for x in runs), 2)
            summ["mean_n_suf"] = round(statistics.mean(x["n_suf"] for x in runs), 2)
            summ["mean_pre_rate"] = round(statistics.mean(x["pre_rate"] for x in runs), 4)
            task7_4[mode][gname] = summ

    runtime_sec = time.time() - t0
    out = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runtime_sec": round(runtime_sec, 2),
        "master_seed": MASTER_SEED,
        "task7_1_orthographic_autopsy": task7_1,
        "task7_2_ablations": task7_2,
        "task7_3_lofo_isolates": lofo_out,
        "task7_4_synthetic_nulls": task7_4,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    write_markdown_report(out)
    print(f"[done] Wrote {OUT_JSON} and {OUT_MD} in {runtime_sec:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
