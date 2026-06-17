# Slide Content Plan

Final proposal: **AI-prioritized staged device-retention pilot**.

## Slide 1: AI-Prioritized Staged Device-Retention Pilot

**Main message:** Company A should use churn-risk scoring, equipment signals, and revenue value to run a staged retention pilot.

**Bullets:**
- Final proposal: AI-prioritized staged device-retention pilot
- Start with low-cost device support for broad Tier 1
- Use selective equipment renewal only for Tier 1A or qualified/responding customers
- Use a randomized control group before claiming impact

**Suggested chart/table/file:** `final_business_proposal_summary.json`

**Speaker note:** Open with the business decision, not the modelling details. The proposal is intentionally staged because full equipment renewal is too expensive under conservative assumptions.

**Caution/caveat:** This is a pilot recommendation, not a claim that equipment renewal will definitely reduce churn.

## Slide 2: Executive Summary

**Main message:** The model can prioritize high-risk customers, but the business action should be low-cost first and selective for expensive renewal.

**Bullets:**
- Final model: LightGBM tuned
- Test ROC AUC: 0.6937; test top-decile lift: 1.5671x
- Tier 1: 2,252 customers with 77.58% observed churn
- Tier 1 blanket renewal mid-case is negative: -136,352 revenue units
- Recommendation: staged pilot with control group

**Suggested chart/table/file:** `final_findings_table.csv`

**Speaker note:** This slide should give the whole story in one minute. The strongest message is that AI helps choose the right customers, but the intervention must be financially disciplined.

**Caution/caveat:** The 49.56% churn rate and segment churn rates come from the dataset window, not a production churn forecast.

## Slide 3: Business Problem

**Main message:** Company A has high near-term churn risk and needs a data-driven way to prioritize retention before customers leave.

**Bullets:**
- Overall churn rate: 49.56% in the dataset target window
- Retention action should be targeted, not broad
- Revenue-at-risk should guide intervention priority
- Pilot/control validation is needed before rollout

**Suggested chart/table/file:** `business_problem_table.csv`

**Speaker note:** Frame the problem as prioritization under cost constraints. The data gives a strong target for modelling, but the business still needs a controlled way to test interventions.

**Caution/caveat:** Do not project the 49.56% dataset churn rate directly to Company A's full production base.

## Slide 4: Market Context

**Main message:** Market sources support churn retention, AI-assisted service, ML churn prediction, and value-aware targeting.

**Bullets:**
- Telecom depends on recurring customer revenue
- AI-assisted customer service is becoming common in telecom
- Customer experience includes service quality, value, digital tools, and problem resolution
- Churn prevention should consider customer value, not only churn probability

**Suggested chart/table/file:** `market_context_table.csv`

**Speaker note:** Use this slide to show that the proposal fits current industry direction. Keep Company A's own data as the main evidence for the actual recommendation.

**Caution/caveat:** Market sources provide context only; they do not prove Company A's churn causes.

## Slide 5: Dataset and Churn Target

**Main message:** The analysis uses joined customer, equipment, usage, billing, and churn data at one row per customer.

**Bullets:**
- Source data: Client.csv and Record.csv
- 100,000 joined customer records
- Target: churn yes/no
- Customer_ID is kept for reporting but excluded from model features

**Suggested chart/table/file:** `data_validation_summary.csv`

**Speaker note:** This slide gives confidence that the analysis starts from validated source data. Keep it short and avoid going into notebook mechanics.

**Caution/caveat:** The CSVs do not prove the exact business definition or calendar window behind churn.

## Slide 6: EDA: Churn and Equipment Lifecycle Evidence

**Main message:** Equipment lifecycle signals are associated with higher churn and are practical for action design.

**Bullets:**
- 3+ years equipment churn: about 60.08%
- High equipment risk churn: about 59.60%
- Equipment age and refurbished status support an equipment-focused action layer
- This is association, not causal proof

**Suggested chart/table/file:** `05_churn_by_equipment_age_band.png`

**Speaker note:** Explain that equipment is not the only churn driver, but it is observable and actionable. This is why equipment becomes the intervention layer after model scoring.

**Caution/caveat:** Do not say old equipment causes churn; EDA only shows patterns.

## Slide 7: EDA: Broader Churn Signals

**Main message:** Churn is influenced by more than equipment, so the model should use a broader feature set.

**Bullets:**
- Tenure and usage decline show useful churn patterns
- Revenue decline is weaker in simple EDA
- Customer-care patterns are not straightforward
- Equipment remains the action angle, but not the only model signal

**Suggested chart/table/file:** `hypothesis_comparison_table.csv`

**Speaker note:** This slide prevents tunnel vision. It explains why final scoring uses all useful signals, while the business action focuses on device support where relevant.

**Caution/caveat:** Single-variable EDA cannot rank individual customers accurately.

## Slide 8: Model Benchmarking

**Main message:** Several models were compared, and tuned boosting models performed best on validation metrics.

**Bullets:**
- Models compared: Logistic Regression, Random Forest, Extra Trees, XGBoost, LightGBM, CatBoost, MLP
- Selection focused on ROC AUC, Average Precision, and top-decile lift
- LightGBM tuned selected by validation ROC AUC
- CatBoost tuned remained a lift challenger

**Suggested chart/table/file:** `baseline_vs_tuned_model_results_sorted.csv`

**Speaker note:** This slide should show that the final model was chosen after comparison, not guessed. Keep technical detail light and focus on ranking quality.

**Caution/caveat:** No model performance metric proves business impact; it only supports risk ranking.

## Slide 9: Final Model Performance

**Main message:** LightGBM tuned is good enough for prioritization, but not perfect prediction.

**Bullets:**
- Final model: LightGBM tuned
- Test ROC AUC: 0.6937
- Test top-decile lift: 1.5671x
- Full-population descriptive lift: 1.7174x, descriptive only

**Suggested chart/table/file:** `32_validation_roc_all_models_slide_ready.png`

**Speaker note:** Use the ROC chart to communicate model ranking quality. State clearly that the test-set lift is the safer performance number, while full-population lift helps operational targeting.

**Caution/caveat:** Full-population descriptive lift includes training customers, so it is not the validated model-performance lift.

## Slide 10: Model Interpretation / Feature Importance

**Main message:** The model uses many churn signals, and equipment is visible but not dominant.

**Bullets:**
- Equipment feature group share: 7.7%
- Important equipment features include eqpdays and hnd_price
- Usage, revenue, equipment, and tenure all contribute
- Equipment is a practical action layer after model scoring

**Suggested chart/table/file:** `33_final_model_top25_feature_importance.png`

**Speaker note:** This slide bridges modelling and business action. The story is not that equipment is the only churn driver; the story is that equipment is visible, measurable, and actionable.

**Caution/caveat:** Feature importance shows predictive usefulness, not causality.

## Slide 11: Targeting Logic

**Main message:** Targeting combines churn risk, equipment relevance, and revenue value.

**Bullets:**
- Model score identifies likely churners
- Equipment risk identifies where device action is relevant
- Revenue value prioritizes business impact
- Tier rules use deciles directly for transparency

**Suggested chart/table/file:** `36_model_risk_decile_churn_rate.png`

**Speaker note:** Explain the three-way rule simply. This slide should make it clear that the target list is not model score alone.

**Caution/caveat:** Targeting is prioritization; it is not an automatic decision or causal conclusion.

## Slide 12: Tier 1 and Tier 1A Target Groups

**Main message:** Tier 1 is the broad low-cost support group; Tier 1A is the smaller selective renewal test group.

**Bullets:**
- Tier 1: 2,252 customers
- Tier 1 observed churn: 77.58%
- Tier 1A: 388 customers
- Tier 1A is more selective and better suited for equipment-renewal testing

**Suggested chart/table/file:** `43_selective_equipment_subgroup_comparison.png`

**Speaker note:** Use this slide to show why the recommendation is staged. Broad Tier 1 is high risk, but full renewal should be reserved for Tier 1A or qualified responders.

**Caution/caveat:** Tier 1A is not already profitable under 5% or 10% save-rate scenarios; it is a better test group, not a guaranteed win.

## Slide 13: Revenue-at-Risk and Break-Even

**Main message:** Financial analysis argues against blanket equipment renewal and supports a staged pilot.

**Bullets:**
- Tier 1 estimated 6-month revenue-at-risk: 650,952 revenue units
- Tier 1 6-month 5% net impact: -136,352 revenue units
- Tier 1 break-even save rate: 25.95%
- Tier 1A break-even save rate: 17.44%
- Low-cost actions have a better chance of positive impact

**Suggested chart/table/file:** `42_tier1_action_sensitivity_net_impact.png`

**Speaker note:** This is the financial honesty slide. It should make the case that the right recommendation is not blanket renewal, but a lower-cost first step plus a controlled selective renewal test.

**Caution/caveat:** Cost per customer values are placeholder planning assumptions in revenue units.

## Slide 14: Pilot Design and Safeguards

**Main message:** A randomized controlled pilot is required before claiming churn reduction or saved revenue.

**Bullets:**
- Treatment A: low-cost device support for broad Tier 1
- Treatment B: selective equipment renewal for Tier 1A
- Control group: randomized holdout inside eligible groups
- Duration: 3-6 months
- Success metric: churn reduction vs control and positive net impact

**Suggested chart/table/file:** `pilot_design_table.csv`

**Speaker note:** This slide converts the analysis into an experiment. Emphasize that the control group is non-negotiable because the model predicts risk but does not prove treatment impact.

**Caution/caveat:** Rollout should wait until real pilot costs, save rates, and operational capacity are known.

## Slide 15: Final Recommendation and Next Steps

**Main message:** Proceed with a staged AI-prioritized device-retention pilot, then scale only if measured impact is positive.

**Bullets:**
- Use LightGBM tuned churn score to rank customers
- Use equipment risk and revenue value to decide action priority
- Start low-cost for broad Tier 1
- Test selective equipment renewal for Tier 1A
- Scale only after pilot/control results prove positive impact

**Suggested chart/table/file:** `final_business_proposal_summary.json`

**Speaker note:** Close with a clear business recommendation and next step. The deck should leave executives with a testable plan, not a claim of guaranteed savings.

**Caution/caveat:** Do not claim causal impact or saved revenue before pilot results.
