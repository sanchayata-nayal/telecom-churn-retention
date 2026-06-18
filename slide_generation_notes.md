# Slide generation notes

## Slides updated

All 15 slides from `draft.pptx` were revised and saved as `company_a_device_retention_final_deck.pptx`.

1. Executive title and staged-pilot thesis
2. Near-term churn problem and quantified revenue exposure
3. Market validation in six evidence cards
4. Four-step proposal flow with a worked break-even example
5. Data foundation: source tables, validated join, model structure and feature families
6. Equipment-age EDA with editable bars and customer counts
7. Equipment-risk and revenue intersection matrix
8. Consolidated equipment evidence and model-importance check
9. ML experiment: business task, data split, seven baselines, three tuned finalists and selection
10. Final test metrics with plain-language examples
11. Risk-decile concentration with a worked test-set comparison
12. Exact targeting filters and audience rules
13. Tier 1 and Tier 1A audience profiles
14. Support and renewal economics plus controlled PoC design
15. Linked reference list

## Visuals and notebook outputs used

The revised deck recreates the main visuals as editable PowerPoint bars, matrices and tables using these saved notebook outputs:

- `data_validation_summary.csv`
- `model_feature_setup_summary.csv`
- `churn_by_equipment_age_band.csv`
- `equipment_risk_by_revenue_tier.csv`
- `equipment_lifecycle_evidence_summary.csv`
- `equipment_signal_check_table.csv`
- `validation_roc_comparison_table.csv`
- `final_selected_model_test_metrics.csv`
- `model_risk_decile_summary.csv`
- `retention_target_tier_rules.csv`
- `retention_target_tier_summary.csv`
- `selective_equipment_subgroup_summary.csv`
- `tier1_action_sensitivity_table.csv`
- `pilot_design_table.csv`

## Missing assets

No required notebook chart or table assets were missing.

## Assumptions

- The deck remains exactly 15 slides because `README.docx` states that title and references count toward the limit.
- User-confirmed rounded figures take precedence where saved outputs contain additional decimal precision.
- The selected threshold is 0.34: accuracy 59.42%, precision 55.55%, recall 90.62% and F1 68.88%.
- The $10/customer Tier 1 support assumption implies a $22.52K campaign cost and approximately 3.5% break-even save rate.
- The $75/customer Tier 1A renewal assumption implies a $29.10K test cost and 17.44% break-even save rate.
- The 7,264-customer equipment-risk/revenue intersection and $1.60M exposure on Slide 7 are direct sums of the medium/high equipment-risk × medium/high revenue cells in `equipment_risk_by_revenue_tier.csv`.
- Full-population lift of 1.7174x is labelled descriptive only; final model claims use the untouched 15,000-customer test set.
- Equipment patterns are associations and actionable signals, not proven causes of churn.
- Teammate decks informed pacing only; no facts, claims or proposal content were sourced from them.

## Manual review

- Confirm whether the $10 support and $75 renewal cost assumptions should remain visible in the submitted version.
- Add the required generative-AI chat-history URL to the assignment reference field, as requested by `README.docx`.
- Confirm the operational owner and pilot start date before presenting.

The deck contains no speaker notes. Text, tables, diagrams, bars and callouts remain editable. External reference domains on Slide 15 contain embedded hyperlinks.
