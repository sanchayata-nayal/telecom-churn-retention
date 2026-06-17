# Final Notebook Quality Check

QA status: **submission-ready**

## Structure
- Sections 0-13 present and ordered: True
- Missing sections: None
- Duplicate sections: None
- Forbidden headings found: None

## Story And Numbers
- Story consistency passed: True
- Final recommendation consistent: True
- Key numbers consistent: True
- Final model: LightGBM tuned
- Test ROC AUC: 0.6937
- Test top-decile lift: 1.5671x
- Full-population descriptive lift: 1.7174x

## Outputs
- Missing required outputs: None
- Error outputs found: None
- Tuning flags: {'RUN_TUNING': 'False', 'RUN_LIGHTGBM_OPTUNA': 'False', 'RUN_CATBOOST_OPTUNA': 'False', 'RUN_XGBOOST_OPTUNA': 'False', 'RUN_RANDOMIZED_SEARCH': 'False', 'RUN_GRID_SEARCH': 'False'}

## Concerns
- No blocking concerns found. Cost assumptions remain placeholders by design and should be replaced before real rollout.

## Result
The notebook is ready for slide creation if the stated caveats about dataset-window churn, revenue units, placeholder costs, and pilot/control validation are kept in the executive story.
