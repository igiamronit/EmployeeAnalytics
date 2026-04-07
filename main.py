"""
main.py
========
Entry point: orchestrates the full Employee Workstyle Analytics pipeline.

Usage:
    python main.py
"""

import os
import sys
import time

# Fix Windows console encoding for Unicode characters
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from data_generator import generate_data
from data_processor import process_all
from analysis_engine import run_full_analysis
from visualizer import generate_all_plots
from insights import generate_insights, generate_recommendations
from report_generator import generate_report


def main():
    OUTPUT_DIR = "output"
    PLOTS_DIR = os.path.join(OUTPUT_DIR, "plots")
    DATA_PATH = os.path.join(OUTPUT_DIR, "processed_data.csv")
    REPORT_PATH = os.path.join(OUTPUT_DIR, "report.md")

    os.makedirs(PLOTS_DIR, exist_ok=True)

    print("=" * 60)
    print("  EMPLOYEE WORKSTYLE ANALYTICS SYSTEM")
    print("=" * 60)

    # -- Step 1: Generate Data -----------------------------------------
    print("\n[1/6] Generating synthetic employee data...")
    t0 = time.time()
    raw_df = generate_data()
    print(f"   -> Generated {len(raw_df):,} rows for {raw_df['employee_id'].nunique()} employees "
          f"({time.time() - t0:.1f}s)")

    # -- Step 2: Process Data ------------------------------------------
    print("\n[2/6] Processing and aggregating data...")
    t0 = time.time()
    processed = process_all(raw_df)
    clean_df = processed["clean"]
    daily_df = processed["daily"]
    weekly_df = processed["weekly"]

    # Save processed data
    daily_df.to_csv(DATA_PATH, index=False)
    print(f"   -> Daily aggregation: {len(daily_df):,} rows")
    print(f"   -> Weekly aggregation: {len(weekly_df):,} rows")
    print(f"   -> Saved to {DATA_PATH} ({time.time() - t0:.1f}s)")

    # -- Step 3: Analyze -----------------------------------------------
    print("\n[3/6] Running analysis engine...")
    t0 = time.time()
    results = run_full_analysis(daily_df, clean_df)

    n_anomalies = len(results.get("anomalies", []))
    corrs = results.get("correlations", {})
    print(f"   -> Correlations computed: {len(corrs)} pairs")
    print(f"   -> Anomalies detected: {n_anomalies} employee-days")
    print(f"   -> Employees clustered into {len(results['clusters']['profiles'])} groups")
    print(f"   ({time.time() - t0:.1f}s)")

    # -- Step 4: Visualize ---------------------------------------------
    print("\n[4/6] Generating visualizations...")
    t0 = time.time()
    generate_all_plots(daily_df, results, out_dir=PLOTS_DIR)
    n_plots = len([f for f in os.listdir(PLOTS_DIR) if f.endswith(".png")])
    print(f"   -> {n_plots} plots saved ({time.time() - t0:.1f}s)")

    # -- Step 5: Generate Insights -------------------------------------
    print("\n[5/6] Generating insights & recommendations...")
    t0 = time.time()
    insights = generate_insights(results)
    recommendations = generate_recommendations(results, insights)
    print(f"   -> {len(insights)} insights generated")
    print(f"   -> {len(recommendations)} recommendations generated ({time.time() - t0:.1f}s)")

    # -- Step 6: Generate Report ---------------------------------------
    print("\n[6/6] Writing final report...")
    t0 = time.time()
    generate_report(
        analysis_results=results,
        insights=insights,
        recommendations=recommendations,
        daily_df=daily_df,
        out_path=REPORT_PATH,
        plots_dir="plots",
    )
    print(f"   ({time.time() - t0:.1f}s)")

    # -- Summary -------------------------------------------------------
    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE")
    print("=" * 60)
    print(f"\nOutputs saved to '{OUTPUT_DIR}/':")
    print(f"   - {DATA_PATH}      (processed daily data)")
    print(f"   - {PLOTS_DIR}/          ({n_plots} charts)")
    print(f"   - {REPORT_PATH}       (final markdown report)")
    print(f"\nTo launch the interactive dashboard:")
    print(f"   streamlit run dashboard.py\n")

    # Print insights summary
    print("-" * 60)
    print("TOP INSIGHTS:")
    print("-" * 60)
    for i, insight in enumerate(insights[:5], 1):
        print(f"  {i}. {insight}")

    print("\n" + "-" * 60)
    print("TOP RECOMMENDATIONS:")
    print("-" * 60)
    for i, rec in enumerate(recommendations[:5], 1):
        print(f"  {i}. {rec}")
    print()


if __name__ == "__main__":
    main()
