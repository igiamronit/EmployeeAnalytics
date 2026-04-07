"""
dashboard.py
=============
Streamlit interactive dashboard for Employee Workstyle Analytics.

Run with:  streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import os

# Import project modules
from data_generator import generate_data
from data_processor import process_all
from analysis_engine import (
    run_full_analysis, compute_trends, detect_peaks_drops,
    compute_correlations, find_productivity_thresholds,
    cluster_employees, identify_performance_groups, detect_anomalies,
)
from insights import generate_insights, generate_recommendations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted", font_scale=1.0)

COLORS = {
    "coding": "#2ecc71",
    "meeting": "#e74c3c",
    "communication": "#3498db",
    "idle": "#95a5a6",
}


# ═══════════════════════════════════════════════════════════════════
# DATA LOADING (cached)
# ═══════════════════════════════════════════════════════════════════

@st.cache_data
def load_data():
    """Generate and process data (cached across reruns)."""
    raw = generate_data()
    processed = process_all(raw)
    analysis = run_full_analysis(processed["daily"], processed["clean"])
    ins = generate_insights(analysis)
    recs = generate_recommendations(analysis, ins)
    return raw, processed, analysis, ins, recs


# ═══════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Employee Workstyle Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Employee Workstyle Analytics Dashboard")

raw, processed, analysis, ins, recs = load_data()
clean_df = processed["clean"]
daily_df = processed["daily"]
weekly_df = processed["weekly"]


# ═══════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════

st.sidebar.header("🔍 Filters")
all_employees = sorted(daily_df["employee_id"].unique())
selected_emp = st.sidebar.multiselect(
    "Select Employee(s)",
    options=all_employees,
    default=all_employees,
)

# Filter data
filtered_daily = daily_df[daily_df["employee_id"].isin(selected_emp)]
filtered_clean = clean_df[clean_df["employee_id"].isin(selected_emp)]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Employees**: {len(selected_emp)}")
st.sidebar.markdown(f"**Total rows**: {len(filtered_clean):,}")
st.sidebar.markdown(f"**Date range**: {daily_df['date'].min().date()} → {daily_df['date'].max().date()}")


# ═══════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Overview", "📈 Time-Series", "🔗 Correlations",
    "👥 Clusters", "⚠️ Anomalies", "📝 Report"
])


# ── TAB 1: OVERVIEW ─────────────────────────────────────────────
with tab1:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg Productivity", f"{filtered_daily['avg_productivity_score'].mean():.1f}")
    with col2:
        st.metric("Avg Work Hours/Day", f"{filtered_daily['total_work_minutes'].mean() / 60:.1f}h")
    with col3:
        st.metric("Avg Meeting Min/Day", f"{filtered_daily['meeting_minutes'].mean():.0f}")
    with col4:
        st.metric("Avg Coding Min/Day", f"{filtered_daily['coding_minutes'].mean():.0f}")

    st.markdown("### Activity Distribution by Day of Week")
    activities = ["coding_minutes", "meeting_minutes", "communication_minutes", "idle_minutes"]
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    by_day = filtered_daily.groupby("day_name")[activities].mean().reindex(day_order)

    fig, ax = plt.subplots(figsize=(10, 5))
    bottom = np.zeros(len(by_day))
    for act, color in zip(activities, [COLORS["coding"], COLORS["meeting"],
                                        COLORS["communication"], COLORS["idle"]]):
        label = act.replace("_minutes", "").title()
        ax.bar(by_day.index, by_day[act], bottom=bottom, label=label, color=color)
        bottom += by_day[act].values
    ax.set_ylabel("Avg Minutes")
    ax.legend()
    ax.set_title("Activity Breakdown")
    st.pyplot(fig)
    plt.close(fig)


# ── TAB 2: TIME-SERIES ──────────────────────────────────────────
with tab2:
    trends = compute_trends(filtered_daily)

    st.markdown("### Work Hours Trend")
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(trends["date"], trends["total_work_minutes"] / 60, alpha=0.3, color="#2c3e50", label="Daily")
    ax.plot(trends["date"], trends["total_work_minutes_rolling"] / 60, linewidth=2.5,
            color="#e74c3c", label="7-day Avg")
    ax.set_ylabel("Avg Work Hours")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### Meeting Load Trend")
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(trends["date"], 0, trends["meeting_minutes"], alpha=0.2, color="#e74c3c")
    ax.plot(trends["date"], trends["meeting_minutes_rolling"], linewidth=2.5, color="#c0392b")
    ax.set_ylabel("Avg Meeting Min")
    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### Hourly Activity Heatmap")
    heatmap_data = (
        filtered_clean.groupby(["hour_of_day", "activity_type"])["duration_minutes"]
        .sum().unstack(fill_value=0)
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=0.5, ax=ax)
    ax.set_ylabel("Hour of Day")
    st.pyplot(fig)
    plt.close(fig)


# ── TAB 3: CORRELATIONS ─────────────────────────────────────────
with tab3:
    corrs = compute_correlations(filtered_daily)

    st.markdown("### Correlation Summary")
    corr_rows = []
    for name, info in corrs.items():
        corr_rows.append({
            "Pair": name.replace("_", " ").title(),
            "r": info["r"],
            "Strength": info["strength"],
            "Direction": info["direction"],
        })
    st.dataframe(pd.DataFrame(corr_rows), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Meeting vs Productivity")
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.scatter(filtered_daily["meeting_minutes"], filtered_daily["avg_productivity_score"],
                   alpha=0.2, s=10, color="#e74c3c")
        z = np.polyfit(filtered_daily["meeting_minutes"], filtered_daily["avg_productivity_score"], 1)
        p = np.poly1d(z)
        x_r = np.linspace(filtered_daily["meeting_minutes"].min(),
                          filtered_daily["meeting_minutes"].max(), 100)
        ax.plot(x_r, p(x_r), "--", color="#c0392b", linewidth=2)
        ax.set_xlabel("Meeting Min")
        ax.set_ylabel("Productivity")
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.markdown("### Work Hours vs Productivity")
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.scatter(filtered_daily["total_work_minutes"] / 60, filtered_daily["avg_productivity_score"],
                   alpha=0.2, s=10, color="#3498db")
        z = np.polyfit(filtered_daily["total_work_minutes"] / 60,
                       filtered_daily["avg_productivity_score"], 1)
        p = np.poly1d(z)
        x_r = np.linspace(filtered_daily["total_work_minutes"].min() / 60,
                          filtered_daily["total_work_minutes"].max() / 60, 100)
        ax.plot(x_r, p(x_r), "--", color="#2980b9", linewidth=2)
        ax.set_xlabel("Work Hours")
        ax.set_ylabel("Productivity")
        st.pyplot(fig)
        plt.close(fig)


# ── TAB 4: CLUSTERS ─────────────────────────────────────────────
with tab4:
    cluster_data = cluster_employees(filtered_daily)
    assignments = cluster_data["assignments"]
    profiles = cluster_data["profiles"]

    st.markdown("### Cluster Profiles")
    prof_df = pd.DataFrame(profiles).T
    prof_df.index.name = "Cluster"
    st.dataframe(prof_df.round(1), use_container_width=True)

    st.markdown("### Employee Cluster Map (PCA)")
    fig, ax = plt.subplots(figsize=(9, 6))
    for cl in sorted(assignments["cluster"].unique()):
        mask = assignments["cluster"] == cl
        ax.scatter(assignments.loc[mask, "pca_x"], assignments.loc[mask, "pca_y"],
                   label=f"Cluster {cl}", s=80, alpha=0.8, edgecolors="white")
        for _, row in assignments[mask].iterrows():
            ax.annotate(row["employee_id"], (row["pca_x"], row["pca_y"]),
                        fontsize=7, ha="center", va="bottom")
    ax.set_xlabel("PCA 1")
    ax.set_ylabel("PCA 2")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)


# ── TAB 5: ANOMALIES ────────────────────────────────────────────
with tab5:
    anom = detect_anomalies(filtered_daily)
    st.markdown(f"### Detected {len(anom)} Anomalous Employee-Days")

    if len(anom) > 0:
        st.dataframe(anom, use_container_width=True)

        overall = filtered_daily.groupby("date").agg(
            idle_minutes=("idle_minutes", "mean"),
            meeting_minutes=("meeting_minutes", "mean"),
        ).reset_index()

        fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
        for idx, (col, label, color) in enumerate([
            ("idle_minutes", "Avg Idle Min", "#95a5a6"),
            ("meeting_minutes", "Avg Meeting Min", "#e74c3c"),
        ]):
            ax = axes[idx]
            ax.plot(overall["date"], overall[col], color=color, alpha=0.6)
            anom_type = "excessive_idle" if "idle" in col else "excessive_meetings"
            anom_dates = anom[anom["anomaly_type"] == anom_type]["date"].unique()
            anom_rows = overall[overall["date"].isin(anom_dates)]
            if len(anom_rows) > 0:
                ax.scatter(anom_rows["date"], anom_rows[col],
                           color="red", s=50, zorder=5, label="Anomaly", edgecolors="black")
            ax.set_ylabel(label)
            ax.legend()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.info("No anomalies detected for the selected employees.")


# ── TAB 6: REPORT ───────────────────────────────────────────────
with tab6:
    st.markdown("### 💡 Key Insights")
    for i, insight in enumerate(ins, 1):
        st.markdown(f"{i}. {insight}")

    st.markdown("### ✅ Recommendations")
    for i, rec in enumerate(recs, 1):
        st.markdown(f"{i}. {rec}")

    # Download report
    report_path = "output/report.md"
    if os.path.exists(report_path):
        with open(report_path, "r", encoding="utf-8") as f:
            report_text = f.read()
        st.download_button("📥 Download Full Report (Markdown)", report_text,
                           file_name="employee_analytics_report.md", mime="text/markdown")
