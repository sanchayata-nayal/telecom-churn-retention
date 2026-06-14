from __future__ import annotations

import json
from html import escape
from pathlib import Path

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
CHART_DIR = OUT / "csv_only_charts"
TABLE_DIR = OUT / "tables"
CLIENT_PATH = ROOT / "Final Assignment" / "telecom" / "Client.csv"
RECORD_PATH = ROOT / "Final Assignment" / "telecom" / "Record.csv"
REPORT_PATH = OUT / "telecom_csv_only_report.html"
SUMMARY_PATH = OUT / "telecom_csv_only_summary.json"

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

SOURCE_NOTE = (
    "CSV-only scope: the analysis uses only Final Assignment/telecom/Client.csv "
    "and Final Assignment/telecom/Record.csv. The exact business definition of "
    "the churn window is inferred only from the churn column name."
)

PALETTE = {
    "ink": "#1F2430",
    "muted": "#687084",
    "grid": "#E5E8EF",
    "blue": "#4F77C8",
    "blue_dark": "#25416F",
    "gold": "#E3B23C",
    "gold_dark": "#81621B",
    "coral": "#D96552",
    "green": "#5E9F66",
    "surface": "#FAFAFC",
}


def fmt_pct(value: float | int | None, digits: int = 1) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{float(value) * 100:.{digits}f}%"


def fmt_num(value: float | int | None, digits: int = 1) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{float(value):,.{digits}f}"


def fmt_money(value: float | int | None, digits: int = 0) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{float(value):,.{digits}f}"


def safe_divide(num: pd.Series, denom: pd.Series) -> pd.Series:
    out = np.where(denom.astype(float) > 0, num.astype(float) / denom.astype(float), np.nan)
    return pd.Series(out, index=num.index)


def setup_plot() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": PALETTE["grid"],
            "axes.labelcolor": PALETTE["ink"],
            "axes.titlecolor": PALETTE["ink"],
            "xtick.color": PALETTE["muted"],
            "ytick.color": PALETTE["muted"],
            "grid.color": PALETTE["grid"],
            "grid.linewidth": 0.8,
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
        }
    )


def finish_chart(fig: plt.Figure, ax: plt.Axes, title: str, subtitle: str, filename: str) -> str:
    ax.set_title(title, loc="left", pad=22)
    ax.text(0, 1.015, subtitle, transform=ax.transAxes, ha="left", va="bottom", color=PALETTE["muted"], fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = CHART_DIR / filename
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return f"csv_only_charts/{filename}"


def load_joined_data() -> tuple[pd.DataFrame, dict]:
    client = pd.read_csv(CLIENT_PATH)
    record = pd.read_csv(RECORD_PATH)

    duplicate_client_ids = int(client["Customer_ID"].duplicated().sum())
    duplicate_record_ids = int(record["Customer_ID"].duplicated().sum())
    missing_client_ids = int(record.loc[~record["Customer_ID"].isin(client["Customer_ID"]), "Customer_ID"].nunique())
    missing_record_ids = int(client.loc[~client["Customer_ID"].isin(record["Customer_ID"]), "Customer_ID"].nunique())

    df = record.merge(client, on="Customer_ID", how="inner", validate="one_to_one")
    raw_joined_columns = int(df.shape[1])

    df["equipment_age_band"] = pd.cut(
        df["eqpdays"],
        bins=[-np.inf, 365, 730, 1095, 1460, np.inf],
        labels=["0-1 year", "1-2 years", "2-3 years", "3-4 years", "4+ years"],
    )
    df["tenure_band"] = pd.cut(
        df["months"],
        bins=[-np.inf, 12, 24, 36, 48, 60, np.inf],
        labels=["0-12", "13-24", "25-36", "37-48", "49-60", "61+"],
    )
    df["call_failure_rate"] = safe_divide(df["drop_blk_Mean"], df["attempt_Mean"])
    df["completion_rate"] = safe_divide(df["complete_Mean"], df["attempt_Mean"])
    df["overage_revenue_share"] = safe_divide(df["ovrrev_Mean"], df["rev_Mean"].abs())

    missing = (
        df.isna()
        .mean()
        .rename("missing_rate")
        .reset_index()
        .rename(columns={"index": "column"})
        .sort_values("missing_rate", ascending=False)
    )
    missing.to_csv(TABLE_DIR / "csv_only_missingness_by_column.csv", index=False)

    data_quality = {
        "client_rows": int(len(client)),
        "record_rows": int(len(record)),
        "joined_rows": int(len(df)),
        "joined_columns": raw_joined_columns,
        "analysis_columns_after_derivations": int(df.shape[1]),
        "client_duplicate_customer_ids": duplicate_client_ids,
        "record_duplicate_customer_ids": duplicate_record_ids,
        "record_ids_missing_from_client": missing_client_ids,
        "client_ids_missing_from_record": missing_record_ids,
        "negative_eqpdays_rows": int((df["eqpdays"] < 0).sum()),
        "negative_rev_mean_rows": int((df["rev_Mean"] < 0).sum()),
        "top_missing_columns": missing.head(10).to_dict(orient="records"),
    }
    return df, data_quality


def make_segment_tables(df: pd.DataFrame) -> dict:
    churn = {
        "customers": int(len(df)),
        "churners": int(df["churn"].sum()),
        "rate": float(df["churn"].mean()),
        "mean_rev": float(df["rev_Mean"].mean()),
        "median_rev": float(df["rev_Mean"].median()),
    }

    equipment = (
        df.groupby("equipment_age_band", observed=True)
        .agg(customers=("Customer_ID", "count"), churn_rate=("churn", "mean"), mean_monthly_revenue=("rev_Mean", "mean"))
        .reset_index()
    )
    equipment.to_csv(TABLE_DIR / "csv_only_churn_by_equipment_age.csv", index=False)

    dimensions = ["equipment_age_band", "tenure_band", "hnd_webcap", "refurb_new", "asl_flag", "dualband"]
    pieces = []
    for dim in dimensions:
        if dim not in df.columns:
            continue
        part = (
            df.groupby(dim, observed=True)
            .agg(customers=("Customer_ID", "count"), churn_rate=("churn", "mean"), mean_monthly_revenue=("rev_Mean", "mean"))
            .reset_index()
            .rename(columns={dim: "segment_value"})
        )
        part.insert(0, "segment", dim)
        pieces.append(part)
    segment_rates = pd.concat(pieces, ignore_index=True)
    segment_rates.to_csv(TABLE_DIR / "csv_only_segment_churn_rates.csv", index=False)

    numeric_vars = [
        "rev_Mean",
        "mou_Mean",
        "totmrc_Mean",
        "change_mou",
        "change_rev",
        "months",
        "eqpdays",
        "call_failure_rate",
        "completion_rate",
    ]
    numeric_summary = (
        df.groupby("churn")[numeric_vars]
        .median()
        .T.reset_index()
        .rename(columns={"index": "metric", 0: "non_churn_median", 1: "churn_median"})
    )
    numeric_summary["absolute_difference"] = numeric_summary["churn_median"] - numeric_summary["non_churn_median"]
    numeric_summary.to_csv(TABLE_DIR / "csv_only_numeric_churn_medians.csv", index=False)

    return {"churn": churn, "equipment": equipment, "segment_rates": segment_rates, "numeric_summary": numeric_summary}


def make_model_frame(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, list[str], list[str]]:
    target = "churn"
    drop_cols = ["Customer_ID", target]
    model_df = df.drop(columns=[c for c in drop_cols if c in df.columns]).copy()
    model_df = model_df.drop(columns=[c for c in EXCLUDED_OPERATIONAL_FIELDS if c in model_df.columns])

    y = df[target].astype(int)
    numeric_cols = model_df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = [c for c in model_df.columns if c not in numeric_cols]

    for col in categorical_cols:
        model_df[col] = model_df[col].astype("object").where(model_df[col].notna(), "__missing__")

    return model_df, y, numeric_cols, categorical_cols


def get_ohe() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=True, min_frequency=50)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=True)


def evaluate_models(df: pd.DataFrame) -> dict:
    X, y, numeric_cols, categorical_cols = make_model_frame(df)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.30, random_state=42, stratify=y)

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", SimpleImputer(strategy="median"), numeric_cols),
            (
                "categorical",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", get_ohe()),
                    ]
                ),
                categorical_cols,
            ),
        ],
        remainder="drop",
    )

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_train, y_train)
    baseline_pred = baseline.predict(X_test)
    baseline_prob = np.full(len(y_test), y_train.mean())

    xgb = XGBClassifier(
        n_estimators=180,
        max_depth=4,
        learning_rate=0.055,
        subsample=0.88,
        colsample_bytree=0.82,
        eval_metric="logloss",
        random_state=42,
        n_jobs=4,
        tree_method="hist",
    )
    model = Pipeline(steps=[("preprocess", preprocessor), ("model", xgb)])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]

    rows = [
        {
            "model": "Baseline most-frequent",
            "accuracy": accuracy_score(y_test, baseline_pred),
            "roc_auc": roc_auc_score(y_test, baseline_prob),
            "average_precision": average_precision_score(y_test, baseline_prob),
            "precision": precision_score(y_test, baseline_pred, zero_division=0),
            "recall": recall_score(y_test, baseline_pred, zero_division=0),
            "f1": f1_score(y_test, baseline_pred, zero_division=0),
        },
        {
            "model": "Operational XGBoost",
            "accuracy": accuracy_score(y_test, pred),
            "roc_auc": roc_auc_score(y_test, prob),
            "average_precision": average_precision_score(y_test, prob),
            "precision": precision_score(y_test, pred, zero_division=0),
            "recall": recall_score(y_test, pred, zero_division=0),
            "f1": f1_score(y_test, pred, zero_division=0),
        },
    ]
    metrics = pd.DataFrame(rows)
    metrics.to_csv(TABLE_DIR / "csv_only_model_metrics.csv", index=False)

    scored = pd.DataFrame({"actual_churn": y_test.to_numpy(), "predicted_probability": prob})
    scored = scored.sort_values("predicted_probability", ascending=False).reset_index(drop=True)
    scored["risk_decile"] = np.minimum((np.floor(np.arange(len(scored)) / len(scored) * 10) + 1).astype(int), 10)
    deciles = (
        scored.groupby("risk_decile")
        .agg(
            customers=("actual_churn", "count"),
            churners=("actual_churn", "sum"),
            churn_rate=("actual_churn", "mean"),
            avg_predicted_probability=("predicted_probability", "mean"),
        )
        .reset_index()
    )
    deciles["cumulative_churners"] = deciles["churners"].cumsum()
    deciles["cumulative_capture_rate"] = deciles["cumulative_churners"] / deciles["churners"].sum()
    deciles.to_csv(TABLE_DIR / "csv_only_risk_decile_performance.csv", index=False)

    fitted_pre = model.named_steps["preprocess"]
    feature_names = list(fitted_pre.get_feature_names_out())
    importance = model.named_steps["model"].feature_importances_
    feature_importance = pd.DataFrame({"encoded_feature": feature_names, "importance": importance})
    def original_from_encoded(name: str) -> str:
        if name.startswith("numeric__"):
            return name.replace("numeric__", "", 1)
        if name.startswith("categorical__"):
            rest = name.replace("categorical__", "", 1)
            for col in sorted(categorical_cols, key=len, reverse=True):
                if rest == col or rest.startswith(f"{col}_"):
                    return col
        return name

    feature_importance["original_feature"] = feature_importance["encoded_feature"].map(original_from_encoded)
    feature_importance = (
        feature_importance.groupby("original_feature", as_index=False)["importance"]
        .sum()
        .sort_values("importance", ascending=False)
    )
    feature_importance["importance_share"] = feature_importance["importance"] / feature_importance["importance"].sum()
    feature_importance.to_csv(TABLE_DIR / "csv_only_xgboost_feature_importance.csv", index=False)

    top10 = deciles.loc[deciles["risk_decile"] == 1].iloc[0].to_dict()
    top20_raw = deciles.loc[deciles["risk_decile"].isin([1, 2])]
    top20 = {
        "customers": int(top20_raw["customers"].sum()),
        "churners": int(top20_raw["churners"].sum()),
        "churn_rate": float(top20_raw["churners"].sum() / top20_raw["customers"].sum()),
        "capture_rate": float(top20_raw["churners"].sum() / deciles["churners"].sum()),
    }

    cm = confusion_matrix(y_test, pred)

    return {
        "metrics": metrics,
        "deciles": deciles,
        "feature_importance": feature_importance,
        "top10": top10,
        "top20": top20,
        "confusion_matrix": cm.tolist(),
        "holdout_size": int(len(y_test)),
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
    }


def make_campaign_sensitivity(df: pd.DataFrame, top10: dict) -> dict:
    target_customers = int(round(len(df) * 0.10))
    expected_churners = target_customers * float(top10["churn_rate"])
    avg_rev_at_risk = float(df.loc[df["churn"] == 1, "rev_Mean"].mean())
    months = 6
    cost_per_target = 20

    rows = []
    for save_rate in [0.05, 0.10, 0.15, 0.20, 0.25]:
        gross_retained = expected_churners * save_rate * avg_rev_at_risk * months
        campaign_cost = target_customers * cost_per_target
        rows.append(
            {
                "save_rate": save_rate,
                "target_customers": target_customers,
                "expected_churners_reached": expected_churners,
                "gross_retained_revenue": gross_retained,
                "campaign_cost": campaign_cost,
                "net_impact": gross_retained - campaign_cost,
            }
        )
    sensitivity = pd.DataFrame(rows)
    sensitivity.to_csv(TABLE_DIR / "csv_only_campaign_sensitivity.csv", index=False)

    break_even = cost_per_target / (float(top10["churn_rate"]) * avg_rev_at_risk * months)
    selected = sensitivity.loc[sensitivity["save_rate"] == 0.15].iloc[0].to_dict()
    return {
        "target_customers": target_customers,
        "expected_churners_reached": expected_churners,
        "avg_monthly_revenue_churners": avg_rev_at_risk,
        "months": months,
        "cost_per_target": cost_per_target,
        "break_even_save_rate": break_even,
        "sensitivity": sensitivity,
        "selected_15pct": selected,
    }


def build_charts(summary: dict) -> dict:
    setup_plot()
    charts = {}

    equipment = summary["segments"]["equipment"].copy()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.barplot(
        data=equipment,
        x="equipment_age_band",
        y="churn_rate",
        color=PALETTE["blue"],
        edgecolor=PALETTE["blue_dark"],
        ax=ax,
    )
    ax.axhline(summary["segments"]["churn"]["rate"], color=PALETTE["ink"], linestyle=":", label="Overall churn")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.set_xlabel("Equipment age band")
    ax.set_ylabel("Churn rate")
    ax.legend(frameon=False)
    charts["equipment"] = finish_chart(
        fig,
        ax,
        "Churn rises for older equipment bands",
        "CSV target churn by eqpdays-derived equipment age band.",
        "csv_chart_01_equipment_churn.png",
    )

    features = summary["model"]["feature_importance"].head(12).sort_values("importance_share")
    fig, ax = plt.subplots(figsize=(8.8, 5.6))
    ax.barh(features["original_feature"], features["importance_share"], color=PALETTE["gold"], edgecolor=PALETTE["gold_dark"])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of aggregated importance")
    ax.set_ylabel("")
    charts["features"] = finish_chart(
        fig,
        ax,
        "Operational model signals",
        "XGBoost feature importance, excluding demographic, geography, credit-style, and household targeting fields.",
        "csv_chart_02_feature_importance.png",
    )

    deciles = summary["model"]["deciles"].copy()
    fig, ax = plt.subplots(figsize=(9, 5.4))
    sns.barplot(data=deciles, x="risk_decile", y="churn_rate", color=PALETTE["gold"], edgecolor=PALETTE["gold_dark"], ax=ax)
    ax.axhline(summary["segments"]["churn"]["rate"], color=PALETTE["ink"], linestyle=":", label="Overall churn")
    ax.set_xlabel("Predicted risk decile (1 = highest)")
    ax.set_ylabel("Observed churn rate")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax2 = ax.twinx()
    ax2.grid(False)
    ax2.plot(
        deciles["risk_decile"].astype(str),
        deciles["cumulative_capture_rate"],
        color=PALETTE["blue"],
        marker="o",
        linewidth=1.8,
        label="Cumulative capture",
    )
    ax2.set_ylabel("Cumulative churner capture")
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    ax2.set_ylim(0, 1.05)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2)
    charts["deciles"] = finish_chart(
        fig,
        ax,
        "Risk ranking concentrates churn",
        "Held-out customers sorted by predicted churn probability.",
        "csv_chart_03_risk_deciles.png",
    )

    sensitivity = summary["campaign"]["sensitivity"].copy()
    fig, ax = plt.subplots(figsize=(8.5, 4.9))
    labels = sensitivity["save_rate"].map(lambda v: f"{v * 100:.0f}%")
    colors = [PALETTE["green"] if v >= 0 else PALETTE["coral"] for v in sensitivity["net_impact"]]
    ax.bar(labels, sensitivity["net_impact"], color=colors, edgecolor=PALETTE["ink"], linewidth=0.7)
    ax.axhline(0, color=PALETTE["ink"], linewidth=1)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: fmt_money(x)))
    ax.set_xlabel("Assumed save rate")
    ax.set_ylabel("Net retained revenue")
    charts["campaign"] = finish_chart(
        fig,
        ax,
        "Pilot economics are sensitive but reachable",
        "Top 10% risk target, six-month revenue horizon, and 20 cost per contacted customer.",
        "csv_chart_04_campaign_sensitivity.png",
    )
    return charts


def html_table(df: pd.DataFrame, columns: list[str], formatters: dict[str, callable] | None = None, limit: int | None = None) -> str:
    formatters = formatters or {}
    view = df.loc[:, columns].copy()
    if limit is not None:
        view = view.head(limit)
    header = "".join(f"<th>{escape(col)}</th>" for col in columns)
    rows = []
    for _, row in view.iterrows():
        cells = []
        for col in columns:
            value = row[col]
            rendered = formatters[col](value) if col in formatters else value
            cells.append(f"<td>{escape(str(rendered))}</td>")
        rows.append(f"<tr>{''.join(cells)}</tr>")
    return f"<table><thead><tr>{header}</tr></thead><tbody>{''.join(rows)}</tbody></table>"


def build_html(summary: dict, charts: dict) -> None:
    churn = summary["segments"]["churn"]
    metrics = summary["model"]["metrics"]
    xgb_row = metrics.loc[metrics["model"] == "Operational XGBoost"].iloc[0]
    baseline_row = metrics.loc[metrics["model"] == "Baseline most-frequent"].iloc[0]
    top10 = summary["model"]["top10"]
    top20 = summary["model"]["top20"]
    campaign = summary["campaign"]
    selected = campaign["selected_15pct"]
    equipment = summary["segments"]["equipment"].copy()
    strongest_equipment = equipment.sort_values("churn_rate", ascending=False).iloc[0]
    generated_at = summary["generated_at"]

    kpi_cards = [
        ("Joined customers", f"{summary['data_quality']['joined_rows']:,}", "Validated one-to-one join on Customer_ID"),
        ("CSV churn rate", fmt_pct(churn["rate"]), f"{churn['churners']:,} churners in the target column"),
        ("Model AUC", fmt_num(xgb_row["roc_auc"], 3), f"Baseline AUC {fmt_num(baseline_row['roc_auc'], 3)}"),
        ("Top 10% churn", fmt_pct(top10["churn_rate"]), "Held-out risk decile 1"),
        ("Top 20% capture", fmt_pct(top20["capture_rate"]), f"{top20['churners']:,} of holdout churners captured"),
        ("Pilot net impact", fmt_money(selected["net_impact"]), "15% save-rate assumption, CSV revenue units"),
    ]
    cards = "".join(
        f"<section class='card'><div class='label'>{escape(label)}</div><div class='value'>{escape(value)}</div><div class='note'>{escape(note)}</div></section>"
        for label, value, note in kpi_cards
    )

    metric_table = html_table(
        metrics,
        ["model", "accuracy", "roc_auc", "average_precision", "precision", "recall", "f1"],
        {
            "accuracy": lambda v: fmt_num(v, 3),
            "roc_auc": lambda v: fmt_num(v, 3),
            "average_precision": lambda v: fmt_num(v, 3),
            "precision": lambda v: fmt_num(v, 3),
            "recall": lambda v: fmt_num(v, 3),
            "f1": lambda v: fmt_num(v, 3),
        },
    )
    equipment_table = html_table(
        equipment,
        ["equipment_age_band", "customers", "churn_rate", "mean_monthly_revenue"],
        {
            "customers": lambda v: f"{int(v):,}",
            "churn_rate": fmt_pct,
            "mean_monthly_revenue": fmt_money,
        },
    )
    decile_table = html_table(
        summary["model"]["deciles"],
        ["risk_decile", "customers", "churners", "churn_rate", "cumulative_capture_rate"],
        {
            "customers": lambda v: f"{int(v):,}",
            "churners": lambda v: f"{int(v):,}",
            "churn_rate": fmt_pct,
            "cumulative_capture_rate": fmt_pct,
        },
    )
    feature_table = html_table(
        summary["model"]["feature_importance"],
        ["original_feature", "importance_share"],
        {"importance_share": fmt_pct},
        limit=12,
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Telecom CSV Churn Opportunity</title>
  <style>
    :root {{
      --ink: {PALETTE["ink"]};
      --muted: {PALETTE["muted"]};
      --line: #DDE2EB;
      --surface: {PALETTE["surface"]};
      --panel: #FFFFFF;
      --blue: {PALETTE["blue"]};
      --gold: {PALETTE["gold"]};
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--surface);
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.45;
    }}
    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 36px 22px 56px;
    }}
    header {{
      border-bottom: 1px solid var(--line);
      padding-bottom: 22px;
      margin-bottom: 24px;
    }}
    .eyebrow {{
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
      letter-spacing: .06em;
      text-transform: uppercase;
    }}
    h1 {{
      font-size: clamp(30px, 4vw, 48px);
      line-height: 1.04;
      margin: 8px 0 12px;
      letter-spacing: 0;
    }}
    h2 {{
      font-size: 22px;
      margin: 30px 0 10px;
      letter-spacing: 0;
    }}
    h3 {{
      font-size: 17px;
      margin: 18px 0 8px;
      letter-spacing: 0;
    }}
    p {{ margin: 8px 0 12px; }}
    .lead {{
      max-width: 860px;
      font-size: 18px;
    }}
    .source {{
      background: #EFF4FB;
      border: 1px solid #D2DCE9;
      padding: 12px 14px;
      margin-top: 16px;
      border-radius: 6px;
      color: #344155;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin: 20px 0 8px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 14px 14px 12px;
      min-height: 116px;
    }}
    .label {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      font-weight: 700;
    }}
    .value {{
      font-size: 28px;
      font-weight: 800;
      margin-top: 5px;
    }}
    .note {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 4px;
    }}
    .finding {{
      background: var(--panel);
      border-left: 5px solid var(--blue);
      border-top: 1px solid var(--line);
      border-right: 1px solid var(--line);
      border-bottom: 1px solid var(--line);
      border-radius: 6px;
      padding: 15px 16px;
      margin: 14px 0;
    }}
    .finding strong {{ display: block; margin-bottom: 4px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
      margin-top: 12px;
    }}
    figure {{
      margin: 0;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 10px;
    }}
    figure img {{
      width: 100%;
      height: auto;
      display: block;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
      border: 1px solid var(--line);
      margin: 10px 0 18px;
      font-size: 14px;
    }}
    th, td {{
      padding: 9px 10px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #F0F3F8;
      font-size: 12px;
      text-transform: uppercase;
      color: #3D4658;
    }}
    ul {{
      padding-left: 22px;
    }}
    li {{
      margin: 7px 0;
    }}
    footer {{
      color: var(--muted);
      border-top: 1px solid var(--line);
      margin-top: 28px;
      padding-top: 14px;
      font-size: 13px;
    }}
    @media (max-width: 840px) {{
      main {{ padding: 24px 14px 42px; }}
      .cards, .grid {{ grid-template-columns: 1fr; }}
      .value {{ font-size: 24px; }}
    }}
  </style>
</head>
<body>
<main>
  <header>
    <div class="eyebrow">CSV-only Data Analytics report</div>
    <h1>Telecom CSV Churn Opportunity</h1>
    <p class="lead">The strongest decision-ready opportunity in the two attached CSVs is a ranked retention pilot for the highest-risk customers, with the first business hypothesis centered on equipment lifecycle and handset-related service friction.</p>
    <div class="source">{escape(SOURCE_NOTE)}</div>
  </header>

  <section class="cards">{cards}</section>

  <section>
    <h2>Recommendation</h2>
    <div class="finding">
      <strong>Run a controlled top-risk retention pilot before broad discounts.</strong>
      Target the highest 10% predicted-risk customers first. In the holdout sample this group shows {fmt_pct(top10["churn_rate"])} observed churn versus {fmt_pct(churn["rate"])} overall, so outreach is much more concentrated than a blanket offer.
    </div>
    <div class="finding">
      <strong>Lead with equipment and service-fit offers.</strong>
      The highest churn equipment band is {escape(str(strongest_equipment["equipment_age_band"]))} at {fmt_pct(strongest_equipment["churn_rate"])} churn, and the model's top signals include handset/equipment age, refurb/new status, tenure, web capability, and handset price. This supports a pilot around upgrade eligibility, handset refresh, and plan/service-fit messaging.
    </div>
    <div class="finding">
      <strong>Measure incremental save rate, not just model score.</strong>
      With a 10,000-customer target, the CSV-based sizing estimates about {fmt_num(campaign["expected_churners_reached"], 0)} likely churners reached. At a 15% save-rate assumption, six-month retained revenue is {fmt_money(selected["gross_retained_revenue"])} against {fmt_money(selected["campaign_cost"])} contact cost, or {fmt_money(selected["net_impact"])} net. Break-even is about {fmt_pct(campaign["break_even_save_rate"])}.
    </div>
  </section>

  <section>
    <h2>Model Evidence</h2>
    <p>The operational model excludes demographic, geography, credit-style, and missing-heavy household fields as direct targeting features. It is useful for ranking risk, but it does not prove an intervention will cause retention.</p>
    {metric_table}
    <div class="grid">
      <figure><img src="{escape(charts["deciles"])}" alt="Risk decile churn concentration chart"></figure>
      <figure><img src="{escape(charts["features"])}" alt="Top operational model feature importance chart"></figure>
    </div>
  </section>

  <section>
    <h2>Customer Signals</h2>
    <p>Equipment age is the most actionable segment pattern. Very old equipment is sparse, so the more practical operational focus is the broad 2-4 year equipment window where churn is elevated and customer counts are meaningful.</p>
    <div class="grid">
      <figure><img src="{escape(charts["equipment"])}" alt="Churn by equipment age chart"></figure>
      <figure><img src="{escape(charts["campaign"])}" alt="Campaign sensitivity chart"></figure>
    </div>
    <h3>Churn by equipment age</h3>
    {equipment_table}
    <h3>Risk decile performance</h3>
    {decile_table}
    <h3>Top operational features</h3>
    {feature_table}
  </section>

  <section>
    <h2>Data Quality And Caveats</h2>
    <ul>
      <li>The joined table has {summary["data_quality"]["joined_rows"]:,} rows after a validated one-to-one join. Both source files have {summary["data_quality"]["client_duplicate_customer_ids"]} or {summary["data_quality"]["record_duplicate_customer_ids"]} duplicate customer IDs, respectively.</li>
      <li>The CSVs do not contain a calendar date, so this report avoids trend claims and treats the data as a customer-level snapshot.</li>
      <li>The exact churn observation window, intervention costs, and save rates are not defined in the CSVs. Campaign economics are assumptions for decision framing, not observed financial results.</li>
      <li>Some household fields are highly missing, and several revenue/change fields include outliers or negative values. The report uses robust framing and excludes sensitive or governance-sensitive fields from operational targeting.</li>
    </ul>
  </section>

  <footer>
    Generated {escape(generated_at)} from Client.csv and Record.csv only. Supporting outputs are in analysis_outputs/tables and analysis_outputs/csv_only_charts.
  </footer>
</main>
</body>
</html>
"""
    REPORT_PATH.write_text(html, encoding="utf-8")


def make_json_safe(value):
    if isinstance(value, pd.DataFrame):
        return value.to_dict(orient="records")
    if isinstance(value, pd.Series):
        return value.to_dict()
    if isinstance(value, dict):
        return {k: make_json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [make_json_safe(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    df, data_quality = load_joined_data()
    segments = make_segment_tables(df)
    model = evaluate_models(df)
    campaign = make_campaign_sensitivity(df, model["top10"])

    summary = {
        "generated_at": pd.Timestamp.now(tz="Asia/Calcutta").isoformat(),
        "source_scope": SOURCE_NOTE,
        "source_files": [str(CLIENT_PATH), str(RECORD_PATH)],
        "data_quality": data_quality,
        "segments": segments,
        "model": model,
        "campaign": campaign,
        "excluded_operational_fields": EXCLUDED_OPERATIONAL_FIELDS,
    }
    charts = build_charts(summary)
    summary["charts"] = charts

    SUMMARY_PATH.write_text(json.dumps(make_json_safe(summary), indent=2), encoding="utf-8")
    build_html(summary, charts)

    compact = {
        "report": str(REPORT_PATH),
        "summary": str(SUMMARY_PATH),
        "joined_rows": data_quality["joined_rows"],
        "churn_rate": segments["churn"]["rate"],
        "model_metrics": model["metrics"].to_dict(orient="records"),
        "top10": model["top10"],
        "top20": model["top20"],
        "campaign_15pct": campaign["selected_15pct"],
        "break_even_save_rate": campaign["break_even_save_rate"],
    }
    print(json.dumps(make_json_safe(compact), indent=2))


if __name__ == "__main__":
    main()
