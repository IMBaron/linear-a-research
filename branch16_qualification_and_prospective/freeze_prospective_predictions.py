#!/usr/bin/env python3
"""Generate and SHA-256 seal PROSPECTIVE_PREDICTIONS_FROZEN.json before reading any unseen texts."""

from __future__ import annotations

import datetime
import hashlib
import json
import pathlib

ROOT = pathlib.Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
B14 = json.loads((ROOT / "reports/branch14_fable_hardening.json").read_text(encoding="utf-8"))
B15 = json.loads((ROOT / "reports/branch15_concordance_and_grid.json").read_text(encoding="utf-8"))
B16 = json.loads((ROOT / "reports/branch16_qualification_and_prospective.json").read_text(encoding="utf-8"))

OUT_JSON = ROOT / "branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json"
OUT_SEAL = ROOT / "branch16_qualification_and_prospective/PROSPECTIVE_FREEZE_SEAL.txt"


def main() -> None:
    t16_2 = B16["task16_2_unseen_and_prospective"]
    base = t16_2["prospective_baseline_parameters"]

    # Extract e-row signs from Branch 15.2
    e_row_signs = []
    t15_2 = B15.get("task_15_2_sign_atlas", {})
    for row in t15_2.get("primary_atlas", []):
        if row.get("vowel") == "e":
            e_row_signs.append({
                "sign": row.get("phon"),
                "ab_code": row.get("ab"),
                "n_LA": row.get("n_la_sigla"),
                "P_LA_init_med_final": row.get("p_la_sigla"),
                "P_LB_init_med_final": row.get("p_lb_full"),
                "JSD_full": row.get("jsd_full"),
                "q_full": row.get("q_full"),
            })

    frozen = {
        "schema_version": "1.0.0",
        "frozen_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seed": 20261203,
        "blindness_attestation": (
            "Created strictly BEFORE reading or fetching any transcription of KN Zg 58 "
            "(Kanta, Nakassis, Palaima & Perna 2025, Ariadne Supplement) or any other "
            "unpublished/untranscribed Linear A text absent from our pinned word-level corpora."
        ),
        "target_unseen_inventory": {
            "spotlight_ids": [r["id"] for r in t16_2["spotlight_unseen_records"]],
            "navarre_unpublished_ids": [r["navarre_id"] for r in t16_2["navarre_unpublished_records"]],
            "js_parse_error_ids": [r["id"] for r in t16_2["js_parse_error_blocks"]],
        },
        "pre_registered_predictions": [
            {
                "id": "P1_SIGN_POSITION_LLR",
                "title": "Linear A vs. Linear B & Uniform Sign-Position Log-Likelihood Ratio",
                "scope": "Any newly transcribed unseen Linear A text (or pooled set) with >= 10 edge-intact multi-sign CV words.",
                "metric": "Sum_w Sum_{s in w} [log P_LA(s | pos) - log P_LB(s | pos)] using Laplace-smoothed (alpha=0.5, V=65) frozen tables.",
                "pass_criterion": "LLR(LA vs LB) > 0 AND permutation p < 0.01 against 5,000 sign-position shuffles within the unseen text.",
                "precomputed_power": base["llr_power_simulations"],
                "kit_label": "NUMERICAL",
            },
            {
                "id": "P2_LIBATION_SLOT_MONOTONICITY",
                "title": "Strict Lexical-Identity-Only Libation Formula Slot Monotonicity",
                "scope": "Any unseen votive inscription containing >= 2 canonical core libation words (S1..S6) matched strictly by lexical identity (zero positional/contextual fallback clauses, per Branch 14.1a).",
                "metric": "Fraction of ordered slot pairs (S_i, S_j) with i < j appearing in canonical forward order.",
                "pass_criterion": "100% forward order (0 inversions). Note: KNOWN pattern (Davis 2013; Thomas 2020), included as an out-of-sample sanity check.",
                "baseline_evidence": "31/31 pairs (100.0%) across 15/15 core documents under strict lexical-identity-only matching (Branch 14.1a, p = 0.0002).",
                "kit_label": "KNOWN",
            },
            {
                "id": "P3_A_JA_LEXICAL_SLOT_CONDITIONING",
                "title": "A- vs. JA- Lexical-Slot Preference (Not Independent Clause-Initial Sandhi)",
                "scope": "Any unseen votive inscription containing intact-left-edge S1 (...TA-I-*301-...) or S3 (...SA-SA-RA-...) tokens.",
                "prediction": (
                    "Branch 14.1b showed that pooled clause-initial A- vs. medial JA- vanishes once stratified by word family "
                    "(exact CMH p = 0.5435, OR_MH = 2.21). We therefore freeze the surviving LEXICAL-SLOT prediction: "
                    "unseen S1 tokens will take A- (expected rate ~92%, 11/12 strict), whereas unseen S3 tokens will take JA- "
                    "(expected rate ~71%, 10/14 strict), regardless of whether S3 appears clause-initially on a short object."
                ),
                "pass_criterion": "Directionally concordant lexical-slot assignment (S1 -> A-, S3 -> JA-); exact Fisher test once >= 5 unseen witnesses accumulate.",
                "kit_label": "NUMERICAL",
            },
            {
                "id": "P4_REGISTER_LOG_ODDS",
                "title": "Language-Free Structural Admin-vs.-Votive Register Classifier",
                "scope": "Any newly transcribed Linear A inscription with known archaeological support type (votive vessel/ivory/metal vs. clay administrative tablet/nodule/roundel).",
                "metric": "Branch 13.1 structural log2-odds score from {has_numeral, has_fraction, has_logogram} using frozen weights.",
                "frozen_weights": base["branch13_1_register_log_odds_weights"],
                "pass_criterion": "Score < 0 for votive/ritual supports (such as KN Zg 58 ivory object if non-accounting) and Score > 0 for administrative clay tablets.",
                "kit_label": "NUMERICAL",
            },
            {
                "id": "P5_E_ROW_POSITIONAL_PROFILE",
                "title": "Linear A e-Row Positional Shift Replication (AB38 e & e-Row Signs)",
                "scope": "Any unseen Linear A text (or pooled newly published texts) containing >= 10 intact tokens of e-row CV/V signs (especially AB38 e, AB46 je, AB13 me, AB04 te, AB27 re).",
                "prediction": (
                    "Branch 15.2 discovered that e-row signs shift systematically more than other vowel rows between Linear A and Linear B "
                    "(Kruskal-Wallis H = 15.79, p = 0.0014; e vs non-e p = 0.0084; AB38 e is 45% word-final in LA vs 10% in LB). "
                    "In unseen LA texts, e-row tokens will match LA's frozen positional profile better than LB's (positive LLR_e_row > 0)."
                ),
                "pass_criterion": "LLR_e_row(LA vs LB) > 0 on unseen intact e-row sign occurrences.",
                "e_row_reference_profiles": e_row_signs,
                "kit_label": "NUMERICAL",
            },
        ],
        "frozen_model_parameters": {
            "alphabet_size_V": base["alphabet_size_V"],
            "laplace_alpha": base["laplace_alpha"],
            "uniform_log_prob": base["uniform_log_prob"],
            "linear_a_intact_types_pos_table": base["linear_a_intact_types_pos_table"],
            "linear_b_types_pos_table": base["linear_b_types_pos_table"],
        },
    }

    payload = json.dumps(frozen, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    OUT_JSON.write_text(payload, encoding="utf-8")
    sha256 = hashlib.sha256(OUT_JSON.read_bytes()).hexdigest()

    seal_text = (
        f"PROSPECTIVE_PREDICTIONS_FROZEN.json SHA-256 SEAL\n"
        f"Frozen UTC: {frozen['frozen_utc']}\n"
        f"File: branch16_qualification_and_prospective/PROSPECTIVE_PREDICTIONS_FROZEN.json\n"
        f"Bytes: {OUT_JSON.stat().st_size}\n"
        f"SHA-256: {sha256}\n"
        f"Predictions Frozen: k = {len(frozen['pre_registered_predictions'])}\n"
        f"Blindness Status: ZERO unseen transcriptions read (KN Zg 58 / Kanta et al. 2025 untouched).\n"
    )
    OUT_SEAL.write_text(seal_text, encoding="utf-8")
    print(seal_text)


if __name__ == "__main__":
    main()
