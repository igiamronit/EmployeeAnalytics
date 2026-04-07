"""
analysis_engine.py
===================
Core analysis module: time-series trends, correlation, clustering,
threshold detection, and anomaly detection.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


# ═══════════════════════════════════════════════════════════════════
# A. TIME-SERIES ANALYSIS
# ═══════════════════════════════════════════════════════════════════

def compute_trends(daily_df: pd.DataFrame, window: int = 7) -> pd.DataFrame:
    """
    Compute rolling averages for key metrics across all employees.

    Returns a date-level DataFrame with raw and rolling-averaged columns.
    """
    overall = (
        daily_df.groupby("date")
        .agg(
            total_work_minutes=("total_work_minutes", "mean"),
            meeting_minutes=("meeting_minutes", "mean"),
            coding_minutes=("coding_minutes", "mean"),
            idle_minutes=("idle_minutes", "mean"),
            avg_productivity=("avg_productivity_score", "mean"),
        )
        .reset_index()
        .sort_values("date")
    )

    for col in ["total_work_minutes", "meeting_minutes", "coding_minutes",
                 "idle_minutes", "avg_productivity"]:
        overall[f"{col}_rolling"] = overall[col].rolling(window, min_periods=1).mean()

    return overall


def detect_peaks_drops(trends_df: pd.DataFrame, col: str = "total_work_minutes",
                       z_thresh: float = 1.8) -> pd.DataFrame:
    """
    Detect peaks and drops using z-score on the given column.

    Returns rows flagged as 'peak', 'drop', or 'normal'.
    """
    df = trends_df.copy()
    mean = df[col].mean()
    std = df[col].std()
    df["z_score"] = (df[col] - mean) / std
    df["peak_drop"] = "normal"
    df.loc[df["z_score"] > z_thresh, "peak_drop"] = "peak"
    df.loc[df["z_score"] < -z_thresh, "peak_drop"] = "drop"
    return df


# ═══════════════════════════════════════════════════════════════════
# B. CORRELATION ANALYSIS
# ═══════════════════════════════════════════════════════════════════

def compute_correlations(daily_df: pd.DataFrame) -> dict:
    """
    Compute Pearson correlations between key metric pairs.

    Returns dict of {pair_name: (r_value, p_description)}.
    """
    from scipy import stats

    pairs = {
        "meeting_vs_productivity": ("meeting_minutes", "avg_productivity_score"),
        "coding_vs_productivity": ("coding_minutes", "avg_productivity_score"),
        "idle_vs_productivity": ("idle_minutes", "avg_productivity_score"),
        "work_hours_vs_productivity": ("total_work_minutes", "avg_productivity_score"),
    }

    results = {}
    for name, (x_col, y_col) in pairs.items():
        mask = daily_df[[x_col, y_col]].dropna().index
        x = daily_df.loc[mask, x_col]
        y = daily_df.loc[mask, y_col]
        r, p = stats.pearsonr(x, y)
        strength = "strong" if abs(r) > 0.5 else "moderate" if abs(r) > 0.3 else "weak"
        direction = "positive" if r > 0 else "negative"
        results[name] = {
            "r": round(r, 3),
            "p_value": round(p, 5),
            "strength": strength,
            "direction": direction,
        }
    return results


def find_productivity_thresholds(daily_df: pd.DataFrame) -> dict:
    """
    Bin meeting & work hours and find where productivity drops.

    Returns dict with threshold findings.
    """
    df = daily_df.copy()
    thresholds = {}

    # Meeting threshold
    df["meeting_bin"] = pd.cut(
        df["meeting_minutes"], bins=[0, 60, 120, 180, 240, 400],
        labels=["0-1h", "1-2h", "2-3h", "3-4h", "4h+"]
    )
    meeting_prod = df.groupby("meeting_bin", observed=True)["avg_productivity_score"].mean()
    if len(meeting_prod) > 0:
        max_bin = meeting_prod.idxmax()
        min_bin = meeting_prod.idxmin()
        thresholds["meeting"] = {
            "best_range": str(max_bin),
            "worst_range": str(min_bin),
            "by_bin": meeting_prod.to_dict(),
        }

    # Work hours threshold
    df["work_bin"] = pd.cut(
        df["total_work_minutes"], bins=[0, 240, 360, 480, 600, 900],
        labels=["0-4h", "4-6h", "6-8h", "8-10h", "10h+"]
    )
    work_prod = df.groupby("work_bin", observed=True)["avg_productivity_score"].mean()
    if len(work_prod) > 0:
        max_bin = work_prod.idxmax()
        min_bin = work_prod.idxmin()
        thresholds["work_hours"] = {
            "best_range": str(max_bin),
            "worst_range": str(min_bin),
            "by_bin": work_prod.to_dict(),
        }

    return thresholds


# ═══════════════════════════════════════════════════════════════════
# C. BEHAVIORAL PATTERNS & CLUSTERING
# ═══════════════════════════════════════════════════════════════════

def cluster_employees(daily_df: pd.DataFrame, n_clusters: int = 3) -> dict:
    """
    Cluster employees by their average activity distribution using KMeans.

    Returns dict with cluster assignments and cluster profiles.
    """
    features = (
        daily_df.groupby("employee_id")
        .agg(
            avg_coding=("coding_minutes", "mean"),
            avg_meeting=("meeting_minutes", "mean"),
            avg_communication=("communication_minutes", "mean"),
            avg_idle=("idle_minutes", "mean"),
            avg_productivity=("avg_productivity_score", "mean"),
        )
        .reset_index()
    )

    feature_cols = ["avg_coding", "avg_meeting", "avg_communication", "avg_idle"]
    X = features[feature_cols].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    features["cluster"] = km.fit_predict(X_scaled)

    # Cluster profiles
    profiles = features.groupby("cluster")[feature_cols + ["avg_productivity"]].mean().to_dict("index")

    # PCA for visualization (2D)
    from sklearn.decomposition import PCA
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_scaled)
    features["pca_x"] = coords[:, 0]
    features["pca_y"] = coords[:, 1]

    return {
        "assignments": features,
        "profiles": profiles,
        "pca_variance": pca.explained_variance_ratio_.tolist(),
    }


def identify_performance_groups(daily_df: pd.DataFrame) -> dict:
    """
    Split employees into high / medium / low performance tiers.
    """
    emp_prod = (
        daily_df.groupby("employee_id")["avg_productivity_score"]
        .mean()
        .reset_index()
        .rename(columns={"avg_productivity_score": "avg_prod"})
    )

    q33 = emp_prod["avg_prod"].quantile(0.33)
    q66 = emp_prod["avg_prod"].quantile(0.66)

    emp_prod["tier"] = pd.cut(
        emp_prod["avg_prod"], bins=[-1, q33, q66, 200],
        labels=["Low", "Medium", "High"]
    )

    tier_profiles = {}
    for tier in ["Low", "Medium", "High"]:
        tier_emps = emp_prod[emp_prod["tier"] == tier]["employee_id"]
        tier_daily = daily_df[daily_df["employee_id"].isin(tier_emps)]
        tier_profiles[tier] = {
            "avg_coding_min": round(tier_daily["coding_minutes"].mean(), 1),
            "avg_meeting_min": round(tier_daily["meeting_minutes"].mean(), 1),
            "avg_idle_min": round(tier_daily["idle_minutes"].mean(), 1),
            "avg_communication_min": round(tier_daily["communication_minutes"].mean(), 1),
            "avg_productivity": round(tier_daily["avg_productivity_score"].mean(), 1),
            "employee_count": len(tier_emps),
        }

    return {"employee_tiers": emp_prod, "tier_profiles": tier_profiles}


# ═══════════════════════════════════════════════════════════════════
# D. ANOMALY DETECTION
# ═══════════════════════════════════════════════════════════════════

def detect_anomalies(daily_df: pd.DataFrame, iqr_factor: float = 1.5) -> pd.DataFrame:
    """
    Detect anomalous employee-days using IQR method on idle and meeting minutes.

    Returns DataFrame of flagged anomalies with reason.
    """
    anomalies = []

    for col, label in [("idle_minutes", "excessive_idle"), ("meeting_minutes", "excessive_meetings")]:
        q1 = daily_df[col].quantile(0.25)
        q3 = daily_df[col].quantile(0.75)
        iqr = q3 - q1
        upper = q3 + iqr_factor * iqr

        flagged = daily_df[daily_df[col] > upper].copy()
        flagged["anomaly_type"] = label
        flagged["threshold"] = round(upper, 1)
        flagged["actual_value"] = flagged[col]
        anomalies.append(flagged[["employee_id", "date", "anomaly_type", "threshold", "actual_value"]])

    if anomalies:
        return pd.concat(anomalies, ignore_index=True).sort_values("date")
    return pd.DataFrame(columns=["employee_id", "date", "anomaly_type", "threshold", "actual_value"])


# ═══════════════════════════════════════════════════════════════════
# FULL ANALYSIS PIPELINE
# ═══════════════════════════════════════════════════════════════════

def run_full_analysis(daily_df: pd.DataFrame, clean_df: pd.DataFrame = None) -> dict:
    """
    Execute all analyses and return a results dictionary.
    """
    results = {}

    # Time-series
    trends = compute_trends(daily_df)
    results["trends"] = trends
    results["peaks_drops_work"] = detect_peaks_drops(trends, "total_work_minutes")
    results["peaks_drops_meetings"] = detect_peaks_drops(trends, "meeting_minutes")

    # Correlations
    results["correlations"] = compute_correlations(daily_df)
    results["thresholds"] = find_productivity_thresholds(daily_df)

    # Clustering
    results["clusters"] = cluster_employees(daily_df)
    results["performance_groups"] = identify_performance_groups(daily_df)

    # Anomalies
    results["anomalies"] = detect_anomalies(daily_df)

    # Hourly heatmap data (needs clean_df with hour_of_day)
    if clean_df is not None:
        heatmap = (
            clean_df.groupby(["hour_of_day", "activity_type"])["duration_minutes"]
            .sum()
            .unstack(fill_value=0)
        )
        results["hourly_heatmap"] = heatmap

    return results
