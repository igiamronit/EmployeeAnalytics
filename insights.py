"""
insights.py
============
Rule-based insight and recommendation engine.

Reads analysis results and emits plain-English insights and recommendations.
"""


def generate_insights(analysis_results: dict) -> list[str]:
    """
    Generate plain-English insight strings from analysis results.

    Parameters
    ----------
    analysis_results : dict
        Output of analysis_engine.run_full_analysis().

    Returns
    -------
    list of insight strings
    """
    insights = []

    # ── Correlation insights ─────────────────────────────────────
    corrs = analysis_results.get("correlations", {})

    mtg = corrs.get("meeting_vs_productivity", {})
    if mtg:
        r = mtg["r"]
        if r < -0.3:
            insights.append(
                f"📉 Meeting time has a {mtg['strength']} negative correlation with productivity "
                f"(r = {r:.3f}). More meetings generally mean lower output."
            )
        elif r > 0.1:
            insights.append(
                f"📈 Meeting time shows a slight positive correlation with productivity (r = {r:.3f})."
            )

    coding = corrs.get("coding_vs_productivity", {})
    if coding:
        r = coding["r"]
        if r > 0.3:
            insights.append(
                f"💻 Coding time has a {coding['strength']} positive correlation with productivity "
                f"(r = {r:.3f}). Employees who code more tend to perform better."
            )

    idle = corrs.get("idle_vs_productivity", {})
    if idle:
        r = idle["r"]
        if r < -0.3:
            insights.append(
                f"⏸️ Idle time strongly correlates with lower productivity (r = {r:.3f})."
            )

    # ── Threshold insights ───────────────────────────────────────
    thresholds = analysis_results.get("thresholds", {})

    mtg_t = thresholds.get("meeting", {})
    if mtg_t:
        insights.append(
            f"⏰ Productivity peaks when daily meeting time is in the {mtg_t['best_range']} range "
            f"and drops most in the {mtg_t['worst_range']} range."
        )

    wh_t = thresholds.get("work_hours", {})
    if wh_t:
        insights.append(
            f"🕐 Optimal work-hour range is {wh_t['best_range']}; "
            f"productivity is lowest at {wh_t['worst_range']}."
        )

    # ── Cluster insights ─────────────────────────────────────────
    clusters = analysis_results.get("clusters", {})
    profiles = clusters.get("profiles", {})
    if profiles:
        best_cluster = max(profiles, key=lambda c: profiles[c].get("avg_productivity", 0))
        bp = profiles[best_cluster]
        insights.append(
            f"🏆 The highest-performing cluster (Cluster {best_cluster}) averages "
            f"{bp['avg_coding']:.0f} min coding, {bp['avg_meeting']:.0f} min meetings, "
            f"and {bp['avg_idle']:.0f} min idle per day."
        )

    # ── Performance tier insights ────────────────────────────────
    perf = analysis_results.get("performance_groups", {})
    tier_profiles = perf.get("tier_profiles", {})
    if "High" in tier_profiles and "Low" in tier_profiles:
        hi = tier_profiles["High"]
        lo = tier_profiles["Low"]
        insights.append(
            f"🌟 High performers average {hi['avg_coding_min']} min coding vs "
            f"{lo['avg_coding_min']} min for low performers — "
            f"a {hi['avg_coding_min'] - lo['avg_coding_min']:.0f} min gap."
        )
        insights.append(
            f"🔻 Low performers spend {lo['avg_idle_min']} min idle/day vs "
            f"{hi['avg_idle_min']} min for top performers."
        )

    # ── Anomaly insights ─────────────────────────────────────────
    anomalies = analysis_results.get("anomalies")
    if anomalies is not None and len(anomalies) > 0:
        n_idle = len(anomalies[anomalies["anomaly_type"] == "excessive_idle"])
        n_mtg = len(anomalies[anomalies["anomaly_type"] == "excessive_meetings"])
        insights.append(
            f"⚠️ Detected {n_idle + n_mtg} anomalous employee-days: "
            f"{n_idle} with excessive idle time and {n_mtg} with excessive meetings."
        )

    # ── Hourly pattern insight ───────────────────────────────────
    heatmap = analysis_results.get("hourly_heatmap")
    if heatmap is not None and "coding" in heatmap.columns:
        peak_hour = heatmap["coding"].idxmax()
        insights.append(
            f"🔥 Peak coding activity occurs at {peak_hour}:00. "
            f"Consider protecting this hour from meetings."
        )

    return insights


def generate_recommendations(analysis_results: dict, insights: list[str]) -> list[str]:
    """
    Generate actionable recommendations based on analysis results.
    """
    recs = []
    corrs = analysis_results.get("correlations", {})
    thresholds = analysis_results.get("thresholds", {})
    perf = analysis_results.get("performance_groups", {}).get("tier_profiles", {})

    # ── Meeting recommendations ──────────────────────────────────
    mtg = corrs.get("meeting_vs_productivity", {})
    mtg_t = thresholds.get("meeting", {})
    if mtg.get("r", 0) < -0.2 and mtg_t:
        recs.append(
            f"📅 **Reduce meeting load**: Keep daily meetings within the "
            f"{mtg_t['best_range']} range. Set a company-wide target of ≤2 hours of "
            f"meetings per day."
        )
        recs.append(
            "📅 **Introduce meeting-free blocks**: Designate 10 AM – 1 PM as a "
            "no-meeting zone to protect peak productivity hours."
        )

    # ── Work schedule recommendations ────────────────────────────
    wh_t = thresholds.get("work_hours", {})
    if wh_t:
        recs.append(
            f"🕐 **Optimize work schedules**: The sweet spot is {wh_t['best_range']} "
            f"of focused work per day. Encourage breaks to avoid burnout beyond this."
        )

    # ── Coding / focus blocks ────────────────────────────────────
    if perf and "High" in perf and "Low" in perf:
        diff = perf["High"]["avg_coding_min"] - perf["Low"]["avg_coding_min"]
        if diff > 20:
            recs.append(
                f"💻 **Encourage focused work blocks**: High performers code "
                f"~{diff:.0f} min/day more. Promote 90-minute deep-work sessions."
            )

    # ── Idle time recommendations ────────────────────────────────
    idle_corr = corrs.get("idle_vs_productivity", {})
    if idle_corr.get("r", 0) < -0.3:
        recs.append(
            "⏸️ **Address excessive idle time**: Investigate causes (unclear tasks, "
            "tooling issues, burnout). Provide clearer task queues and check-ins."
        )

    # ── Anomaly follow-up ────────────────────────────────────────
    anomalies = analysis_results.get("anomalies")
    if anomalies is not None and len(anomalies) > 0:
        recs.append(
            "🔍 **Review anomalous days**: Flag the detected anomaly days in 1:1s. "
            "Understand root causes — crunch periods may signal understaffing; "
            "slack days may indicate disengagement."
        )

    # ── General best practices ───────────────────────────────────
    recs.append(
        "📊 **Monitor weekly trends**: Set up a weekly review of these metrics to "
        "catch regressions early."
    )
    recs.append(
        "🤝 **Balance collaboration & focus**: Aim for a balanced activity distribution — "
        "employees with diversified activity profiles tend to score higher."
    )

    return recs
