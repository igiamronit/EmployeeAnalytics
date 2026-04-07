"""
data_processor.py
==================
Cleans raw activity data and builds daily / weekly aggregations.
"""

import pandas as pd
import numpy as np


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess the raw activity DataFrame.

    - Drop rows with missing critical fields
    - Enforce correct dtypes
    - Clip duration outliers
    - Derive time features: date, hour_of_day, day_of_week, day_name
    """
    df = df.copy()

    # Drop rows missing critical columns
    df.dropna(subset=["employee_id", "timestamp", "activity_type", "duration_minutes"], inplace=True)

    # Enforce types
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["duration_minutes"] = pd.to_numeric(df["duration_minutes"], errors="coerce")
    df["productivity_score"] = pd.to_numeric(df["productivity_score"], errors="coerce")

    # Clip extreme durations
    df["duration_minutes"] = df["duration_minutes"].clip(1, 120)

    # Derive time features
    df["date"] = df["timestamp"].dt.date
    df["hour_of_day"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek  # 0=Mon
    df["day_name"] = df["timestamp"].dt.day_name()

    return df.reset_index(drop=True)


def aggregate_daily(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate activity data per employee per day.

    Returns DataFrame with columns:
        employee_id, date, day_of_week, day_name,
        total_work_minutes, meeting_minutes, coding_minutes,
        idle_minutes, communication_minutes,
        activity_count, avg_productivity_score
    """
    # Pivot durations by activity type
    pivot = (
        df.groupby(["employee_id", "date", "activity_type"])["duration_minutes"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    # Ensure all activity columns exist
    for act in ["coding", "meeting", "communication", "idle"]:
        if act not in pivot.columns:
            pivot[act] = 0

    pivot.rename(columns={
        "coding": "coding_minutes",
        "meeting": "meeting_minutes",
        "communication": "communication_minutes",
        "idle": "idle_minutes",
    }, inplace=True)

    pivot["total_work_minutes"] = (
        pivot["coding_minutes"] + pivot["meeting_minutes"] +
        pivot["communication_minutes"] + pivot["idle_minutes"]
    )

    # Activity count & avg productivity
    agg = (
        df.groupby(["employee_id", "date"])
        .agg(
            activity_count=("activity_type", "count"),
            avg_productivity_score=("productivity_score", "mean"),
        )
        .reset_index()
    )

    daily = pivot.merge(agg, on=["employee_id", "date"], how="left")

    # Add day info
    daily["date"] = pd.to_datetime(daily["date"])
    daily["day_of_week"] = daily["date"].dt.dayofweek
    daily["day_name"] = daily["date"].dt.day_name()

    return daily.sort_values(["employee_id", "date"]).reset_index(drop=True)


def aggregate_weekly(daily_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate daily data into weekly summaries per employee.
    """
    df = daily_df.copy()
    df["week"] = pd.to_datetime(df["date"]).dt.isocalendar().week.astype(int)
    df["year"] = pd.to_datetime(df["date"]).dt.isocalendar().year.astype(int)

    weekly = (
        df.groupby(["employee_id", "year", "week"])
        .agg(
            total_work_minutes=("total_work_minutes", "sum"),
            meeting_minutes=("meeting_minutes", "sum"),
            coding_minutes=("coding_minutes", "sum"),
            idle_minutes=("idle_minutes", "sum"),
            communication_minutes=("communication_minutes", "sum"),
            activity_count=("activity_count", "sum"),
            avg_productivity_score=("avg_productivity_score", "mean"),
            days_worked=("date", "nunique"),
        )
        .reset_index()
    )

    return weekly.sort_values(["employee_id", "year", "week"]).reset_index(drop=True)


def process_all(raw_df: pd.DataFrame) -> dict:
    """
    Full processing pipeline.

    Returns
    -------
    dict with keys: 'clean', 'daily', 'weekly'
    """
    clean = clean_data(raw_df)
    daily = aggregate_daily(clean)
    weekly = aggregate_weekly(daily)
    return {"clean": clean, "daily": daily, "weekly": weekly}
