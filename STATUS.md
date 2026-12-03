# Linear A Research — Live Status Dashboard

- **Updated (UTC):** `2026-12-03T08:22:46Z`
- **Current Phase:** `branches_1_and_2_complete`
- **Next Command to Resume:** `Choose next research branch (e.g., Branch 3 Kaphtor 12-Test Adversarial Audit or Branch 4 Cross-Script Structural Induction)`

## Completed Steps
- [x] **phase_0_init** (2026-12-03T08:00:10Z): Initialized workspace, git repo, README, and atomic checkpoint helper
- [x] **phase_1_pin_data** (2026-12-03T08:00:59Z): Pinned and SHA-256 verified all 14 datasets from Navarre-AI (f787aeba), mwenge (9c81beba), and kaphtor (4bab6316)
- [x] **phase_2_2_onomastics_p2** (2026-12-03T08:02:45Z): Completed Branch 1A p2 discovery on stratified_70_30 discovery split (0 held-out touched): kn_onomastic_series occs=8/types=5 (p=1.0), kn_all_clean occs=21/types=11 (doc_p=0.815, adj_p=0.485)
- [x] **phase_2_3_morphology_discovery** (2026-12-03T08:06:01Z): Completed Branch 1B edge-intact morphology discovery on stratified_70_30 discovery split (0 held-out touched): 23 SigLA raw p<0.01 candidates; top hits final:-SE->site_ZA (p_perm=0.0001, p_drop=0.0002), init:I-->site_ZA (p_perm=0.0003, p_drop=0.0004), init:DA-->site_HT (p_perm=0.0002, p_drop=0.0014)
- [x] **phase_3_branch2_kuro** (2026-12-03T08:06:46Z): Completed Branch 2 KU-RO pre-registration (35 docs, 39 sections, 9 baseline closures, 1 strictly preserved fraction-dependent non-closing: HT9a#sec1 with residual +3/4), p1 cross-edition audit (7 cross-source diffs), and p2/p3 rational solver
- [x] **parallel_b1b_and_b2v2** (2026-12-03T08:22:46Z): Completed Branch 1B one-shot held-out eval (freeze commit 2a5d03ac; 0/5 passed p1 or Full Win on 30% held-out) AND Branch 2 v2 columnar/multi-face KU-RO audit (45 sections, 13/45 baseline closures, 2/3 strictly preserved fraction-dependent close; 0 p1/p2/p3 wins; 2 unlogged SigLA vs lineara.xyz diffs on HT 123+124a/b)

## Sealed Splits
- `branch1_splits_sha256`: `"73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5"`

## Key Metrics
- **navarre_records:** `1884`
- **kaphtor_records:** `1719`
- **sigla_docs:** `802`
- **sigla_positions:** `5144`
- **linear_b_kn_tokens:** `6147`
- **b1a_kn_onom_occs:** `8`
- **b1a_kn_all_occs:** `21`
- **b1b_sigla_intact_tokens:** `595`
- **b1b_sigla_candidates:** `23`
- **b1b_lineara_candidates:** `1`
- **b2_kuro_docs:** `35`
- **b2_total_sections:** `39`
- **b2_fp_frac_sections:** `1`
- **b2_p1_cross_source_diffs:** `7`
- **b1b_freeze_commit:** `"2a5d03ac"`
- **b1b_heldout_wins:** `0`
- **b2v2_sections:** `45`
- **b2v2_baseline_closures:** `13`
- **b2v2_sp_frac_closures:** `2`
- **b2v2_unlogged_diffs:** `2`

## Generated Artifacts
- `README.md`
- `scripts/update_checkpoint.py`
- `data/pinned/MANIFEST.json`
- `scripts/pin_data.py`
- `scripts/parse_lineara_js.py`
- `branch1_morphology/knossos_lb_candidates.json`
- `reports/branch1_p2_discovery.md`
- `reports/branch1_p2_discovery.json`
- `branch1_morphology/discover_morphology.py`
- `reports/branch1_morphology_discovery.md`
- `reports/branch1_morphology_discovery.json`
- `branch2_kuro/kuro_sections_prereg.json`
- `reports/branch2_kuro_baseline.md`
- `reports/branch2_p1_discrepancies.md`
- `reports/branch2_kuro_solver.md`
- `branch1_morphology/FROZEN_HYPOTHESES.json`
- `branch1_morphology/eval_heldout.py`
- `reports/branch1_heldout_eval.md`
- `branch2_kuro/extract_kuro_v2.py`
- `branch2_kuro/audit_and_solve_v2.py`
- `reports/branch2_v2_baseline.md`
- `reports/branch2_v2_audit_and_solver.md`
