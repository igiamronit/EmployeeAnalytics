"""
report_generator.py
====================
Generates a final markdown report summarizing findings, insights,
and recommendations, with embedded plot references.
"""

import os
from datetime import datetime


def generate_report(
    analysis_results: dict,
    insights: list[str],
    recommendations: list[str],
    daily_df=None,
    out_path: str = "output/report.md",
    plots_dir: str = "plots",
) -> str:
    """
    Write a markdown report to disk.

    Parameters
    ----------
    analysis_results : dict from run_full_analysis()
    insights : list of insight strings
    recommendations : list of recommendation strings
    daily_df : aggregated daily DataFrame (for summary stats)
    out_path : path to write the report
    plots_dir : relative path to plots folder (from report location)

    Returns
    -------
    str : the full report text
    """
    lines = []

    # ── Header ───────────────────────────────────────────────────
    lines.append("# 📊 Employee Workstyle Analytics Report")
    lines.append(f"\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n")
    lines.append("---\n")

    # ── Executive Summary ────────────────────────────────────────
    lines.append("## Executive Summary\n")
    if daily_df is not None:
        n_employees = daily_df["employee_id"].nunique()
        n_days = daily_df["date"].nunique()
        avg_prod = daily_df["avg_productivity_score"].mean()
        lines.append(f"- **Employees analyzed**: {n_employees}")
        lines.append(f"- **Working days covered**: {n_days}")
        lines.append(f"- **Average productivity score**: {avg_prod:.1f}/100")
        lines.append(f"- **Date range**: {daily_df['date'].min()} → {daily_df['date'].max()}")
    lines.append("")

    # ── Correlation Summary ──────────────────────────────────────
    lines.append("## Correlation Analysis\n")
    corrs = analysis_results.get("correlations", {})
    lines.append("| Metric Pair | r | Strength | Direction |")
    lines.append("|---|---|---|---|")
    for name, info in corrs.items():
        lines.append(f"| {name.replace('_', ' ').title()} | {info['r']:.3f} | {info['strength']} | {info['direction']} |")
    lines.append("")

    # ── Threshold Findings ───────────────────────────────────────
    lines.append("## Productivity Thresholds\n")
    thresholds = analysis_results.get("thresholds", {})
    for metric, data in thresholds.items():
        lines.append(f"### {metric.replace('_', ' ').title()}")
        lines.append(f"- **Best range**: {data['best_range']}")
        lines.append(f"- **Worst range**: {data['worst_range']}")
        lines.append("")
        lines.append("| Bin | Avg Productivity |")
        lines.append("|---|---|")
        for bin_name, val in data["by_bin"].items():
            lines.append(f"| {bin_name} | {val:.1f} |")
        lines.append("")

    # ── Employee Clusters ────────────────────────────────────────
    lines.append("## Employee Clusters\n")
    clusters = analysis_results.get("clusters", {})
    profiles = clusters.get("profiles", {})
    if profiles:
        lines.append("| Cluster | Avg Coding (min) | Avg Meeting (min) | Avg Idle (min) | Avg Productivity |")
        lines.append("|---|---|---|---|---|")
        for cl, p in profiles.items():
            lines.append(
                f"| {cl} | {p['avg_coding']:.0f} | {p['avg_meeting']:.0f} | "
                f"{p['avg_idle']:.0f} | {p['avg_productivity']:.1f} |"
            )
        lines.append("")

    # ── Performance Tiers ────────────────────────────────────────
    lines.append("## Performance Tiers\n")
    perf = analysis_results.get("performance_groups", {}).get("tier_profiles", {})
    if perf:
        lines.append("| Tier | Employees | Coding | Meeting | Idle | Communication | Productivity |")
        lines.append("|---|---|---|---|---|---|---|")
        for tier in ["High", "Medium", "Low"]:
            if tier in perf:
                p = perf[tier]
                lines.append(
                    f"| {tier} | {p['employee_count']} | {p['avg_coding_min']} | "
                    f"{p['avg_meeting_min']} | {p['avg_idle_min']} | "
                    f"{p['avg_communication_min']} | {p['avg_productivity']} |"
                )
        lines.append("")

    # ── Anomalies ────────────────────────────────────────────────
    lines.append("## Anomaly Detection\n")
    anomalies = analysis_results.get("anomalies")
    if anomalies is not None and len(anomalies) > 0:
        n_idle = len(anomalies[anomalies["anomaly_type"] == "excessive_idle"])
        n_mtg = len(anomalies[anomalies["anomaly_type"] == "excessive_meetings"])
        lines.append(f"- **Excessive idle days**: {n_idle}")
        lines.append(f"- **Excessive meeting days**: {n_mtg}")
        lines.append(f"- **Total anomalous employee-days**: {len(anomalies)}")
    else:
        lines.append("No significant anomalies detected.")
    lines.append("")

    # ── Key Insights ─────────────────────────────────────────────
    lines.append("## 💡 Key Insights\n")
    for i, insight in enumerate(insights, 1):
        lines.append(f"{i}. {insight}")
    lines.append("")

    # ── Recommendations ──────────────────────────────────────────
    lines.append("## ✅ Recommendations\n")
    for i, rec in enumerate(recommendations, 1):
        lines.append(f"{i}. {rec}")
    lines.append("")

    # ── Visualizations ───────────────────────────────────────────
    lines.append("## 📈 Visualizations\n")
    plots = [
        ("work_hours_trend.png", "Daily Work Hours Trend"),
        ("meeting_load_trend.png", "Meeting Load Over Time"),
        ("activity_distribution.png", "Activity Distribution by Day"),
        ("hourly_heatmap.png", "Hourly Activity Heatmap"),
        ("meeting_vs_productivity.png", "Meeting Duration vs Productivity"),
        ("workhours_vs_productivity.png", "Work Hours vs Productivity"),
        ("employee_clusters.png", "Employee Clusters"),
        ("anomalies.png", "Anomaly Detection"),
    ]
    for fname, title in plots:
        lines.append(f"### {title}\n")
        lines.append(f"![{title}]({plots_dir}/{fname})\n")

    # ── Footer ───────────────────────────────────────────────────
    lines.append("---\n")
    lines.append("*Report generated by Employee Workstyle Analytics System*")

    report_text = "\n".join(lines)

    # Write to file
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"✅ Report saved to {out_path}")
    return report_text
