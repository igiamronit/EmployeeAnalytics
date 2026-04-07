# 📊 Employee Workstyle Analytics Report

*Generated on 2026-04-06 22:26*

---

## Executive Summary

- **Employees analyzed**: 20
- **Working days covered**: 64
- **Average productivity score**: 66.9/100
- **Date range**: 2026-01-01 00:00:00 → 2026-03-31 00:00:00

## Correlation Analysis

| Metric Pair | r | Strength | Direction |
|---|---|---|---|
| Meeting Vs Productivity | -0.259 | weak | negative |
| Coding Vs Productivity | 0.579 | strong | positive |
| Idle Vs Productivity | -0.440 | moderate | negative |
| Work Hours Vs Productivity | 0.307 | moderate | positive |

## Productivity Thresholds

### Meeting
- **Best range**: 0-1h
- **Worst range**: 4h+

| Bin | Avg Productivity |
|---|---|
| 0-1h | 67.4 |
| 1-2h | 65.2 |
| 2-3h | 61.7 |
| 3-4h | 58.3 |
| 4h+ | 56.0 |

### Work Hours
- **Best range**: 6-8h
- **Worst range**: 0-4h

| Bin | Avg Productivity |
|---|---|
| 0-4h | 62.6 |
| 4-6h | 68.0 |
| 6-8h | 76.3 |

## Employee Clusters

| Cluster | Avg Coding (min) | Avg Meeting (min) | Avg Idle (min) | Avg Productivity |
|---|---|---|---|---|
| 0 | 238 | 23 | 25 | 83.2 |
| 1 | 97 | 54 | 67 | 44.3 |
| 2 | 135 | 79 | 24 | 69.0 |

## Performance Tiers

| Tier | Employees | Coding | Meeting | Idle | Communication | Productivity |
|---|---|---|---|---|---|---|
| High | 7 | 207.9 | 40.1 | 24.2 | 18.9 | 80.3 |
| Medium | 6 | 134.0 | 67.2 | 24.1 | 41.0 | 70.1 |
| Low | 7 | 99.9 | 81.1 | 49.4 | 20.0 | 50.7 |

## Anomaly Detection

- **Excessive idle days**: 31
- **Excessive meeting days**: 22
- **Total anomalous employee-days**: 53

## 💡 Key Insights

1. 💻 Coding time has a strong positive correlation with productivity (r = 0.579). Employees who code more tend to perform better.
2. ⏸️ Idle time strongly correlates with lower productivity (r = -0.440).
3. ⏰ Productivity peaks when daily meeting time is in the 0-1h range and drops most in the 4h+ range.
4. 🕐 Optimal work-hour range is 6-8h; productivity is lowest at 0-4h.
5. 🏆 The highest-performing cluster (Cluster 0) averages 238 min coding, 23 min meetings, and 25 min idle per day.
6. 🌟 High performers average 207.9 min coding vs 99.9 min for low performers — a 108 min gap.
7. 🔻 Low performers spend 49.4 min idle/day vs 24.2 min for top performers.
8. ⚠️ Detected 53 anomalous employee-days: 31 with excessive idle time and 22 with excessive meetings.
9. 🔥 Peak coding activity occurs at 8:00. Consider protecting this hour from meetings.

## ✅ Recommendations

1. 📅 **Reduce meeting load**: Keep daily meetings within the 0-1h range. Set a company-wide target of ≤2 hours of meetings per day.
2. 📅 **Introduce meeting-free blocks**: Designate 10 AM – 1 PM as a no-meeting zone to protect peak productivity hours.
3. 🕐 **Optimize work schedules**: The sweet spot is 6-8h of focused work per day. Encourage breaks to avoid burnout beyond this.
4. 💻 **Encourage focused work blocks**: High performers code ~108 min/day more. Promote 90-minute deep-work sessions.
5. ⏸️ **Address excessive idle time**: Investigate causes (unclear tasks, tooling issues, burnout). Provide clearer task queues and check-ins.
6. 🔍 **Review anomalous days**: Flag the detected anomaly days in 1:1s. Understand root causes — crunch periods may signal understaffing; slack days may indicate disengagement.
7. 📊 **Monitor weekly trends**: Set up a weekly review of these metrics to catch regressions early.
8. 🤝 **Balance collaboration & focus**: Aim for a balanced activity distribution — employees with diversified activity profiles tend to score higher.

## 📈 Visualizations

### Daily Work Hours Trend

![Daily Work Hours Trend](plots/work_hours_trend.png)

### Meeting Load Over Time

![Meeting Load Over Time](plots/meeting_load_trend.png)

### Activity Distribution by Day

![Activity Distribution by Day](plots/activity_distribution.png)

### Hourly Activity Heatmap

![Hourly Activity Heatmap](plots/hourly_heatmap.png)

### Meeting Duration vs Productivity

![Meeting Duration vs Productivity](plots/meeting_vs_productivity.png)

### Work Hours vs Productivity

![Work Hours vs Productivity](plots/workhours_vs_productivity.png)

### Employee Clusters

![Employee Clusters](plots/employee_clusters.png)

### Anomaly Detection

![Anomaly Detection](plots/anomalies.png)

---
