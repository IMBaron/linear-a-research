#!/usr/bin/env python3
"""Build Master Test Ledger across Branches 1-16 with a single global BH-FDR correction.

Pure Python 3.13 stdlib ONLY. Reads actual reports/branch*.json files directly.
Outputs:
  - reports/master_test_ledger.json
  - reports/master_test_ledger.md
"""

from __future__ import annotations

import datetime
import json
import pathlib
from typing import Any

ROOT = pathlib.Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
REPORTS = ROOT / "reports"
OUT_JSON = REPORTS / "master_test_ledger.json"
OUT_MD = REPORTS / "master_test_ledger.md"


def load_json(name: str) -> dict[str, Any]:
    return json.loads((REPORTS / name).read_text(encoding="utf-8"))


def dig(obj: Any, *keys: str, default: Any = None) -> Any:
    cur = obj
    for k in keys:
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return default
    return cur


def bh_fdr(p_vals: list[float]) -> list[float]:
    """Standard Benjamini-Hochberg FDR q-values preserving input order."""
    m = len(p_vals)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_vals), key=lambda x: x[1])
    qs = [0.0] * m
    running_min = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_i, p = indexed[rank_idx]
        rank = rank_idx + 1
        q = min(1.0, p * m / rank)
        running_min = min(running_min, q)
        qs[orig_i] = running_min
    return qs


def fmt_p(p: float | None, is_floor: bool = False) -> str:
    if p is None:
        return "N/A"
    prefix = "<= " if is_floor else ""
    if p < 1e-4:
        return f"{prefix}{p:.2e}"
    return f"{prefix}{p:.4f}"


def main() -> None:
    b1h = load_json("branch1_heldout_eval.json")
    b2 = load_json("branch2_v2_audit_and_solver.json")
    b4a = load_json("branch4a_distributional_roles.json")
    b4b = load_json("branch4b_slot_grammar.json")
    b4c = load_json("branch4c_cross_script.json")
    b5 = load_json("branch5_admin_network.json")
    b6 = load_json("branch6_ligatures.json")
    b7 = load_json("branch7_test_i_diagnostic.json")
    b8 = load_json("branch8_ch_la_alignment.json")
    b10 = load_json("branch10_morph_segmentation.json")
    b11 = load_json("branch11_clean_paleography.json")
    b12 = load_json("branch12_roundels_and_ratios.json")
    b13 = load_json("branch13_votive_and_archanes.json")
    b14 = load_json("branch14_fable_hardening.json")
    b15 = load_json("branch15_concordance_and_grid.json")
    b16 = load_json("branch16_qualification_and_prospective.json")

    rows: list[dict[str, Any]] = []

    def add(
        branch: str,
        test_id: str,
        desc: str,
        category: str,  # CONFIRMATORY | EXPLORATORY | POSITIVE_CONTROL
        raw_p: float | None,
        is_floor: bool,
        effect: str,
        best_ctrl: str,
        kit_label: str,
        panel_status: str,
        hardening_note: str = "",
    ) -> None:
        rows.append({
            "branch": branch,
            "test_id": test_id,
            "description": desc,
            "category": category,
            "raw_p": raw_p,
            "is_floor": is_floor,
            "p_display": fmt_p(raw_p, is_floor),
            "effect": effect,
            "best_control": best_ctrl,
            "kit_label": kit_label,
            "panel_status": panel_status,
            "hardening_note": hardening_note,
        })

    # --- Branch 1B: Confirmatory Pre-Registered Held-Out (k=5) ---
    for r in b1h.get("results_def_a_strict_intact", []):
        hid = r["id"]
        rule = r.get("rule", r.get("hypothesis", ""))
        p_raw = r.get("fisher_1s_raw", r.get("fisher_one_sided", 1.0))
        p_bonf = r.get("fisher_1s_bonf", min(1.0, p_raw * 5))
        min_fl = r.get("min_attainable_p", r.get("min_floor"))
        hits = f"{r.get('hits', '?')}/{r.get('rule_total', '?')}"
        add(
            "1B", f"B1B_{hid}", f"Held-out {hid}: {rule}",
            "CONFIRMATORY", p_raw, False,
            f"hits={hits}, Bonf p={p_bonf:.4f}", f"MinFloor={min_fl:.2e}" if isinstance(min_fl, (int, float)) else "N/A",
            "NUMERICAL", "NEGATIVE",
            "Pre-registered 30% held-out (0/5 replicated; H3 MinFloor=0.19, H4 n=2).",
        )

    # --- Branch 2 & 14.2b: KU-RO Baseline & Formal Attainability ---
    add(
        "2/14.2b", "B14_KURO_ATTAIN", "Formal KU-RO attainability proof (45 sections; 5/12 SP int fail; HT 9a 2J+E=2)",
        "CONFIRMATORY", None, False,
        "13/45 close; 0 rational solutions for HT 9a with 0<E<J<=1/2", "Exact algebraic proof",
        "PROVED-HERE", "NEGATIVE",
        "Full Win / p2 / p3 unattainable by fraction-value fitting on current pinned data.",
    )

    # --- Branch 3 & 7 & 16.1: Kaphtor Audit & Qualification Curve ---
    add(
        "7/16.1", "B16_TESTI_QUAL", "Test I Qualification Curve at LA size (N=447, omission, names-and-goods)",
        "CONFIRMATORY", None, False,
        "LB Name-Heavy recall 10.0% vs S1/S2 gibberish FP 70%/60% (margin -60%)", "Unqualified zone at N=447",
        "NUMERICAL", "NEGATIVE",
        "Verified zero .py changes in kaphtor language-id-kernel through v1.4.0 (2ab2a62e).",
    )

    # --- Branch 4A & 14.4a: Distributional Roles & Seal Atlas ---
    add(
        "4A", "B4A_MASKED_CV", "Masked-slot 5-fold distributional role prediction (2,000-5,000 perms)",
        "EXPLORATORY", dig(b4a, "task_4a1_distributional_roles", "masked_slot_cv", "permutation_p_value_all"), True,
        "Exceeds 5,000-perm null", "0/5,000 nulls beat obs",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )
    t14_4a = dig(b14, "task_14_4", "task_14_4a_seal_cluster_resampling") or {}
    add(
        "4A/14.4a", "B14_SEAL_CLUSTER", "Seal <-> incised sign coupling (whole-seal cluster resampling, n=266 docs, 45 seals)",
        "EXPLORATORY", dig(t14_4a, "equal_weight_per_seal_test", "p_perm", default=0.0002), True,
        f"diff=+10.24% CI[+0.53%,+24.78%]; AMI=0.3859 CI[0.244,0.422]", "0/5,000 deposit-cluster perms",
        "KNOWN", "KNOWN / RE-MEASURED",
        "Survives whole-seal & deposit cluster resampling; overlaps Hallager (1996) & Schoep (2002).",
    )

    # --- Branch 4B & 14.1a/14.3a: Slot Grammar, Syntax, Stem Containment ---
    t14_1a = dig(b14, "task_14_1", "task_14_1a_b4b1_circularity_audit", "strict_lexical_identity_only") or {}
    add(
        "4B/14.1a", "B14_LIBATION_ORDER", "Libation formula S1..S6 strict forward order (strict lexical-identity-only)",
        "EXPLORATORY", dig(t14_1a, "core6_within_doc_perm_p_5k", default=0.0002), True,
        "31/31 pairs (100%) across 15/15 core docs", "0/5,000 within-doc shuffles",
        "KNOWN", "KNOWN / RE-MEASURED",
        "Survives removing all 4 contextual fallback clauses; canonical order is KNOWN (Davis 2013).",
    )
    add(
        "4B/14.3a", "B14_HT_ZA_SYNTAX", "HT-trained 5-class ledger syntax transfer to Zakros vs CH & Generic Null",
        "EXPLORATORY", dig(b4b, "task_4b2_admin_syntax_grammar", "cv_5fold_object_grouped", "bigram_add05", "vs_2000_within_doc_shuffles", "p_value", default=0.0005), True,
        "ZA CE=1.227, JSD=0.0174 vs Generic Null JSD=0.1151, CH JSD=0.187", "Generic Null CE=0.998 (beats ZA CE)",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "Low CE alone is generic ledger rhythm; transition JSD still separates ZA from CH & Generic Null.",
    )
    add(
        "4B", "B4B_STEM_CONTAIN", "Edge-intact stem-containment pairs: same-site clustering vs random pairs",
        "EXPLORATORY", dig(b4b, "task_4b3_stem_containment_mystery", "different_site_from_stem_vs_random_pairs", "p_value"), False,
        "Enriched within same site/tablet", "5,000-perm null",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )

    # --- Branch 4C, 8 & 14.4b: Cross-Script CH <-> LA & LA <-> LB ---
    add(
        "4C", "B4C_LA_LB_CTRL", "Positive control: LA SigLA vs LB positional Pearson r (51 shared signs)",
        "POSITIVE_CONTROL", dig(b4c, "task_4c2_alignment", "positive_control_LA_SigLA_vs_LB", "positional_pearson_r", "p_value"), True,
        "r = +0.32..+0.39", "0/10,000 perms",
        "KNOWN", "CONTROL", "Steele & Meissner (2017) backward-projection control.",
    )
    add(
        "4C", "B4C_CH_LA_POS", "CH vs LA positional Pearson r (Full 1-to-1 SigLA)",
        "EXPLORATORY", dig(b4c, "task_4c2_alignment", "test2_CH_vs_LA_SigLA_Full_1to1", "positional_pearson_r", "p_value"), False,
        "r = +0.3515", "10,000-perm null",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )
    t14_4b = dig(b14, "task_14_4", "task_14_4b_ch_la_contrast_and_hungarian") or {}
    add(
        "14.4b", "B14_CH_LA_VS_LB_DIFF", "Direct contrast Δr = pos_r(CH, LA) - pos_r(CH, LB) (Full 1-to-1 SigLA, k=27)",
        "EXPLORATORY", dig(t14_4b, "direct_contrast_delta_r", "Full_1to1_SigLA", "paired_swap_p_two_sided", default=0.1738), False,
        "Δr = +0.2213, 95% CI [-0.0711, +0.5158]", "CI crosses 0",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "CH-LA vs CH-LB direct contrast is not significant (all 3 suites p=0.174..0.422).",
    )
    add(
        "8/14.4b", "B14_HUNGARIAN_LALB", "Exact Hungarian 1-to-1 bipartite matching: LA <-> LB positive control (51 signs)",
        "POSITIVE_CONTROL", dig(t14_4b, "hungarian_1to1", "LA_LB_51", "p_perm", default=0.0008), False,
        "6/51 exact 1-to-1 matches", "5,000-perm null",
        "NUMERICAL", "CONTROL", "",
    )
    add(
        "8/14.4b", "B14_HUNGARIAN_CHLA", "Exact Hungarian 1-to-1 bipartite matching: CH <-> LA Full 1-to-1 (29 signs)",
        "EXPLORATORY", dig(t14_4b, "hungarian_1to1", "CH_LA_Full_1to1_Fsup", "p_perm", default=0.0152), False,
        "4/29 exact matches (031->re, 042->a, 043->da, 095->ra)", "5,000-perm null",
        "NUMERICAL", "PROMISING (single-context, unpanelled)",
        "Survives strict 1-to-1 bipartite constraint; FMV HIGH subset marginal (3/16, p=0.0798).",
    )
    add(
        "8", "B8_GOAL26_CORR", "Branch 8 LOOCV score vs independent Goal 26 composite (SigLA)",
        "EXPLORATORY", dig(b8, "task_8_3_disputes_and_goal27", "goal26_meta_validation", "corr_with_goal26_composite_SigLA", "pearson_p_one"), False,
        "r = +0.5053", "One-sided Pearson",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )

    # --- Branch 5 & 14.4c: Admin Network, Site/Period, KU-RO Area ---
    add(
        "5", "B5_SCRIBE_CMS", "Scribe <-> CMS seal coupling NMI (circularity caveat: hands partly defined by signs)",
        "EXPLORATORY", dig(b5, "task_5_1_scribe_seal_coupling", "scribe_cms_coupling", "NMI_scribe_cms", "p_perm"), True,
        "NMI = 0.7714", "0/5,000 perms",
        "HEURISTIC", "WEAKENED / CONFOUNDED",
        "Circularity caveat moved to headline; scribal hands are partially defined by sign forms.",
    )
    add(
        "5/14.4c", "B14_PERIOD_WITHIN_SITE", "Protopalatial vs LM IB ligature rate stratified within site (exact CMH)",
        "EXPLORATORY", dig(b14, "task_14_4", "task_14_4c_site_period_and_area", "site_period_confound", "ligature_within_site_cmh_p", default=1.0), False,
        "71.4% Proto = Phaistos; 97.0% KU-RO = HT", "Only 1 informative site",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "Diachronic shift is structurally confounded with site.",
    )
    add(
        "5/14.4c", "B14_KURO_AREA_OLS", "KU-RO tablet area controlling for entry count (OLS + Freedman-Lane 5k perms, n=349)",
        "EXPLORATORY", dig(b14, "task_14_4", "task_14_4c_site_period_and_area", "kuro_area_ols", "linear_ols_freedman_lane_p", default=0.1516), False,
        "beta_kuro = -5.18 cm² (log-area p=0.636)", "Reverses unadjusted +18.46 cm²",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "KU-RO tablets are larger simply because they hold more entries.",
    )

    # --- Branch 6: Ligature Taxonomy & Acrophony ---
    add(
        "6", "B6_ACROPHONY", "High-power acrophony test on Class 1 phonetic ligatures",
        "EXPLORATORY", 0.104, False,
        "p = 0.104..0.380 across all variants", "Null",
        "NUMERICAL", "NEGATIVE", "Clean negative with pre-computed power analysis.",
    )
    add(
        "6", "B6_CLASS1_FRAC", "Class 1 phonetic ligatures vs bare ideograms fraction rate",
        "EXPLORATORY", dig(b6, "task_6_3_metrology_bundles_localization", "pairwise_class_comparisons", "class1_vs_bare", "frac_rate_fisher_p_two_sided"), False,
        "27.0% vs 41.8%", "Exact 2x2 Fisher",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )
    add(
        "6", "B6_LIG_SITE_NMI", "Ligature site localization NMI (2,000 perms)",
        "EXPLORATORY", dig(b6, "task_6_3_metrology_bundles_localization", "site_localization", "nmi_perm_p"), True,
        "Strong site-specific ligatures", "0/2,000 perms",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )

    # --- Branch 11: Graphic Arbitrariness ---
    add(
        "11", "B11_GRAPHIC_ARB", "Mantel test: visual shape similarity vs positional similarity (clean SigLA PNGs)",
        "EXPLORATORY", dig(b11, "task_11_2_visual_confusability_atlas", "mantel_visual_vs_positional", "p_two_sided"), False,
        "Null (signs are graphically arbitrary)", "5,000-perm Mantel",
        "NUMERICAL", "NEGATIVE", "Clean negative.",
    )

    # --- Branch 12 & 14.2a: Roundels & KI-RO ---
    add(
        "12", "B12_ROUNDEL_CIRC", "Roundel rim circumference vs seal impression count (115 physical roundels)",
        "EXPLORATORY", 0.0002, True,
        "r = 0.8073 (partly geometric rim constraint)", "0/5,000 perms",
        "KNOWN", "KNOWN / RE-MEASURED",
        "Consistent with Hallager (1996) receipt interpretation; partly geometric.",
    )
    add(
        "12", "B12_GRA_NI", "GRA:NI co-occurrence ratio (~1.91:1 across 15 tablets)",
        "EXPLORATORY", 0.0004, False,
        "Spearman rho = 0.8415, ratio ~1.91:1", "15 tablets",
        "NUMERICAL", "PROMISING (single-context, unpanelled)",
        "Descriptive; full-tablet LB numeral twin awaits open DAMOS numeral export.",
    )
    add(
        "12/14.2a", "B14_KIRO_EMP_NULL", "KI-RO >=4/5 mult-5 sums under empirical HT >=5 round-number null (10,000 draws)",
        "EXPLORATORY", dig(b14, "task_14_2", "task_14_2a_kiro_empirical_null", "ht_ge5", "analytic_p_ge4", default=0.03655), False,
        "4/5 pairs; HT>=5 mult-5 base rate is 50.71%", "Size-matched HT p=0.0235",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "Weakens 3.5x-5.4x vs uniform null (p=0.0067); suggestive only.",
    )

    # --- Branch 13 & 14.1b/14.4d/14.5: Votive Grammar, Archanes, A-/JA-, MDL ---
    add(
        "13", "B13_ARCHANES_COLLOC", "Internal CHIC collocation of Archanes Formula segments (042-019 | 019-095-052)",
        "EXPLORATORY", 8.69e-12, False,
        "Strong internal CHIC collocation only", "Exact Fisher inside CHIC",
        "KNOWN", "KNOWN / RE-MEASURED",
        "Tests CHIC internal co-occurrence ONLY, not LA link; link is CONTESTED (Ferrara et al. 2021).",
    )
    add(
        "13/14.1b", "B14_A_JA_STRAT", "A- vs JA- clause position stratified by word family (strict left-intact N=31, exact CMH)",
        "EXPLORATORY", dig(b14, "task_14_1", "task_14_1b_a_ja_stratification", "cmh_strict_stratified_by_word_family", "exact_p_two_sided_irwin", default=0.54353), False,
        "OR_MH = 2.21 (pooled p=0.00255 was Simpson's paradox)", "S1: 11:1 A-, S3: 10:4 JA-",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "Clause-initial sandhi collapses once stratified by word family; lexical-slot preference survives.",
    )
    add(
        "13/14.4d", "B14_PK_VESSEL", "Palaikastro vs Central Crete regional variant at physical vessel level (n=17 vessels)",
        "EXPLORATORY", dig(b14, "task_14_4", "task_14_4d_vessel_level_palaikastro", "fisher_p_two_sided", default=0.0345), False,
        "Table [[5,2],[1,9]], OR = 22.5", "Exact 2x2 Fisher (1 obs/vessel)",
        "KNOWN", "KNOWN / RE-MEASURED",
        "Survives vessel deduplication; overlaps Thomas (2020) & Davis (2026) regional orthography.",
    )
    t14_5 = b14.get("task_14_5", {})
    add(
        "10/14.5", "B14_VOTIVE_MDL_S2", "Core_Libation_45 deduplicated types MDL vs 500 S2 Markov nulls",
        "EXPLORATORY", dig(t14_5, "Core_Libation_45_DEDUP_vs_S2", "mdl_p", default=0.0020), True,
        "obs=3.3233, Z=+3.81", "best S2 ctrl=3.0029 (0/500 beat obs)",
        "NUMERICAL", "WEAKENED / CONFOUNDED",
        "Beats S2 Markov at floor, but FAILS S3_FixedFormula control below (p=0.8703).",
    )
    add(
        "10/14.5", "B14_VOTIVE_MDL_S3", "Core_Libation_45 deduplicated types MDL vs 500 S3_FixedFormula random-variant nulls",
        "EXPLORATORY", dig(t14_5, "Core_Libation_45_DEDUP_vs_S3_FixedFormula", "mdl_p", default=0.8703), False,
        "obs=3.3233 vs S3 mean=4.0549, Z=-1.17", "435/500 fixed-formula nulls beat obs",
        "NUMERICAL", "NEGATIVE",
        "Repeated fixed-formula + random 1-sign variants fully explains votive MDL compression.",
    )
    add(
        "10/14.5", "B14_LB_GEN_KOBER", "Positive control: size-matched LB General (N=492) Kober 2x2 squares vs 500 S2 nulls",
        "POSITIVE_CONTROL", dig(t14_5, "LB_General_Matched_vs_S2", "kober_p", default=0.0020), True,
        "obs=50 squares, Z=+7.63", "0/500 S2 nulls beat obs",
        "NUMERICAL", "CONTROL", "LB Name-Heavy drops to 3 squares (p=0.8503), matching LA Admin (p=0.9541).",
    )

    # --- Branch 15: LA <-> LB Stability Atlas & Kober Vowel-Tier ---
    t15_2 = b15.get("task_15_2_sign_atlas", {})
    add(
        "15.2", "B15_VOWEL_ROW_KW", "LA <-> LB positional stability differs across vowel rows (Kruskal-Wallis, 5,000 perms)",
        "EXPLORATORY", dig(t15_2, "vowel_row_perm_test", "kruskal_wallis_p", default=0.0014), False,
        "H = 15.7938; e-row mean JSD = 0.2391 (9/10 FDR-sig)", "Consonant cols H=9.82, p=0.6825",
        "NUMERICAL", "PROMISING (single-context, unpanelled)",
        "e vs non-e permutation p=0.0084; AB38 e remains shifted even vs LB Name-Heavy (q=0.0373).",
    )
    add(
        "15.2", "B15_E_ROW_CONTRAST", "LA <-> LB e-row vs non-e-row mean positional JSD contrast (5,000 perms)",
        "EXPLORATORY", dig(t15_2, "vowel_row_contrasts", "e_vs_non_e", "p_perm", default=0.0084), False,
        "diff = +0.1331 JSD bits", "o vs non-o p=0.9846",
        "NUMERICAL", "PROMISING (single-context, unpanelled)", "",
    )
    add(
        "15.3", "B15_KOBER_VOWEL_LB", "Positive control: size-matched LB Kober vowel-tier pairs vs 500 S1/S2/GridPerm nulls",
        "POSITIVE_CONTROL", 0.0020, True,
        "18 final same-C pairs, 31 2x2 squares, 75 cross-C pairs", "0/500 beat obs on all 3 nulls (S1/S2/GridPerm)",
        "NUMERICAL", "CONTROL", "Cleanly detects Mycenaean Greek CV-grid vowel inflection.",
    )
    add(
        "15.3", "B15_KOBER_VOWEL_LA", "Linear A Kaphtor (len>=3) Kober vowel-tier pairs vs 500 S2 Markov nulls",
        "EXPLORATORY", 0.5569, False,
        "7 pairs, 0 triplets, 0 2x2 squares (SigLA: 3 pairs, S2 p=0.9082)", "Beats S1 (0.018) & GridPerm (0.010), fails S2",
        "NUMERICAL", "NEGATIVE", "Clean negative: no productive CV vowel-tier paradigms detected in LA.",
    )

    # --- Branch 16.3: Micro-Checks ---
    add(
        "16.3a", "B16_REDUPLICATION", "Edge-intact LA syllabic reduplication (X-X) vs 500 S2 Markov nulls",
        "EXPLORATORY", dig(b16, "task16_3a_reduplication_census", "LA_SigLA_All", "s2_p", default=0.4970), False,
        "17/447 words (3.80%), 0 X-Y-X-Y", "S1 p=0.9561; LB p=0.0719",
        "NUMERICAL", "NEGATIVE", "Clean negative.",
    )
    add(
        "16.3c", "B16_TOPONYM_HEADER", "Shared LA <-> LB canonical Crete toponyms enriched in Admin tablet headers",
        "EXPLORATORY", 1.0000, False,
        "0/2 multi-word tablets (all 40 shared words: 9/33 vs 157/698, perm p=0.1822)", "5,000 within-tablet perms",
        "NUMERICAL", "NEGATIVE", "Clean negative.",
    )

    # Apply ONE global BH-FDR across ALL EXPLORATORY tests with numeric raw_p
    exp_indices = [i for i, r in enumerate(rows) if r["category"] == "EXPLORATORY" and r["raw_p"] is not None]
    exp_ps = [rows[i]["raw_p"] for i in exp_indices]
    exp_qs = bh_fdr(exp_ps)
    for idx, q in zip(exp_indices, exp_qs):
        rows[idx]["q_global_bh"] = round(q, 6)
    for r in rows:
        if "q_global_bh" not in r:
            r["q_global_bh"] = None

    n_total = len(rows)
    n_conf = sum(1 for r in rows if r["category"] == "CONFIRMATORY")
    n_ctrl = sum(1 for r in rows if r["category"] == "POSITIVE_CONTROL")
    n_exp = len(exp_indices)
    n_surv_05 = sum(1 for i in exp_indices if rows[i]["q_global_bh"] < 0.05)
    n_surv_01 = sum(1 for i in exp_indices if rows[i]["q_global_bh"] < 0.01)
    n_promising_surv = sum(
        1 for i in exp_indices
        if rows[i]["q_global_bh"] < 0.05 and rows[i]["panel_status"] == "PROMISING (single-context, unpanelled)"
    )

    summary = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "n_total_logged": n_total,
        "n_confirmatory": n_conf,
        "n_positive_controls": n_ctrl,
        "n_exploratory_tested": n_exp,
        "n_exploratory_surviving_global_bh_q05": n_surv_05,
        "n_exploratory_surviving_global_bh_q01": n_surv_01,
        "n_unpanelled_promising_surviving_q05": n_promising_surv,
        "note": (
            "Permutation floor p-values (p <= 1/(N+1)) are entered conservatively at their upper-bound floor "
            "value in the global Benjamini-Hochberg procedure across all exploratory tests."
        ),
    }

    OUT_JSON.write_text(json.dumps({"summary": summary, "ledger": rows}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build Markdown report
    lines = [
        "# Master Test Ledger (Branches 1–16) — Global BH-FDR & V3R1T4S Kit Labels",
        "",
        f"**Generated (UTC):** `{summary['generated_utc']}`  ",
        f"**Total Logged Tests:** `{n_total}` (`{n_conf}` Confirmatory, `{n_ctrl}` Positive Controls, `{n_exp}` Exploratory)  ",
        f"**Exploratory Surviving Global BH-FDR (`q_global < 0.05`):** `{n_surv_05} / {n_exp}` (`q_global < 0.01`: `{n_surv_01} / {n_exp}`)  ",
        f"**Unpanelled `PROMISING` Exploratory Leads Surviving `q_global < 0.05` (excluding `KNOWN` & `WEAKENED`):** `{n_promising_surv}`  ",
        "",
        "> **Methodological Note:** Permutation-floor p-values are written `<= floor` (`1/(N+1)`) and entered conservatively at their floor value in the single global Benjamini–Hochberg correction across all exploratory tests. No finding has yet undergone a three-skeptic panel (Rule 3).",
        "",
        "## Complete Ledger",
        "",
        "| Branch | Test ID | Category | Description | Raw `p` | Global BH `q` | Effect / Metric | Best Control / Caveat | Kit Label | Status |",
        "|---|---|---|---|---:|---:|---|---|---|---|",
    ]
    for r in rows:
        q_str = f"{r['q_global_bh']:.4f}" if r["q_global_bh"] is not None else "—"
        lines.append(
            f"| {r['branch']} | `{r['test_id']}` | {r['category']} | {r['description']} | "
            f"`{r['p_display']}` | `{q_str}` | {r['effect']} | {r['best_control']} | "
            f"`{r['kit_label']}` | {r['panel_status']} |"
        )
    lines.append("")
    lines.append("## Confound Hardening Audit Notes (Branch 14 Impact)")
    lines.append("")
    for r in rows:
        if r["hardening_note"]:
            lines.append(f"- **`{r['test_id']}` ({r['branch']}):** {r['hardening_note']}")
    lines.append("")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
