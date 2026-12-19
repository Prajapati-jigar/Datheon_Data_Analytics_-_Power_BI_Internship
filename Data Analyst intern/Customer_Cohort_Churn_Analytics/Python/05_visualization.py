
# ============================================================
# CUSTOMER COHORT & CHURN ANALYTICS
# STEP 6: DATA VISUALIZATION USING PLOTLY
# File: 05_visualization.py
# ============================================================

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

print("=" * 70)
print("       CUSTOMER CHURN - DATA VISUALIZATION")
print("=" * 70)

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "Output"
VISUAL_DIR = BASE_DIR / "Visualizations"

VISUAL_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. LOAD ANALYSIS FILES
# ------------------------------------------------------------

print("\n1. Loading Analysis Files...")

def load_csv(filename):
    path = OUTPUT_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}\n"
            "Please run the previous analysis steps first."
        )

    return pd.read_csv(path)


churn_summary = load_csv("churn_summary.csv")
contract = load_csv("contract_churn.csv")
payment = load_csv("payment_churn.csv")
internet = load_csv("internet_churn.csv")
tenure = load_csv("tenure_retention_analysis.csv")
cohort = load_csv("cohort_retention_matrix.csv")
risk = load_csv("high_risk_segments.csv")

print("All Analysis Files Loaded Successfully!")

# ------------------------------------------------------------
# 3. COMMON CHART SETTINGS
# ------------------------------------------------------------

TEMPLATE = "plotly_white"

def save_chart(fig, filename):
    file_path = VISUAL_DIR / filename

    fig.write_html(
        str(file_path),
        include_plotlyjs="cdn",
        full_html=True
    )

    print("Created:", filename)


# ------------------------------------------------------------
# 4. CHURN KPI DASHBOARD
# ------------------------------------------------------------

print("\n2. Creating Churn KPI Dashboard...")

metrics = dict(
    zip(churn_summary["Metric"], churn_summary["Value"])
)

total = metrics["Total Customers"]
churned = metrics["Churned Customers"]
retained = metrics["Retained Customers"]
churn_rate = metrics["Churn Rate (%)"]
retention_rate = metrics["Retention Rate (%)"]

fig1 = make_subplots(
    rows=2,
    cols=2,
    specs=[
        [{"type": "indicator"}, {"type": "indicator"}],
        [{"type": "indicator"}, {"type": "indicator"}]
    ],
    subplot_titles=(
        "Total Customers",
        "Churned Customers",
        "Churn Rate",
        "Retention Rate"
    )
)

kpis = [
    (total, "Total Customers", 1, 1, ""),
    (churned, "Churned Customers", 1, 2, ""),
    (churn_rate, "Churn Rate", 2, 1, "%"),
    (retention_rate, "Retention Rate", 2, 2, "%")
]

for value, label, row, col, suffix in kpis:

    fig1.add_trace(
        go.Indicator(
            mode="number",
            value=value,
            number={
                "suffix": suffix,
                "valueformat": ".2f" if suffix else ",.0f"
            },
            title={"text": label}
        ),
        row=row,
        col=col
    )

fig1.update_layout(
    title="Customer Churn - KPI Overview",
    template=TEMPLATE,
    height=650
)

save_chart(fig1, "01_churn_kpi_dashboard.html")


# ------------------------------------------------------------
# 5. CONTRACT CHURN BAR CHART
# ------------------------------------------------------------

print("\n3. Creating Contract Churn Chart...")

fig2 = px.bar(
    contract,
    x="Contract",
    y="Churn_Rate_%",
    color="Contract",
    text="Churn_Rate_%",
    hover_data=[
        "Total_Customers",
        "Churned_Customers",
        "Retention_Rate_%"
    ],
    title="Customer Churn Rate by Contract Type",
    labels={
        "Contract": "Contract Type",
        "Churn_Rate_%": "Churn Rate (%)"
    },
    template=TEMPLATE
)

fig2.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig2.update_layout(
    yaxis_title="Churn Rate (%)",
    xaxis_title="Contract Type",
    showlegend=False,
    height=550
)

save_chart(fig2, "02_contract_churn.html")


# ------------------------------------------------------------
# 6. PAYMENT METHOD CHURN CHART
# ------------------------------------------------------------

print("\n4. Creating Payment Method Chart...")

fig3 = px.bar(
    payment,
    x="PaymentMethod",
    y="Churn_Rate_%",
    color="PaymentMethod",
    text="Churn_Rate_%",
    hover_data=[
        "Total_Customers",
        "Churned_Customers",
        "Retention_Rate_%"
    ],
    title="Customer Churn by Payment Method",
    labels={
        "PaymentMethod": "Payment Method",
        "Churn_Rate_%": "Churn Rate (%)"
    },
    template=TEMPLATE
)

fig3.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Payment Method",
    yaxis_title="Churn Rate (%)",
    showlegend=False,
    height=550
)

save_chart(fig3, "03_payment_churn.html")


# ------------------------------------------------------------
# 7. INTERNET SERVICE CHURN CHART
# ------------------------------------------------------------

print("\n5. Creating Internet Service Chart...")

fig4 = px.bar(
    internet,
    x="InternetService",
    y="Churn_Rate_%",
    color="InternetService",
    text="Churn_Rate_%",
    hover_data=[
        "Total_Customers",
        "Churned_Customers",
        "Retention_Rate_%"
    ],
    title="Churn Rate by Internet Service",
    labels={
        "InternetService": "Internet Service",
        "Churn_Rate_%": "Churn Rate (%)"
    },
    template=TEMPLATE
)

fig4.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig4.update_layout(
    xaxis_title="Internet Service",
    yaxis_title="Churn Rate (%)",
    showlegend=False,
    height=550
)

save_chart(fig4, "04_internet_churn.html")


# ------------------------------------------------------------
# 8. TENURE RETENTION LINE CHART
# ------------------------------------------------------------

print("\n6. Creating Tenure Retention Chart...")

fig5 = px.line(
    tenure,
    x="tenure",
    y="Retention_Rate_%",
    markers=True,
    hover_data=[
        "Total_Customers",
        "Retained_Customers",
        "Churn_Rate_%"
    ],
    title="Cross-Sectional Retention by Customer Tenure",
    labels={
        "tenure": "Customer Tenure (Months)",
        "Retention_Rate_%": "Retention Rate (%)"
    },
    template=TEMPLATE
)

fig5.update_traces(
    line=dict(width=3),
    marker=dict(size=7)
)

fig5.update_layout(
    xaxis_title="Tenure (Months)",
    yaxis_title="Retention Rate (%)",
    yaxis_range=[0, 105],
    height=550
)

save_chart(fig5, "05_tenure_retention.html")


# ------------------------------------------------------------
# 9. COHORT RETENTION HEATMAP
# ------------------------------------------------------------

print("\n7. Creating Cohort Retention Heatmap...")

cohort_columns = [
    col for col in cohort.columns
    if col != "Tenure_Cohort"
]

heatmap_values = cohort[cohort_columns].apply(
    pd.to_numeric,
    errors="coerce"
)

fig6 = go.Figure(
    data=go.Heatmap(
        z=heatmap_values.values,
        x=cohort_columns,
        y=cohort["Tenure_Cohort"].astype(str),
        colorscale="RdYlGn",
        zmin=0,
        zmax=100,
        text=heatmap_values.round(2).values,
        texttemplate="%{text:.2f}%",
        colorbar={
            "title": "Retention (%)"
        },
        hovertemplate=(
            "Cohort: %{y}<br>"
            "Contract: %{x}<br>"
            "Retention: %{z:.2f}%"
            "<extra></extra>"
        )
    )
)

fig6.update_layout(
    title="Cohort Retention Heatmap by Contract Type",
    xaxis_title="Contract Type",
    yaxis_title="Tenure Cohort",
    template=TEMPLATE,
    height=600
)

save_chart(fig6, "06_cohort_retention_heatmap.html")


# ------------------------------------------------------------
# 10. HIGH-RISK CUSTOMER SEGMENTS
# ------------------------------------------------------------

print("\n8. Creating High-Risk Segment Chart...")

risk["Segment"] = (
    risk["InternetService"].astype(str)
    + " | "
    + risk["TechSupport"].astype(str)
    + " | "
    + risk["Contract"].astype(str)
)

risk_top = risk.sort_values(
    "Churn_Rate_%",
    ascending=False
).head(15)

fig7 = px.bar(
    risk_top.sort_values("Churn_Rate_%"),
    x="Churn_Rate_%",
    y="Segment",
    orientation="h",
    color="Churn_Rate_%",
    text="Churn_Rate_%",
    hover_data=[
        "Total_Customers",
        "Churned_Customers"
    ],
    title="Top 15 High-Risk Customer Segments",
    labels={
        "Churn_Rate_%": "Churn Rate (%)",
        "Segment": "Customer Segment"
    },
    color_continuous_scale="Reds",
    template=TEMPLATE
)

fig7.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig7.update_layout(
    height=750,
    xaxis_title="Churn Rate (%)",
    yaxis_title="Customer Segment"
)

save_chart(fig7, "07_high_risk_segments.html")


# ------------------------------------------------------------
# 11. PAYMENT COHORT HEATMAP
# ------------------------------------------------------------

print("\n9. Creating Payment Cohort Heatmap...")

payment_cohort = load_csv(
    "cohort_payment_retention.csv"
)

payment_columns = [
    col for col in payment_cohort.columns
    if col != "Tenure_Cohort"
]

payment_values = payment_cohort[
    payment_columns
].apply(pd.to_numeric, errors="coerce")

fig8 = go.Figure(
    data=go.Heatmap(
        z=payment_values.values,
        x=payment_columns,
        y=payment_cohort["Tenure_Cohort"].astype(str),
        colorscale="RdYlGn",
        zmin=0,
        zmax=100,
        text=payment_values.round(2).values,
        texttemplate="%{text:.2f}%",
        colorbar={"title": "Retention (%)"}
    )
)

fig8.update_layout(
    title="Cohort Retention by Payment Method",
    xaxis_title="Payment Method",
    yaxis_title="Tenure Cohort",
    template=TEMPLATE,
    height=600
)

save_chart(fig8, "08_payment_cohort_heatmap.html")


# ------------------------------------------------------------
# 12. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("ALL VISUALIZATIONS CREATED SUCCESSFULLY!")
print("=" * 70)

print("\nVisualization Files:")

for file in sorted(VISUAL_DIR.glob("*.html")):
    print("-", file.name)

print("\nVisualization Folder:", VISUAL_DIR)
print("\nSTEP 6 COMPLETED SUCCESSFULLY!")
