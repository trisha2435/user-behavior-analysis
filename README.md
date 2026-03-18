# 👥 User Behavior Analysis
### Engagement Segmentation · Churn Prediction · Retention Strategy | Python · SQL

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python) ![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas) ![SQL](https://img.shields.io/badge/SQL-Analytics-336791?logo=postgresql) ![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 🧩 Project Overview

Analyzed **105,000+ user records** and **343,000+ behavioral events** to uncover engagement patterns, identify high-churn-risk segments, and generate actionable retention strategies. Built a composite Health Score model and segmented users into engagement tiers for targeted marketing.

**Problem Statements Solved:**
- No visibility into engagement patterns → SQL & Python analysis of 100K+ user records surfaced behavioral KPIs
- No targeted retention strategy → segmentation identified 20,898 high-risk users and 6,131 upgrade candidates
- Ad-hoc reporting → automated dashboards tracking engagement, cohort retention, NPS, and churn risk

---

## 🗂️ Project Structure

```
project3_user_behavior/
├── data/
│   ├── generate_data.py          # Generates 105K users + events + cohorts
│   ├── users.csv                 # User profiles with plan, industry, engagement
│   ├── events.csv                # 343K behavioral event records
│   └── cohort_retention.csv      # Monthly cohort signup & retention data
├── sql/
│   └── analytics_queries.sql     # 10 production SQL queries
├── outputs/                      # Clean analytics files (auto-created)
├── dashboards/                   # Chart PNGs (auto-created)
├── etl_pipeline.py               # ETL: engagement tiers, churn scoring, health model
├── analysis.py                   # 5-dashboard visualization suite
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Run

```bash
# 1. Clone and navigate
git clone <your-repo-url>
cd project3_user_behavior

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate dataset
python data/generate_data.py

# 4. Run ETL pipeline
python etl_pipeline.py

# 5. Generate dashboards
python analysis.py
```

---

## 🔧 ETL Pipeline Highlights

| Stage | What Happens |
|-------|-------------|
| **Extract** | Loads users, events, and cohort CSVs |
| **Validate** | Null checks on critical fields, score range validation, duplicate detection |
| **Transform** | Engagement tiers (quartile), activity buckets, churn risk labels, feature adoption score, composite health score, upgrade candidate identification |
| **Load** | Writes 4 analytics-ready files |

---

## 🧠 Health Score Model

A composite user health score (0–100) is computed using a weighted formula:

```
Health Score =
  0.40 × Engagement Score (×100)
+ 0.25 × (1 - Churn Probability) (×100)
+ 0.20 × Feature Adoption Score
+ 0.15 × Normalized Session Activity
```

Users scoring below 35 and inactive for 14+ days are flagged as **high-risk**.

---

## 📈 Dashboard Gallery

| Chart | Description |
|-------|-------------|
| `01_engagement_overview.png` | KPI tiles, score distribution, churn risk by plan, activity buckets, health vs churn scatter |
| `02_segmentation.png` | Plan distribution, MRR by plan, acquisition mix, industry MRR, feature adoption |
| `03_cohort_retention.png` | Monthly retention rate, quarterly churn heatmap, avg MRR per cohort |
| `04_feature_adoption.png` | Adoption score distribution, sessions by tier, session duration, health by plan |
| `05_retention_strategy.png` | High-risk users by plan, at-risk MRR, upgrade candidates, feature adoption vs churn insight |

---

## 🗃️ SQL Queries Included

1. Engagement Pattern Summary by tier & plan
2. High-Risk User Identification (top 500 by MRR)
3. Churn Rate by Plan & Segment
4. Feature Adoption vs Retention correlation
5. Cohort Retention Analysis
6. Acquisition Channel Quality scoring
7. Upgrade Candidate Prioritisation
8. Behavioral Event KPIs by plan
9. Dormant User Re-engagement Targets
10. NPS Score Segmentation (Promoters / Passives / Detractors)

---

## 🛠️ Tech Stack

| Tool | Usage |
|------|-------|
| Python 3.10+ | ETL pipeline, scoring models |
| Pandas / NumPy | Feature engineering, cohort analysis |
| Matplotlib / Seaborn | Dashboard visualizations |
| SQL | Behavioral analytics queries |
| Faker | Realistic user profile generation |

---

## 📌 Key Business Insights

- **20,898 high-risk users** identified — representing **$86K+ MRR** at risk
- Users who adopt **6+ features** have 3× lower churn probability vs single-feature users
- **Enterprise plan** users have 4.5× higher health scores than Free users
- **6,131 Free/Starter users** are ready for an upgrade based on usage signals
- Cohort retention averages **~75%** — campaigns targeting the 1-3 month dormant window show highest reactivation ROI
