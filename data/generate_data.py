"""
Dataset Generator — User Behavior Analysis
Generates 100K+ user records with session events, engagement scores,
behavioral segments, and churn indicators.
"""

import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker()
np.random.seed(77)
random.seed(77)

OUTPUT_DIR = os.path.dirname(__file__)

PLANS        = ["Free", "Starter", "Pro", "Enterprise"]
PLAN_W       = [0.45, 0.28, 0.18, 0.09]
FEATURES     = ["Dashboard", "Reports", "Analytics", "Export", "API",
                "Collaboration", "Alerts", "Integrations", "AI Insights", "Custom Views"]
INDUSTRIES   = ["SaaS", "E-commerce", "Finance", "Healthcare", "Education",
                "Media", "Gaming", "Logistics", "Real Estate", "Consulting"]
SOURCES      = ["Organic Search", "Paid Ads", "Referral", "Social", "Email", "Direct", "App Store"]
DEVICES      = ["Desktop", "Mobile", "Tablet"]
COUNTRIES    = ["United States","United Kingdom","Canada","Germany","India",
                "Australia","France","Brazil","Japan","Netherlands"]
ACTIONS      = ["page_view","feature_click","report_generate","export_data",
                "invite_sent","api_call","alert_created","dashboard_created",
                "comment_added","file_uploaded","search_performed","help_viewed"]
N_USERS      = 105_000
START        = datetime(2023, 1, 1)
END          = datetime(2025, 12, 31)


def random_date(start, end):
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def generate_users():
    print("Generating user profiles...")
    records = []
    for i in range(N_USERS):
        signup_date   = random_date(START, END)
        plan          = random.choices(PLANS, PLAN_W)[0]
        industry      = random.choice(INDUSTRIES)
        source        = random.choice(SOURCES)
        country       = random.choice(COUNTRIES)
        device        = random.choice(DEVICES)

        # Engagement model based on plan
        eng_base = {"Free": 0.3, "Starter": 0.55, "Pro": 0.72, "Enterprise": 0.85}[plan]
        engagement_score = round(np.clip(np.random.normal(eng_base, 0.15), 0.05, 1.0), 4)

        # Churn probability inverse to engagement
        churn_prob = round(np.clip(1 - engagement_score + np.random.normal(0, 0.1), 0, 1), 4)
        is_churned = random.random() < churn_prob * 0.3
        churn_date = (signup_date + timedelta(days=random.randint(30, 365))
                      if is_churned else None)

        # Session counts
        sessions_last_7d  = max(0, int(np.random.poisson(eng_base * 5)))
        sessions_last_30d = max(0, int(np.random.poisson(eng_base * 18)))
        sessions_total    = max(1, int(np.random.poisson(eng_base * 80)))

        # Feature adoption
        features_used = random.sample(FEATURES, k=min(len(FEATURES),
                                       int(eng_base * 10 + random.randint(0, 4))))

        # MRR (Monthly Recurring Revenue)
        mrr_map = {"Free": 0, "Starter": 29, "Pro": 99, "Enterprise": 499}
        mrr     = mrr_map[plan] * random.uniform(0.85, 1.15) if plan != "Free" else 0

        records.append({
            "user_id":             f"USR-{i+1:07d}",
            "signup_date":         signup_date.strftime("%Y-%m-%d"),
            "plan":                plan,
            "industry":            industry,
            "acquisition_source":  source,
            "country":             country,
            "primary_device":      device,
            "company_size":        random.choice(["1-10", "11-50", "51-200", "201-500", "500+"]),
            "engagement_score":    engagement_score,
            "churn_probability":   churn_prob,
            "is_churned":          is_churned,
            "churn_date":          churn_date.strftime("%Y-%m-%d") if churn_date else None,
            "sessions_last_7d":    sessions_last_7d,
            "sessions_last_30d":   sessions_last_30d,
            "sessions_total":      sessions_total,
            "features_used_count": len(features_used),
            "features_used":       "|".join(features_used),
            "mrr":                 round(mrr, 2),
            "nps_score":           random.choice(range(1, 11)) if random.random() > 0.4 else None,
            "support_tickets":     max(0, int(np.random.poisson((1 - engagement_score) * 3))),
            "days_since_login":    max(0, int(np.random.exponential(10 / (engagement_score + 0.1)))),
            "avg_session_minutes": round(max(0.5, np.random.lognormal(3.0, 0.7)), 1),
        })
    return pd.DataFrame(records)


def generate_events(users_df):
    print("Generating event stream (this may take a moment)...")
    records = []
    # Sample 10K users for event detail (representative)
    sample_users = users_df.sample(n=10_000, random_state=42)

    for _, user in sample_users.iterrows():
        n_events = max(1, int(user["engagement_score"] * 50 + random.randint(0, 20)))
        signup   = datetime.strptime(user["signup_date"], "%Y-%m-%d")
        cutoff   = datetime.strptime(user["churn_date"], "%Y-%m-%d") if pd.notna(user["churn_date"]) and user["churn_date"] else END

        for _ in range(n_events):
            evt_date  = random_date(signup, min(cutoff, END))
            action    = random.choice(ACTIONS)
            records.append({
                "user_id":      user["user_id"],
                "event_date":   evt_date.strftime("%Y-%m-%d"),
                "event_time":   evt_date.strftime("%H:%M:%S"),
                "action":       action,
                "feature":      random.choice(FEATURES),
                "session_id":   f"SES-{random.randint(100000, 999999)}",
                "duration_sec": max(1, int(np.random.exponential(180))),
                "device":       user["primary_device"],
                "plan":         user["plan"],
                "country":      user["country"],
                "success":      random.random() > 0.05,
                "error_code":   None if random.random() > 0.05 else random.choice(["E400","E403","E500","E503"]),
            })
    return pd.DataFrame(records)


def generate_cohorts(users_df):
    print("Generating cohort retention table...")
    users_df["signup_date"] = pd.to_datetime(users_df["signup_date"])
    users_df["cohort_month"] = users_df["signup_date"].dt.to_period("M")
    cohorts = (
        users_df.groupby("cohort_month")
        .agg(
            cohort_size    = ("user_id",          "count"),
            avg_engagement = ("engagement_score", "mean"),
            churned        = ("is_churned",        "sum"),
            mrr_total      = ("mrr",               "sum"),
        ).reset_index()
    )
    cohorts["retention_rate"]  = (1 - cohorts["churned"] / cohorts["cohort_size"]) * 100
    cohorts["churn_rate"]      = (cohorts["churned"] / cohorts["cohort_size"] * 100).round(2)
    cohorts["avg_mrr_per_user"] = (cohorts["mrr_total"] / cohorts["cohort_size"]).round(2)
    cohorts["cohort_month"]    = cohorts["cohort_month"].astype(str)
    return cohorts


if __name__ == "__main__":
    users_df  = generate_users()
    events_df = generate_events(users_df)
    cohort_df = generate_cohorts(users_df)

    users_df.to_csv(  f"{OUTPUT_DIR}/users.csv",         index=False)
    events_df.to_csv( f"{OUTPUT_DIR}/events.csv",        index=False)
    cohort_df.to_csv( f"{OUTPUT_DIR}/cohort_retention.csv", index=False)

    print(f"\n✅ Users:    {len(users_df):,} records")
    print(f"✅ Events:   {len(events_df):,} records")
    print(f"✅ Cohorts:  {len(cohort_df):,} rows")
    print(f"Files saved to: {OUTPUT_DIR}")
