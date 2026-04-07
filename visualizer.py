"""
visualizer.py
==============
Generates all charts and saves them to output/plots/.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns

# ── Style ────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
COLORS = {
    "coding": "#2ecc71",
    "meeting": "#e74c3c",
    "communication": "#3498db",
    "idle": "#95a5a6",
}
FIG_DPI = 150


def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


# ═══════════════════════════════════════════════════════════════════
# 1. TIME-SERIES TRENDS
# ═══════════════════════════════════════════════════════════════════

def plot_work_hours_trend(trends_df: pd.DataFrame, out_dir: str):
    """Line plot: daily work hours with 7-day rolling average."""
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(trends_df["date"], trends_df["total_work_minutes"] / 60,
            alpha=0.3, color="#2c3e50", label="Daily")
    ax.plot(trends_df["date"], trends_df["total_work_minutes_rolling"] / 60,
            linewidth=2.5, color="#e74c3c", label="7-day Rolling Avg")
    ax.set_xlabel("Date")
    ax.set_ylabel("Avg Work Hours")
    ax.set_title("Daily Work Hours Trend", fontsize=14, fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "work_hours_trend.png"), dpi=FIG_DPI)
    plt.close(fig)


def plot_meeting_load_trend(trends_df: pd.DataFrame, out_dir: str):
    """Line plot: meeting minutes over time."""
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.fill_between(trends_df["date"], 0, trends_df["meeting_minutes"],
                     alpha=0.2, color="#e74c3c")
    ax.plot(trends_df["date"], trends_df["meeting_minutes"],
            alpha=0.4, color="#e74c3c", label="Daily")
    ax.plot(trends_df["date"], trends_df["meeting_minutes_rolling"],
            linewidth=2.5, color="#c0392b", label="7-day Rolling Avg")
    ax.set_xlabel("Date")
    ax.set_ylabel("Avg Meeting Minutes")
    ax.set_title("Meeting Load Over Time", fontsize=14, fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "meeting_load_trend.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# 2. ACTIVITY DISTRIBUTION (Bar Chart)
# ═══════════════════════════════════════════════════════════════════

def plot_activity_distribution(daily_df: pd.DataFrame, out_dir: str):
    """Stacked bar chart: activity breakdown per day-of-week."""
    activities = ["coding_minutes", "meeting_minutes", "communication_minutes", "idle_minutes"]
    labels = ["Coding", "Meeting", "Communication", "Idle"]
    colors = [COLORS["coding"], COLORS["meeting"], COLORS["communication"], COLORS["idle"]]

    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    by_day = daily_df.groupby("day_name")[activities].mean().reindex(day_order)

    fig, ax = plt.subplots(figsize=(10, 6))
    bottom = np.zeros(len(by_day))
    for act, label, color in zip(activities, labels, colors):
        ax.bar(by_day.index, by_day[act], bottom=bottom, label=label, color=color)
        bottom += by_day[act].values

    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Avg Minutes")
    ax.set_title("Activity Distribution by Day of Week", fontsize=14, fontweight="bold")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "activity_distribution.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# 3. HOURLY HEATMAP
# ═══════════════════════════════════════════════════════════════════

def plot_hourly_heatmap(heatmap_df: pd.DataFrame, out_dir: str):
    """Heatmap: hour of day × activity type intensity."""
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.heatmap(heatmap_df, annot=True, fmt=".0f", cmap="YlOrRd",
                linewidths=0.5, ax=ax)
    ax.set_xlabel("Activity Type")
    ax.set_ylabel("Hour of Day")
    ax.set_title("Activity Intensity by Hour of Day", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "hourly_heatmap.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# 4. SCATTER PLOTS (Correlations)
# ═══════════════════════════════════════════════════════════════════

def plot_meeting_vs_productivity(daily_df: pd.DataFrame, corr_info: dict, out_dir: str):
    """Scatter: meeting minutes vs productivity."""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(daily_df["meeting_minutes"], daily_df["avg_productivity_score"],
               alpha=0.25, s=12, color="#e74c3c")

    # Trend line
    z = np.polyfit(daily_df["meeting_minutes"], daily_df["avg_productivity_score"], 1)
    p = np.poly1d(z)
    x_range = np.linspace(daily_df["meeting_minutes"].min(), daily_df["meeting_minutes"].max(), 100)
    ax.plot(x_range, p(x_range), "--", color="#c0392b", linewidth=2,
            label=f'r = {corr_info["r"]:.3f}')

    ax.set_xlabel("Daily Meeting Minutes")
    ax.set_ylabel("Productivity Score")
    ax.set_title("Meeting Duration vs Productivity", fontsize=14, fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "meeting_vs_productivity.png"), dpi=FIG_DPI)
    plt.close(fig)


def plot_workhours_vs_productivity(daily_df: pd.DataFrame, corr_info: dict, out_dir: str):
    """Scatter: total work minutes vs productivity."""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(daily_df["total_work_minutes"] / 60, daily_df["avg_productivity_score"],
               alpha=0.25, s=12, color="#3498db")

    z = np.polyfit(daily_df["total_work_minutes"] / 60, daily_df["avg_productivity_score"], 1)
    p = np.poly1d(z)
    x_range = np.linspace(
        daily_df["total_work_minutes"].min() / 60,
        daily_df["total_work_minutes"].max() / 60, 100
    )
    ax.plot(x_range, p(x_range), "--", color="#2980b9", linewidth=2,
            label=f'r = {corr_info["r"]:.3f}')

    ax.set_xlabel("Daily Work Hours")
    ax.set_ylabel("Productivity Score")
    ax.set_title("Work Hours vs Productivity", fontsize=14, fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "workhours_vs_productivity.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# 5. EMPLOYEE CLUSTERS
# ═══════════════════════════════════════════════════════════════════

def plot_employee_clusters(cluster_data: dict, out_dir: str):
    """Scatter: PCA-projected employee clusters."""
    df = cluster_data["assignments"]
    fig, ax = plt.subplots(figsize=(9, 7))

    for cl in sorted(df["cluster"].unique()):
        mask = df["cluster"] == cl
        ax.scatter(df.loc[mask, "pca_x"], df.loc[mask, "pca_y"],
                   label=f"Cluster {cl}", s=80, alpha=0.8, edgecolors="white")
        # Annotate employee IDs
        for _, row in df[mask].iterrows():
            ax.annotate(row["employee_id"], (row["pca_x"], row["pca_y"]),
                        fontsize=7, ha="center", va="bottom")

    ax.set_xlabel("PCA Component 1")
    ax.set_ylabel("PCA Component 2")
    ax.set_title("Employee Clusters (by Activity Distribution)", fontsize=14, fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "employee_clusters.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# 6. ANOMALIES
# ═══════════════════════════════════════════════════════════════════

def plot_anomalies(daily_df: pd.DataFrame, anomalies_df: pd.DataFrame, out_dir: str):
    """Highlight anomaly days on idle + meeting time series."""
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

    overall = daily_df.groupby("date").agg(
        idle_minutes=("idle_minutes", "mean"),
        meeting_minutes=("meeting_minutes", "mean"),
    ).reset_index()

    for idx, (col, label, color) in enumerate([
        ("idle_minutes", "Avg Idle Minutes", "#95a5a6"),
        ("meeting_minutes", "Avg Meeting Minutes", "#e74c3c"),
    ]):
        ax = axes[idx]
        ax.plot(overall["date"], overall[col], color=color, alpha=0.6)

        anom_type = "excessive_idle" if "idle" in col else "excessive_meetings"
        anom_dates = anomalies_df[anomalies_df["anomaly_type"] == anom_type]["date"].unique()
        anom_rows = overall[overall["date"].isin(anom_dates)]
        if len(anom_rows) > 0:
            ax.scatter(anom_rows["date"], anom_rows[col],
                       color="red", s=50, zorder=5, label="Anomaly", edgecolors="black")

        ax.set_ylabel(label)
        ax.set_title(f"Anomaly Detection — {label}", fontsize=12, fontweight="bold")
        ax.legend()

    axes[1].set_xlabel("Date")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "anomalies.png"), dpi=FIG_DPI)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════
# MASTER FUNCTION
# ═══════════════════════════════════════════════════════════════════

def generate_all_plots(daily_df: pd.DataFrame, analysis_results: dict,
                       out_dir: str = "output/plots"):
    """Generate and save all visualization charts."""
    _ensure_dir(out_dir)

    trends = analysis_results["trends"]
    corrs = analysis_results["correlations"]

    plot_work_hours_trend(trends, out_dir)
    plot_meeting_load_trend(trends, out_dir)
    plot_activity_distribution(daily_df, out_dir)

    if "hourly_heatmap" in analysis_results:
        plot_hourly_heatmap(analysis_results["hourly_heatmap"], out_dir)

    plot_meeting_vs_productivity(daily_df, corrs["meeting_vs_productivity"], out_dir)
    plot_workhours_vs_productivity(daily_df, corrs["work_hours_vs_productivity"], out_dir)
    plot_employee_clusters(analysis_results["clusters"], out_dir)
    plot_anomalies(daily_df, analysis_results["anomalies"], out_dir)

    print(f"✅ All plots saved to {out_dir}/")
