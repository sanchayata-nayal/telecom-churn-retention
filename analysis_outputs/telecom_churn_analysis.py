from __future__ import annotations

import json
import math
import textwrap
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis_outputs"
CHART_DIR = OUT / "charts"
DATA_DIR = OUT / "tables"

CLIENT_PATH = ROOT / "Final Assignment" / "telecom" / "Client.csv"
RECORD_PATH = ROOT / "Final Assignment" / "telecom" / "Record.csv"
TUTORIAL_PATH = ROOT / "Final Assignment" / "tutorial.ipynb"
PDF_PATH = ROOT / "final_assignment_tutorial.pdf"
README_PATH = ROOT / "Final Assignment" / "README.docx"
OVERVIEW_PATH = ROOT / "Final Assignment" / "ENG_Company _A_ Dataset Overview.docx"

EXCLUDED_OPERATIONAL_FIELDS = [
    "ethnic",
    "marital",
    "adults",
    "income",
    "numbcars",
    "HHstatin",
    "dwllsize",
    "dwlltype",
    "ownrent",
    "lor",
    "kid0_2",
    "kid3_5",
    "kid6_10",
    "kid11_15",
    "kid16_17",
    "truck",
    "rv",
    "forgntvl",
    "prizm_social_one",
    "area",
    "crclscod",
    "creditcd",
    "infobase",
]


TOKENS = {
    "surface": "#FCFCFD",
    "panel": "#FFFFFF",
    "ink": "#1F2430",
    "muted": "#6F768A",
    "grid": "#E6E8F0",
    "axis": "#D7DBE7",
}

COLOR_FAMILIES = {
    "blue": {
        "open": TOKENS["panel"],
        "xlight": "#EAF1FE",
        "light": "#CEDFFE",
        "base": "#A3BEFA",
        "mid": "#5477C4",
        "dark": "#2E4780",
    },
    "gold": {
        "open": TOKENS["panel"],
        "xlight": "#FFF4C2",
        "light": "#FFEA8F",
        "base": "#FFE15B",
        "mid": "#B8A037",
        "dark": "#736422",
    },
    "orange": {
        "open": TOKENS["panel"],
        "xlight": "#FFEDDE",
        "light": "#FFBDA1",
        "base": "#F0986E",
        "mid": "#CC6F47",
        "dark": "#804126",
    },
    "olive": {
        "open": TOKENS["panel"],
        "xlight": "#D8ECBD",
        "light": "#BEEB96",
        "base": "#A3D576",
        "mid": "#71B436",
        "dark": "#386411",
    },
    "pink": {
        "open": TOKENS["panel"],
        "xlight": "#FCDAD6",
        "light": "#F5BACC",
        "base": "#F390CA",
        "mid": "#BD569B",
        "dark": "#8A3A6F",
    },
}

NEUTRAL_MARKS = {
    "open": TOKENS["panel"],
    "xlight": "#F4F5F7",
    "light": "#E2E5EA",
    "base": "#C5CAD3",
    "mid": "#7A828F",
    "dark": "#464C55",
}


@dataclass
class CampaignAssumption:
    targeted_share: float = 0.10
    retention_horizon_months: int = 6
    save_rate: float = 0.15
    intervention_cost_per_targeted_customer: float = 20.0


def use_chart_theme() -> None:
    sns.set_theme(
        style="whitegrid",
        rc={
            "figure.facecolor": TOKENS["surface"],
            "figure.edgecolor": "none",
            "savefig.facecolor": TOKENS["surface"],
            "savefig.edgecolor": "none",
            "axes.facecolor": TOKENS["panel"],
            "axes.edgecolor": TOKENS["axis"],
            "axes.labelcolor": TOKENS["ink"],
            "axes.grid": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": TOKENS["grid"],
            "grid.linewidth": 0.8,
            "font.family": "sans-serif",
            "font.sans-serif": ["Aptos", "Inter", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"],
            "font.monospace": ["SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", "monospace"],
            "patch.linewidth": 1.0,
        },
    )


def add_chart_header(fig, ax, title: str, subtitle: str, *, title_width: int = 76, subtitle_width: int = 110) -> None:
    title = textwrap.fill(str(title).strip(), width=title_width, break_long_words=False)
    subtitle = textwrap.fill(str(subtitle).strip(), width=subtitle_width, break_long_words=False)
    title_lines = title.count("\n") + 1
    subtitle_lines = subtitle.count("\n") + 1
    ax.set_title("")
    fig.subplots_adjust(top=max(0.62, 0.86 - 0.045 * (title_lines - 1) - 0.032 * (subtitle_lines - 1)))
    left = ax.get_position().x0
    fig.text(left, 0.985, title, ha="left", va="top", fontsize=13, fontweight="semibold", color=TOKENS["ink"])
    fig.text(left, 0.93 - 0.045 * (title_lines - 1), subtitle, ha="left", va="top", fontsize=9, color=TOKENS["muted"])
    sns.despine(ax=ax)


def save_fig(fig, name: str) -> str:
    path = CHART_DIR / name
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return str(path.relative_to(OUT)).replace("\\", "/")


def fmt_money(value: float) -> str:
    sign = "-" if value < 0 else ""
    value = abs(float(value))
    if value >= 1_000_000:
        return f"{sign}{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{sign}{value / 1_000:.1f}k"
    return f"{sign}{value:.0f}"


def fmt_pct(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def write_table(df: pd.DataFrame, name: str) -> str:
    path = DATA_DIR / name
    df.to_csv(path, index=False)
    return str(path.relative_to(OUT)).replace("\\", "/")


def make_ohe() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=True)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=True)


def weighted_average(values: pd.Series, weights: pd.Series) -> float:
    valid = values.notna() & weights.notna()
    if not valid.any() or weights[valid].sum() == 0:
        return float("nan")
    return float(np.average(values[valid], weights=weights[valid]))


def risk_decile(scores: pd.Series) -> pd.Series:
    ranked = scores.rank(method="first")
    return pd.qcut(ranked, 10, labels=list(range(10, 0, -1))).astype(int)


def aggregate_feature_name(name: str, categorical_cols: list[str]) -> str:
    if name.startswith("num__"):
        return name.replace("num__", "", 1)
    if name.startswith("cat__"):
        rest = name.replace("cat__", "", 1)
        for col in sorted(categorical_cols, key=len, reverse=True):
            if rest == col or rest.startswith(f"{col}_"):
                return col
        return rest.split("_", 1)[0]
    return name


def section_image(path: str, alt: str) -> str:
    return f'<figure><img src="{path}" alt="{alt}"></figure>'


def metric_card(label: str, value: str, note: str) -> str:
    return f"""
      <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
      </div>
    """


def make_html_report(context: dict, charts: dict[str, str], tables: dict[str, str]) -> None:
    top10 = context["top10"]
    model = context["model_metrics"]["Operational XGBoost"]
    campaign = context["campaign"]
    data = context["data_quality"]
    churn = context["churn"]
    strongest_bins = context["strongest_equipment_bins"]
    feature_names = ", ".join(context["top_features"][:5])

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Telecom Churn Retention Opportunity</title>
  <style>
    :root {{
      --surface: #FCFCFD;
      --panel: #FFFFFF;
      --ink: #1F2430;
      --muted: #6F768A;
      --line: #E6E8F0;
      --blue: #5477C4;
      --orange: #CC6F47;
      --olive: #71B436;
      --gold: #B8A037;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--surface);
      color: var(--ink);
      font-family: "Segoe UI", Aptos, Arial, sans-serif;
      line-height: 1.55;
    }}
    main {{
      width: min(1120px, calc(100% - 40px));
      margin: 0 auto;
      padding: 44px 0 64px;
    }}
    header {{
      border-bottom: 1px solid var(--line);
      padding-bottom: 20px;
      margin-bottom: 24px;
    }}
    h1 {{
      font-size: clamp(28px, 5vw, 44px);
      line-height: 1.05;
      margin: 0 0 10px;
      letter-spacing: 0;
    }}
    h2 {{
      font-size: 23px;
      line-height: 1.2;
      margin: 40px 0 10px;
      letter-spacing: 0;
    }}
    h3 {{
      font-size: 17px;
      margin: 22px 0 8px;
      letter-spacing: 0;
    }}
    p, li {{ font-size: 15px; }}
    .subtle {{ color: var(--muted); }}
    .summary {{
      display: grid;
      gap: 12px;
      margin-top: 12px;
    }}
    .summary p {{
      margin: 0;
      padding: 13px 15px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .metric-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin: 18px 0 4px;
    }}
    .metric-card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      min-height: 116px;
    }}
    .metric-label {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .04em;
    }}
    .metric-value {{
      font-size: 29px;
      font-weight: 700;
      margin: 8px 0 2px;
    }}
    .metric-note {{
      color: var(--muted);
      font-size: 13px;
    }}
    figure {{
      margin: 18px 0 10px;
      padding: 0;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }}
    figure img {{
      display: block;
      width: 100%;
      height: auto;
    }}
    .two-col {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      align-items: start;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      font-size: 14px;
    }}
    th, td {{
      border-bottom: 1px solid var(--line);
      padding: 9px 10px;
      text-align: left;
    }}
    th {{
      color: var(--muted);
      font-weight: 600;
      background: #F4F5F7;
    }}
    tr:last-child td {{ border-bottom: 0; }}
    .callout {{
      border-left: 4px solid var(--blue);
      background: #F8FAFF;
      padding: 12px 14px;
      margin: 18px 0;
    }}
    .footnote {{
      color: var(--muted);
      font-size: 13px;
      border-top: 1px solid var(--line);
      margin-top: 44px;
      padding-top: 16px;
    }}
    @media (max-width: 840px) {{
      .metric-grid, .two-col {{
        grid-template-columns: 1fr;
      }}
      main {{
        width: min(100% - 24px, 1120px);
        padding-top: 28px;
      }}
    }}
  </style>
</head>
<body>
<main>
  <header>
    <h1>Telecom Churn Retention Opportunity</h1>
    <p class="subtle">Analysis of Company A customer, usage, billing, service-quality, and equipment data. Target: churn within 31-60 days after observation.</p>
  </header>

  <section data-contract-section="executive-summary">
    <h2>Executive Summary</h2>
    <div class="summary">
      <p><strong>Company A has a material near-term churn problem, not a pure growth problem.</strong> The joined data covers {data["rows"]:,} customers with a balanced churn target: {fmt_pct(churn["rate"])} churned in the 31-60 day window. A majority-class baseline only reaches {fmt_pct(context["model_metrics"]["Baseline"]["accuracy"])} accuracy, so meaningful targeting requires customer-level signal.</p>
      <p><strong>A risk model can prioritize the customers worth contacting.</strong> The operational XGBoost model, excluding demographic, geography, credit, and enrichment-proxy fields, scored {fmt_pct(model["accuracy"])} accuracy and {model["roc_auc"]:.3f} ROC AUC on a stratified holdout set. The top-risk 10% of customers had {fmt_pct(top10["churn_rate"])} churn, capturing {fmt_pct(top10["capture_rate"])} of churners while contacting only 10% of the base.</p>
      <p><strong>The most actionable retention story is an equipment-led rescue motion.</strong> Model importance and EDA both point to current equipment age, tenure, usage/revenue movement, handset price, and customer-care behavior. Customers with the oldest handset bins are the clearest interpretable group: {strongest_bins}.</p>
      <p><strong>A narrowly targeted campaign is financially plausible under transparent assumptions.</strong> Targeting the riskiest 10% with a handset/service intervention has an estimated net impact of {fmt_money(campaign["net_impact"])} over a six-month retained-revenue horizon at a {fmt_pct(campaign["save_rate"], 0)} save rate and {fmt_money(campaign["cost_per_customer"])} cost per contacted customer.</p>
    </div>
  </section>

  <section data-contract-section="key-findings">
    <h2>The Customer Base Is Large Enough For Targeted Retention</h2>
    <div class="metric-grid">
      {metric_card("Joined customers", f"{data['rows']:,}", "1:1 join on Customer_ID")}
      {metric_card("Churn rate", fmt_pct(churn["rate"]), "31-60 day churn flag")}
      {metric_card("Mean monthly revenue", fmt_money(churn["mean_rev"]), "rev_Mean, full base")}
      {metric_card("High-risk decile churn", fmt_pct(top10["churn_rate"]), "Held-out top 10% by predicted risk")}
    </div>
    <p><strong>The model should be used to rank intervention priority, not to claim churn is perfectly separable.</strong> Churn is balanced and spread across customer types, so the useful business question is where Company A can get a better-than-random hit rate and which intervention can be acted on.</p>
  </section>

  <section data-contract-section="visual-evidence">
    <h2>Aging Equipment Is The Cleanest Actionable Signal</h2>
    <p><strong>Older handsets align with higher churn and a clear business lever.</strong> Current equipment age appears in the model's strongest feature group and gives the client a concrete action: upgrade, renewal, or service outreach. This is more actionable than static demographics or raw tenure alone.</p>
    {section_image(charts["equipment"], "Churn rate by equipment age")}

    <h2>The Model Finds Signal Beyond One Simple Rule</h2>
    <p><strong>Feature importance is broad but coherent.</strong> The top original features are {feature_names}. Because the operational model excludes demographic/geographic/credit-style variables, the ranking is better aligned with levers Company A can actually act on: equipment renewal, service recovery, and plan tuning.</p>
    {section_image(charts["features"], "Top XGBoost feature importances")}

    <h2>Risk Ranking Concentrates Churn</h2>
    <p><strong>The top decile is the right first operating cutoff.</strong> Contacting the highest-risk 10% produces a much higher churn rate than random selection while keeping campaign volume operationally manageable. Expanding beyond the top decile should depend on intervention capacity and cost.</p>
    {section_image(charts["deciles"], "Churn rate and cumulative capture by predicted risk decile")}

    <h2>The Proposal Clears A Basic Financial Sense Check</h2>
    <p><strong>The business case depends on intervention effectiveness, so sensitivity matters.</strong> At the default six-month horizon, {fmt_pct(campaign["save_rate"], 0)} save rate, and {fmt_money(campaign["cost_per_customer"])} contact cost, the campaign is positive. The break-even save rate is {fmt_pct(campaign["break_even_save_rate"])}; below that, Company A should narrow the cutoff or reduce offer cost.</p>
    {section_image(charts["sensitivity"], "Retention campaign sensitivity by save rate")}
  </section>

  <section data-contract-section="recommended-next-steps">
    <h2>Recommended Next Steps</h2>
    <ol>
      <li><strong>Pilot on the top-risk 10% first.</strong> Treat this as a measured retention experiment, not a full rollout. Randomly hold out a small control group to estimate true incremental saves.</li>
      <li><strong>Use three playbooks rather than one generic discount.</strong> For old equipment, offer upgrade/renewal; for service-friction customers, trigger care outreach; for overage or revenue-shift customers, offer plan tuning.</li>
      <li><strong>Track incremental churn reduction and retained revenue.</strong> The success metric should be avoided churn and retained six-month revenue net of incentive and contact cost.</li>
      <li><strong>Rebuild the model after the pilot.</strong> Add campaign exposure, offer type, accepted offer, and post-campaign churn so the next model learns treatment response, not just churn risk.</li>
    </ol>
  </section>

  <section data-contract-section="further-questions">
    <h2>Further Questions</h2>
    <ul>
      <li>What is the real cost of each retention action by channel and offer type?</li>
      <li>How many months of revenue should Company A count as retained value after a save?</li>
      <li>Which churn is voluntary versus involuntary? The model can prioritize outreach, but the actionability differs.</li>
      <li>Can the company supply campaign history so the model can optimize for treatment response rather than risk alone?</li>
    </ul>
  </section>

  <section data-contract-section="caveats-assumptions">
    <h2>Caveats And Assumptions</h2>
    <ul>
      <li>The dataset is anonymized and several column definitions are incomplete, so monetary units are treated as the dataset's billing currency.</li>
      <li>The churn target is unusually balanced for telecom, as the tutorial notes, so reported accuracy should not be generalized to a naturally imbalanced production base without recalibration.</li>
      <li>The operational model intentionally excludes demographic, geography, credit, and enrichment-proxy fields from targeting. Those fields can be reviewed diagnostically, but should not drive customer treatment without governance review.</li>
      <li>Campaign impact uses stated assumptions, not observed treatment effects: {campaign["retention_horizon_months"]} retained months, {fmt_pct(campaign["save_rate"], 0)} save rate, and {fmt_money(campaign["cost_per_customer"])} cost per targeted customer.</li>
      <li>The model predicts churn risk. A production proposal should test whether each offer causally reduces churn among the targeted customers.</li>
    </ul>
  </section>

  <p class="footnote">Source files: Client.csv, Record.csv, tutorial.ipynb, final_assignment_tutorial.pdf, README.docx, and ENG_Company_A_Dataset_Overview.docx. Supporting outputs: {tables["metrics"]}, {tables["deciles"]}, {tables["features"]}, {tables["campaign"]}.</p>
</main>
</body>
</html>"""
    (OUT / "telecom_churn_retention_report.html").write_text(html, encoding="utf-8")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    CHART_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)
    use_chart_theme()

    client = pd.read_csv(CLIENT_PATH)
    record = pd.read_csv(RECORD_PATH)
    df = record.merge(client, on="Customer_ID", how="inner", validate="one_to_one")

    required_cols = ["Customer_ID", "churn", "rev_Mean", "mou_Mean", "totmrc_Mean", "change_mou", "change_rev", "eqpdays", "months"]
    missing_required = sorted(set(required_cols) - set(df.columns))
    if missing_required:
        raise ValueError(f"Missing required columns: {missing_required}")

    data_quality = {
        "client_rows": int(len(client)),
        "record_rows": int(len(record)),
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "client_duplicate_ids": int(client["Customer_ID"].duplicated().sum()),
        "record_duplicate_ids": int(record["Customer_ID"].duplicated().sum()),
        "joined_duplicate_ids": int(df["Customer_ID"].duplicated().sum()),
        "client_unmatched_ids": int(len(set(client["Customer_ID"]) - set(record["Customer_ID"]))),
        "record_unmatched_ids": int(len(set(record["Customer_ID"]) - set(client["Customer_ID"]))),
    }

    missing = (
        df.isna()
        .sum()
        .rename("missing_count")
        .to_frame()
        .assign(missing_rate=lambda d: d["missing_count"] / len(df))
        .sort_values(["missing_rate", "missing_count"], ascending=False)
        .reset_index()
        .rename(columns={"index": "column"})
    )
    write_table(missing, "missingness_by_column.csv")

    churn = {
        "count": int(df["churn"].sum()),
        "rate": float(df["churn"].mean()),
        "mean_rev": float(df["rev_Mean"].mean()),
        "median_rev": float(df["rev_Mean"].median()),
    }

    df["equipment_age_band"] = pd.cut(
        df["eqpdays"],
        bins=[-1, 365, 730, 1095, 1460, np.inf],
        labels=["0-1 year", "1-2 years", "2-3 years", "3-4 years", "4+ years"],
    ).astype("object").fillna("Missing")
    df["tenure_band"] = pd.cut(
        df["months"],
        bins=[-1, 12, 24, 36, 48, 60, np.inf],
        labels=["0-12 months", "13-24 months", "25-36 months", "37-48 months", "49-60 months", "61+ months"],
    ).astype("object").fillna("Missing")
    df["call_failure_rate"] = np.where(df["attempt_Mean"] > 0, df["drop_blk_Mean"] / df["attempt_Mean"], np.nan)
    df["completion_rate"] = np.where(df["attempt_Mean"] > 0, df["complete_Mean"] / df["attempt_Mean"], np.nan)
    df["overage_revenue_share"] = np.where(df["rev_Mean"] > 0, df["ovrrev_Mean"] / df["rev_Mean"], np.nan)

    equipment = (
        df.groupby("equipment_age_band", observed=False)
        .agg(customers=("Customer_ID", "size"), churners=("churn", "sum"), churn_rate=("churn", "mean"), mean_rev=("rev_Mean", "mean"))
        .reset_index()
    )
    equipment["churn_lift_vs_average"] = equipment["churn_rate"] / churn["rate"]
    write_table(equipment, "churn_by_equipment_age.csv")

    segment_frames = []
    for col in ["area", "crclscod", "new_cell", "refurb_new", "dualband", "hnd_webcap", "equipment_age_band", "tenure_band"]:
        seg = (
            df.groupby(col, dropna=False, observed=False)
            .agg(customers=("Customer_ID", "size"), churners=("churn", "sum"), churn_rate=("churn", "mean"), mean_rev=("rev_Mean", "mean"))
            .reset_index()
            .rename(columns={col: "segment_value"})
        )
        seg["segment"] = col
        seg["lift_vs_average"] = seg["churn_rate"] / churn["rate"]
        segment_frames.append(seg[["segment", "segment_value", "customers", "churners", "churn_rate", "lift_vs_average", "mean_rev"]])
    segment_table = pd.concat(segment_frames, ignore_index=True)
    segment_table = segment_table.sort_values(["lift_vs_average", "customers"], ascending=[False, False])
    write_table(segment_table, "segment_churn_rates.csv")

    X = df.drop(columns=["Customer_ID", "churn"] + [c for c in EXCLUDED_OPERATIONAL_FIELDS if c in df.columns])
    y = df["churn"].astype(int)
    categorical_cols = X.select_dtypes(include=["object", "category"]).columns.tolist()
    numeric_cols = [c for c in X.columns if c not in categorical_cols]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )

    preprocess = ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), numeric_cols),
            ("cat", Pipeline([("imputer", SimpleImputer(strategy="constant", fill_value="Missing")), ("onehot", make_ohe())]), categorical_cols),
        ],
        remainder="drop",
        sparse_threshold=0.3,
    )

    X_train_t = preprocess.fit_transform(X_train)
    X_test_t = preprocess.transform(X_test)

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_train_t, y_train)
    baseline_pred = baseline.predict(X_test_t)
    baseline_prob = np.full(len(y_test), y_train.mean())

    model = XGBClassifier(
        n_estimators=260,
        learning_rate=0.045,
        max_depth=4,
        min_child_weight=5,
        subsample=0.85,
        colsample_bytree=0.85,
        reg_lambda=1.5,
        objective="binary:logistic",
        eval_metric="logloss",
        tree_method="hist",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train_t, y_train)
    y_pred = model.predict(X_test_t)
    y_prob = model.predict_proba(X_test_t)[:, 1]

    def score(name: str, pred: Iterable[int], prob: Iterable[float]) -> dict:
        pred = np.asarray(pred)
        prob = np.asarray(prob)
        return {
            "model": name,
            "accuracy": float(accuracy_score(y_test, pred)),
            "roc_auc": float(roc_auc_score(y_test, prob)),
            "average_precision": float(average_precision_score(y_test, prob)),
            "precision": float(precision_score(y_test, pred, zero_division=0)),
            "recall": float(recall_score(y_test, pred, zero_division=0)),
            "f1": float(f1_score(y_test, pred, zero_division=0)),
        }

    metrics_rows = [score("Baseline", baseline_pred, baseline_prob), score("Operational XGBoost", y_pred, y_prob)]
    metrics = pd.DataFrame(metrics_rows)
    write_table(metrics, "model_metrics.csv")

    cm = confusion_matrix(y_test, y_pred)

    feature_names = preprocess.get_feature_names_out()
    importances = pd.DataFrame(
        {
            "transformed_feature": feature_names,
            "importance": model.feature_importances_,
        }
    )
    importances["original_feature"] = importances["transformed_feature"].map(lambda x: aggregate_feature_name(str(x), categorical_cols))
    feature_importance = (
        importances.groupby("original_feature", as_index=False)["importance"]
        .sum()
        .sort_values("importance", ascending=False)
    )
    feature_importance["importance_share"] = feature_importance["importance"] / feature_importance["importance"].sum()
    write_table(feature_importance, "xgboost_feature_importance_aggregated.csv")

    test_scored = X_test.copy()
    test_scored["churn"] = y_test.to_numpy()
    test_scored["pred_churn_probability"] = y_prob
    test_scored["risk_decile"] = risk_decile(test_scored["pred_churn_probability"])
    deciles = (
        test_scored.groupby("risk_decile")
        .agg(
            customers=("churn", "size"),
            churners=("churn", "sum"),
            churn_rate=("churn", "mean"),
            avg_predicted_risk=("pred_churn_probability", "mean"),
            mean_monthly_revenue=("rev_Mean", "mean"),
        )
        .sort_index()
        .reset_index()
    )
    total_test_churners = test_scored["churn"].sum()
    deciles["cumulative_churners_captured"] = deciles["churners"].cumsum()
    deciles["cumulative_capture_rate"] = deciles["cumulative_churners_captured"] / total_test_churners
    write_table(deciles, "risk_decile_performance.csv")

    top10_mask = test_scored["risk_decile"] == 1
    top20_mask = test_scored["risk_decile"] <= 2
    top10 = {
        "customers": int(top10_mask.sum()),
        "churners": int(test_scored.loc[top10_mask, "churn"].sum()),
        "churn_rate": float(test_scored.loc[top10_mask, "churn"].mean()),
        "capture_rate": float(test_scored.loc[top10_mask, "churn"].sum() / total_test_churners),
        "avg_monthly_revenue_all": float(test_scored.loc[top10_mask, "rev_Mean"].mean()),
        "avg_monthly_revenue_churners": float(test_scored.loc[top10_mask & (test_scored["churn"] == 1), "rev_Mean"].mean()),
        "equipment_older_than_2y_share": float((test_scored.loc[top10_mask, "eqpdays"] > 730).mean()),
    }
    top20 = {
        "customers": int(top20_mask.sum()),
        "churners": int(test_scored.loc[top20_mask, "churn"].sum()),
        "churn_rate": float(test_scored.loc[top20_mask, "churn"].mean()),
        "capture_rate": float(test_scored.loc[top20_mask, "churn"].sum() / total_test_churners),
    }

    assumptions = CampaignAssumption()
    estimated_targeted_customers = len(df) * assumptions.targeted_share
    estimated_churners_reached = estimated_targeted_customers * top10["churn_rate"]
    avg_monthly_rev_at_risk = top10["avg_monthly_revenue_churners"]
    gross_retained = (
        estimated_churners_reached
        * avg_monthly_rev_at_risk
        * assumptions.retention_horizon_months
        * assumptions.save_rate
    )
    campaign_cost = estimated_targeted_customers * assumptions.intervention_cost_per_targeted_customer
    net_impact = gross_retained - campaign_cost
    break_even_save_rate = campaign_cost / (
        estimated_churners_reached * avg_monthly_rev_at_risk * assumptions.retention_horizon_months
    )

    sensitivity_rows = []
    for save_rate in [0.05, 0.10, 0.15, 0.20, 0.25]:
        gross = estimated_churners_reached * avg_monthly_rev_at_risk * assumptions.retention_horizon_months * save_rate
        sensitivity_rows.append(
            {
                "save_rate": save_rate,
                "gross_retained_revenue": gross,
                "campaign_cost": campaign_cost,
                "net_impact": gross - campaign_cost,
            }
        )
    sensitivity = pd.DataFrame(sensitivity_rows)
    write_table(sensitivity, "campaign_sensitivity.csv")

    campaign = {
        **asdict(assumptions),
        "targeted_customers": float(estimated_targeted_customers),
        "estimated_churners_reached": float(estimated_churners_reached),
        "avg_monthly_revenue_at_risk": float(avg_monthly_rev_at_risk),
        "gross_retained_revenue": float(gross_retained),
        "campaign_cost": float(campaign_cost),
        "net_impact": float(net_impact),
        "break_even_save_rate": float(break_even_save_rate),
        "cost_per_customer": assumptions.intervention_cost_per_targeted_customer,
    }

    charts: dict[str, str] = {}

    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    eq_plot = equipment.loc[equipment["equipment_age_band"] != "Missing"].copy()
    order = ["0-1 year", "1-2 years", "2-3 years", "3-4 years", "4+ years"]
    eq_plot["equipment_age_band"] = pd.Categorical(eq_plot["equipment_age_band"], categories=order, ordered=True)
    eq_plot = eq_plot.sort_values("equipment_age_band")
    sns.barplot(
        data=eq_plot,
        x="equipment_age_band",
        y="churn_rate",
        ax=ax,
        color=COLOR_FAMILIES["orange"]["base"],
        edgecolor=COLOR_FAMILIES["orange"]["dark"],
        linewidth=1.0,
    )
    ax.axhline(churn["rate"], color=TOKENS["ink"], linestyle=":", linewidth=1.1, label=f"Average {fmt_pct(churn['rate'])}")
    for patch, (_, row) in zip(ax.patches, eq_plot.iterrows()):
        ax.text(
            patch.get_x() + patch.get_width() / 2,
            patch.get_height() + 0.006,
            f"{row['churn_rate'] * 100:.1f}%\n(n={int(row['customers']):,})",
            ha="center",
            va="bottom",
            fontsize=8,
            color=TOKENS["ink"],
        )
    ax.set_xlabel("Current equipment age")
    ax.set_ylabel("Churn rate")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.set_ylim(0, max(eq_plot["churn_rate"].max() + 0.06, churn["rate"] + 0.08))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.02), frameon=False, borderaxespad=0)
    add_chart_header(fig, ax, "Churn rate by equipment age", "Share of customers who churned within 31-60 days, by current handset age band.")
    charts["equipment"] = save_fig(fig, "chart_01_churn_by_equipment_age.png")

    fig, ax = plt.subplots(figsize=(9.5, 6.0))
    fi_plot = feature_importance.head(12).sort_values("importance_share", ascending=True)
    sns.barplot(
        data=fi_plot,
        x="importance_share",
        y="original_feature",
        ax=ax,
        color=COLOR_FAMILIES["blue"]["base"],
        edgecolor=COLOR_FAMILIES["blue"]["dark"],
        linewidth=1.0,
    )
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of aggregated XGBoost importance")
    ax.set_ylabel("")
    for patch, value in zip(ax.patches, fi_plot["importance_share"]):
        ax.text(
            value + 0.002,
            patch.get_y() + patch.get_height() / 2,
            f"{value * 100:.1f}%",
            va="center",
            ha="left",
            fontsize=8,
            color=TOKENS["ink"],
        )
    ax.set_xlim(0, fi_plot["importance_share"].max() * 1.18)
    add_chart_header(fig, ax, "Aggregated model feature importance", "Operational field set; one-hot encoded categories are rolled back to their source feature names.")
    charts["features"] = save_fig(fig, "chart_02_feature_importance.png")

    fig, ax = plt.subplots(figsize=(10.2, 5.8))
    dec_plot = deciles.copy()
    sns.barplot(
        data=dec_plot,
        x="risk_decile",
        y="churn_rate",
        ax=ax,
        color=COLOR_FAMILIES["gold"]["base"],
        edgecolor=COLOR_FAMILIES["gold"]["dark"],
        linewidth=1.0,
    )
    ax.axhline(churn["rate"], color=TOKENS["ink"], linestyle=":", linewidth=1.1, label=f"Average {fmt_pct(churn['rate'])}")
    ax.set_xlabel("Predicted risk decile (1 = highest risk)")
    ax.set_ylabel("Churn rate")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax2 = ax.twinx()
    ax2.grid(False)
    ax2.plot(
        dec_plot["risk_decile"].astype(str),
        dec_plot["cumulative_capture_rate"],
        color=COLOR_FAMILIES["blue"]["mid"],
        marker="o",
        linewidth=1.5,
        label="Cumulative capture",
    )
    ax2.set_ylabel("Cumulative churner capture")
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax2.set_ylim(0, 1.05)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc="lower left", bbox_to_anchor=(0, 1.02), frameon=False, ncol=2, borderaxespad=0)
    add_chart_header(fig, ax, "Churn concentration by risk decile", "Held-out set sorted by operational XGBoost predicted churn probability; bars show observed churn rate.")
    charts["deciles"] = save_fig(fig, "chart_03_risk_decile_lift.png")

    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    sens_plot = sensitivity.copy()
    sens_plot["save_rate_label"] = sens_plot["save_rate"].map(lambda x: f"{x * 100:.0f}%")
    colors = [COLOR_FAMILIES["olive"]["base"] if v >= 0 else COLOR_FAMILIES["orange"]["base"] for v in sens_plot["net_impact"]]
    edge_colors = [COLOR_FAMILIES["olive"]["dark"] if v >= 0 else COLOR_FAMILIES["orange"]["dark"] for v in sens_plot["net_impact"]]
    bars = ax.bar(sens_plot["save_rate_label"], sens_plot["net_impact"], color=colors, edgecolor=edge_colors, linewidth=1.0)
    ax.axhline(0, color=TOKENS["ink"], linewidth=1.0)
    ax.set_xlabel("Assumed save rate among true churners reached")
    ax.set_ylabel("Net retained revenue impact")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: fmt_money(x)))
    for bar, value in zip(bars, sens_plot["net_impact"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + (8_000 if value >= 0 else -8_000),
            fmt_money(value),
            ha="center",
            va="bottom" if value >= 0 else "top",
            fontsize=8,
            color=TOKENS["ink"],
        )
    add_chart_header(fig, ax, "Retention campaign sensitivity", "Net impact for the top 10% risk cutoff, six-month revenue horizon, and 20 cost per contacted customer.")
    charts["sensitivity"] = save_fig(fig, "chart_04_campaign_sensitivity.png")

    model_metrics = {
        row["model"]: {k: float(v) for k, v in row.items() if k != "model"}
        for row in metrics.to_dict(orient="records")
    }
    top_features = feature_importance["original_feature"].head(10).tolist()
    strongest = equipment.sort_values("churn_rate", ascending=False).head(2)
    strongest_bins = "; ".join(
        f"{row['equipment_age_band']} churn {fmt_pct(row['churn_rate'])} (n={int(row['customers']):,})"
        for _, row in strongest.iterrows()
    )
    context = {
        "data_quality": data_quality,
        "missing_top10": missing.head(10).to_dict(orient="records"),
        "churn": churn,
        "model_metrics": model_metrics,
        "confusion_matrix": cm.tolist(),
        "top10": top10,
        "top20": top20,
        "top_features": top_features,
        "excluded_operational_fields": EXCLUDED_OPERATIONAL_FIELDS,
        "strongest_equipment_bins": strongest_bins,
        "campaign": campaign,
    }
    (OUT / "analysis_summary.json").write_text(json.dumps(context, indent=2), encoding="utf-8")

    make_html_report(
        context,
        charts,
        {
            "metrics": "tables/model_metrics.csv",
            "deciles": "tables/risk_decile_performance.csv",
            "features": "tables/xgboost_feature_importance_aggregated.csv",
            "campaign": "tables/campaign_sensitivity.csv",
        },
    )

    print(json.dumps(context, indent=2))


if __name__ == "__main__":
    main()
