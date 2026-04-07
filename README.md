# Employee Workstyle Analytics

A modular Python pipeline that simulates employee behavioral data and runs statistical analysis to surface productivity insights — correlations, clustering, anomaly detection, and actionable recommendations.

Built as an end-to-end system: generate synthetic data, process it, run analysis, produce visualizations, and serve everything through an interactive Streamlit dashboard.

---

## What It Does

- Generates realistic time-series activity data for 20 employees across 90 days (5 persona archetypes: Coder, Manager, Communicator, Balanced, Procrastinator)
- Cleans and aggregates raw activity logs into daily and weekly summaries
- Runs correlation analysis between work patterns and productivity
- Clusters employees into behavioral groups using KMeans + PCA
- Detects anomalous days (excessive idle time or meetings) using IQR-based outlier detection
- Generates plain-English insights and recommendations from the results
- Outputs a full markdown report with embedded charts
- Serves an interactive Streamlit dashboard with filtering and drill-down

---

## Project Structure

```
EmployeeAnalytics/
├── main.py                 # CLI entry point — runs the full pipeline
├── dashboard.py            # Streamlit interactive dashboard
├── data_generator.py       # Synthetic data generation (personas, hourly patterns, anomalies)
├── data_processor.py       # Cleaning, daily/weekly aggregation
├── analysis_engine.py      # Trends, correlations, clustering, thresholds, anomaly detection
├── visualizer.py           # Matplotlib/Seaborn chart generation (8 plot types)
├── insights.py             # Rule-based insight and recommendation engine
├── report_generator.py     # Assembles the final markdown report
├── requirements.txt
└── output/
    ├── processed_data.csv  # Aggregated daily data
    ├── report.md           # Generated analysis report
    └── plots/              # All generated charts (PNG)
```

---

## Technical Details

### Pipeline

The system runs as a sequential 6-step pipeline:

```
generate_data → process_all → run_full_analysis → generate_all_plots → generate_insights → generate_report
```

### Data Generation

`data_generator.py` creates ~12,000–15,000 rows of synthetic activity records. Each row represents one activity block for an employee at a specific hour. The generator uses:

- **5 persona archetypes** with different activity distributions (e.g., Coders spend ~45% of time coding, Procrastinators have ~55% idle time)
- **Hourly weight profiles** — coding peaks in the morning, meetings cluster mid-day
- **Day-of-week modifiers** — Mondays/Tuesdays have more meetings, Fridays have more idle time
- **Injected anomalies** at a configurable rate (~5%) for testing the anomaly detector

### Analysis Engine

`analysis_engine.py` runs five analyses:

| Analysis | Method | Output |
|---|---|---|
| Time-series trends | Rolling averages (7-day window) | Smoothed trend lines |
| Correlations | Pearson r between metric pairs | Strength/direction classification |
| Productivity thresholds | Binning meeting hours and work hours | Optimal ranges for productivity |
| Employee clustering | KMeans (k=3) on activity distributions, projected via PCA | Cluster assignments and profiles |
| Anomaly detection | IQR method on idle and meeting minutes | Flagged employee-days with anomaly type |

### Insight Engine

`insights.py` is a rule-based system — no ML. It reads the analysis results and fires rules like:

- If coding correlation > 0.4 → generate insight about coding's impact on productivity
- If a cluster has avg idle > 50 min → flag it
- If high vs low performers have a coding gap > 60 min → call it out

Same approach for recommendations — thresholds trigger specific actionable suggestions.

### Dashboard

`dashboard.py` is a Streamlit app with 6 tabs:

1. **Overview** — KPI cards and activity distribution bar chart
2. **Time-Series** — Work hours trend, meeting load, hourly heatmap
3. **Correlations** — Summary table + scatter plots with trend lines
4. **Clusters** — Cluster profiles table + PCA scatter map
5. **Anomalies** — Anomaly table + time-series overlay
6. **Report** — Insights, recommendations, and report download

All data is generated and cached on first load via `@st.cache_data`.

---

## Setup

```bash
pip install -r requirements.txt
```

### Run the full pipeline (CLI)

```bash
python main.py
```

This generates the processed data, all plots, and the markdown report in `output/`.

### Launch the dashboard

```bash
streamlit run dashboard.py
```

---

## Results

Analysis ran on 20 employees over 64 working days (Jan–Mar 2026). Average productivity score: **66.9/100**.

### Key Findings

**Correlations:**
- Coding time has a strong positive correlation with productivity (r = 0.579)
- Idle time negatively correlates with productivity (r = -0.440)
- Meetings have a weak negative effect (r = -0.259)

**Performance tiers:**
- High performers average 208 min coding/day vs 100 min for low performers
- Low performers spend 2x more time idle (49 min vs 24 min)
- Optimal work window is 6–8 hours/day

**Anomalies:** 53 anomalous employee-days detected — 31 excessive idle, 22 excessive meetings.

### Plots

#### Daily Work Hours Trend
![Daily work hours with 7-day rolling average](output/plots/work_hours_trend.png)

#### Meeting Load Over Time
![Meeting minutes over time](output/plots/meeting_load_trend.png)

#### Activity Distribution by Day of Week
![Stacked bar chart of activity breakdown](output/plots/activity_distribution.png)

#### Hourly Activity Heatmap
![Heatmap showing activity intensity by hour and type](output/plots/hourly_heatmap.png)

#### Meeting Duration vs Productivity
![Scatter plot with trend line](output/plots/meeting_vs_productivity.png)

#### Work Hours vs Productivity
![Scatter plot with trend line](output/plots/workhours_vs_productivity.png)

#### Employee Clusters (PCA Projection)
![KMeans clusters projected onto PCA axes](output/plots/employee_clusters.png)

#### Anomaly Detection
![Anomalous days overlaid on idle and meeting time series](output/plots/anomalies.png)

---

## Dependencies

- pandas
- numpy
- matplotlib
- seaborn
- scikit-learn
- streamlit
