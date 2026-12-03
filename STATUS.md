# Linear A Research — Live Status Dashboard

- **Updated (UTC):** `2026-12-03T18:38:48Z`
- **Current Phase:** `branch_4_complete`
- **Next Command to Resume:** `Draft public research write-up covering Branches 1-4`

## Completed Steps
- [x] **phase_0_init** (2026-12-03T08:00:10Z): Initialized workspace, git repo, README, and atomic checkpoint helper
- [x] **phase_1_pin_data** (2026-12-03T08:00:59Z): Pinned and SHA-256 verified all 14 datasets from Navarre-AI (f787aeba), mwenge (9c81beba), and kaphtor (4bab6316)
- [x] **phase_2_2_onomastics_p2** (2026-12-03T08:02:45Z): Completed Branch 1A p2 discovery on stratified_70_30 discovery split (0 held-out touched): kn_onomastic_series occs=8/types=5 (p=1.0), kn_all_clean occs=21/types=11 (doc_p=0.815, adj_p=0.485)
- [x] **phase_2_3_morphology_discovery** (2026-12-03T08:06:01Z): Completed Branch 1B edge-intact morphology discovery on stratified_70_30 discovery split (0 held-out touched): 23 SigLA raw p<0.01 candidates; top hits final:-SE->site_ZA (p_perm=0.0001, p_drop=0.0002), init:I-->site_ZA (p_perm=0.0003, p_drop=0.0004), init:DA-->site_HT (p_perm=0.0002, p_drop=0.0014)
- [x] **phase_3_branch2_kuro** (2026-12-03T08:06:46Z): Completed Branch 2 KU-RO pre-registration (35 docs, 39 sections, 9 baseline closures, 1 strictly preserved fraction-dependent non-closing: HT9a#sec1 with residual +3/4), p1 cross-edition audit (7 cross-source diffs), and p2/p3 rational solver
- [x] **parallel_b1b_and_b2v2** (2026-12-03T08:22:46Z): Completed Branch 1B one-shot held-out eval (freeze commit 2a5d03ac; 0/5 passed p1 or Full Win on 30% held-out) AND Branch 2 v2 columnar/multi-face KU-RO audit (45 sections, 13/45 baseline closures, 2/3 strictly preserved fraction-dependent close; 0 p1/p2/p3 wins; 2 unlogged SigLA vs lineara.xyz diffs on HT 123+124a/b)
- [x] **phase_3_0_vendor_kaphtor** (2026-12-03T13:37:10Z): Pinned Kaphtor v1.3.2 (4bab6316) kernel suite + 12 open LFS lexica/corpora (37 files, 119.64 MB, SHA-256 verified) and reproduced verbatim baselines for Tests D (LL=-19.072), J (LL=-29.187), and I (M=+40.03, LB Greek M=+472.95)
- [x] **branch_3_linear_a_check_2** (2026-12-03T13:50:12Z): Completed Branch 3 Linear-A-Check 2.0 symmetric audit of Kaphtor v1.3.2 (Tests D, J, K, I) with Linear B->Greek positive controls intact across every fix. Test I omission survives edge-intact filtering (5/5, p_M=0.007) but collapses in plene (0/5 edge-intact); Test K ties under R2_accounting_fair (dLL=+0.027 triad); Test J loses p_concept under equalized synsets, flips to Greek without 3 trade loans, and misclassifies real Linear B Greek + 3 Semitic trade loans as Semitic (p=0.0012)
- [x] **phase_4_0_pin_aegean** (2026-12-03T18:27:50Z): Pinned 6 epigraphic CH & CM files (AEGEAN_MANIFEST.json): 387 CH records with sign_sequences + 40 CH-LA cognates verified; discovered cypro_minoan_catalogue.json is metadata-only (263 docs: 200 CM1, 8 CM3, 3 CM2) because Kaphtor withholds Valerio 2016 Appendix A sign sequences
- [x] **branch_4_structural_induction** (2026-12-03T18:38:48Z): Completed Branch 4 (3 parallel subagents, pure Python stdlib, zero semantic leakage): 4A 6-cluster role induction (+8.73 pp CV, p=0.0002) & CMS Seal Atlas (NMI=0.7055, Z=+15.59, p=0.0002); 4B 100% unidirectional 6-slot libation core (35/35, p=0.0002), HT->ZA admin syntax standardization (CE=1.565, JSD=0.064), & Branch 3 Test I pairs resolved as same-site/same-slot variants (p=0.009); 4C CH<->LA positional conservation (pos_r=+0.315, p=0.0085 > CH<->LB p=0.070)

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
- **b3_vendored_files:** `37`
- **b3_vendored_mb:** `119.64`
- **b3_testk_r2_triad_dll:** `0.027`
- **b3_testj_lb_3loans_sem_p:** `0.0012`
- **b3_testi_omission_intact_pm:** `0.0071`
- **b3_testi_plene_intact_pass:** `0`
- **b4_ch_records:** `387`
- **b4_ch_la_cognates:** `40`
- **b4_cm_catalogue_docs:** `263`
- **b4a_masked_slot_cv_acc:** `0.5278`
- **b4a_cms_seal_nmi:** `0.7055`
- **b4b_libation_core_monotonicity:** `1.0`
- **b4b_admin_trigram_z:** `-94.11`
- **b4c_ch_la_pos_p:** `0.0085`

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
- `branch3_kaphtor_audit/pin_kaphtor_suite.py`
- `branch3_kaphtor_audit/VENDOR_MANIFEST.json`
- `branch3_kaphtor_audit/audit_tests_djk.py`
- `branch3_kaphtor_audit/audit_test_i.py`
- `reports/branch3_audit_djk.md`
- `reports/branch3_audit_i.md`
- `reports/branch3_linear_a_check_2_summary.md`
- `branch4_structural/pin_aegean_scripts.py`
- `data/pinned/aegean_scripts/AEGEAN_MANIFEST.json`
- `branch4_structural/distributional_roles.py`
- `branch4_structural/slot_grammar.py`
- `branch4_structural/cross_script_alignment.py`
- `reports/branch4a_distributional_roles.md`
- `reports/branch4b_slot_grammar.md`
- `reports/branch4c_cross_script.md`
- `reports/branch4_structural_synthesis.md`
