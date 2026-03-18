"""
ETL Pipeline — User Behavior Analysis
Cleans user data, engineers behavioral features, applies RFM segmentation,
scores churn risk, and outputs retention-ready datasets.
"""

import pandas as pd
import numpy as np
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

BASE = os.path.dirname(__file__)
DATA = os.path.join(BASE, "data")
OUT  = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)


# ── EXTRACT ────────────────────────────────────────────────────────────────────
def extract():
    log.info("EXTRACT ▸ Loading raw files...")
    users   = pd.read_csv(os.path.join(DATA, "users.csv"),             parse_dates=["signup_date"])
    events  = pd.read_csv(os.path.join(DATA, "events.csv"),            parse_dates=["event_date"])
    cohorts = pd.read_csv(os.path.join(DATA, "cohort_retention.csv"))
    log.info(f"  Users:   {len(users):,}")
    log.info(f"  Events:  {len(events):,}")
    log.info(f"  Cohorts: {len(cohorts):,}")
    return users, events, cohorts


# ── VALIDATE ───────────────────────────────────────────────────────────────────
def validate(users):
    log.info("VALIDATE ▸ Running data quality checks...")
    issues = 0

    for col in ["user_id", "signup_date", "plan", "engagement_score"]:
        n = users[col].isnull().sum()
        if n:
            log.warning(f"  '{col}' has {n} nulls")
            issues += 1

    # Score range
    out_of_range = ((users["engagement_score"] < 0) | (users["engagement_score"] > 1)).sum()
    if out_of_range:
        log.warning(f"  {out_of_range} engagement_score values outside [0,1]")
        issues += 1

    dups = users["user_id"].duplicated().sum()
    if dups:
        log.warning(f"  {dups} duplicate user_ids")
        issues += 1

    if issues == 0:
        log.info("  ✓ All quality checks passed")
    return issues


# ── TRANSFORM ──────────────────────────────────────────────────────────────────
def transform(users, events, cohorts):
    log.info("TRANSFORM ▸ Engineering features...")

    # ── Basic cleaning
    users = users.drop_duplicates(subset="user_id")
    users["engagement_score"] = users["engagement_score"].clip(0, 1)

    # ── Tenure in days
    reference_date = pd.Timestamp("2025-12-31")
    users["tenure_days"] = (reference_date - users["signup_date"]).dt.days

    # ── Engagement tier (Quantile-based)
    users["engagement_tier"] = pd.qcut(
        users["engagement_score"],
        q=4,
        labels=["Low", "Medium", "High", "Champion"],
    )

    # ── Activity recency bucket
    users["activity_bucket"] = pd.cut(
        users["days_since_login"],
        bins=[-1, 3, 7, 14, 30, 90, float("inf")],
        labels=["Today", "This Week", "2 Weeks", "This Month", "1-3 Months", "Dormant"],
    )

    # ── Churn risk label (for ML / segmentation)
    def churn_risk(prob):
        if prob >= 0.65:  return "High Risk"
        if prob >= 0.40:  return "Medium Risk"
        return "Low Risk"
    users["churn_risk_label"] = users["churn_probability"].apply(churn_risk)

    # ── Feature adoption score (0–100)
    users["feature_adoption_score"] = (users["features_used_count"] / 10 * 100).round(1)

    # ── Health score composite (weighted)
    users["health_score"] = (
        0.40 * users["engagement_score"] * 100 +
        0.25 * (1 - users["churn_probability"]) * 100 +
        0.20 * users["feature_adoption_score"] +
        0.15 * (users["sessions_last_30d"] / users["sessions_last_30d"].max() * 100)
    ).round(1)

    # ── High-risk segment
    users["is_high_risk"] = (
        (users["churn_risk_label"] == "High Risk") &
        (users["days_since_login"] >= 14)
    )

    log.info("  ✓ Engagement tiers assigned")
    log.info("  ✓ Activity buckets classified")
    log.info("  ✓ Churn risk labels applied")
    log.info("  ✓ Feature adoption scored")
    log.info("  ✓ Health scores computed")

    # ── Event aggregations
    event_agg = events.groupby("user_id").agg(
        total_events       = ("action",       "count"),
        unique_actions     = ("action",       "nunique"),
        unique_features    = ("feature",      "nunique"),
        avg_duration_sec   = ("duration_sec", "mean"),
        error_rate         = ("success",      lambda x: (~x).mean()),
        last_event_date    = ("event_date",   "max"),
    ).reset_index()
    event_agg["avg_duration_sec"] = event_agg["avg_duration_sec"].round(1)
    event_agg["error_rate"]       = (event_agg["error_rate"] * 100).round(2)

    # ── Plan upgrade candidates
    upgrade_candidates = users[
        (users["plan"].isin(["Free", "Starter"])) &
        (users["engagement_score"] > 0.65) &
        (users["features_used_count"] >= 6)
    ][["user_id", "plan", "engagement_score", "features_used_count", "sessions_last_30d"]].copy()
    upgrade_candidates["upgrade_priority"] = (
        upgrade_candidates["engagement_score"] * 100 + upgrade_candidates["features_used_count"] * 5
    ).round(1)
    upgrade_candidates = upgrade_candidates.sort_values("upgrade_priority", ascending=False)

    log.info(f"  Upgrade candidates: {len(upgrade_candidates):,}")
    log.info(f"  High-risk users:    {users['is_high_risk'].sum():,}")

    return users, event_agg, upgrade_candidates, cohorts


# ── LOAD ───────────────────────────────────────────────────────────────────────
def load(users, event_agg, upgrades, cohorts):
    log.info("LOAD ▸ Writing outputs...")
    mapping = {
        "clean_users.csv":         users,
        "event_aggregations.csv":  event_agg,
        "upgrade_candidates.csv":  upgrades,
        "cohort_retention.csv":    cohorts,
    }
    for fname, df in mapping.items():
        path = os.path.join(OUT, fname)
        df.to_csv(path, index=False)
        log.info(f"  Wrote {fname}: {len(df):,} rows")


# ── SUMMARY ────────────────────────────────────────────────────────────────────
def summary(users, upgrades):
    churned      = users["is_churned"].sum()
    high_risk    = users["is_high_risk"].sum()
    avg_eng      = users["engagement_score"].mean()
    avg_health   = users["health_score"].mean()
    total_mrr    = users["mrr"].sum()
    at_risk_mrr  = users[users["is_high_risk"]]["mrr"].sum()

    print("\n" + "═" * 55)
    print("  USER BEHAVIOR ANALYSIS — ETL SUMMARY")
    print("═" * 55)
    print(f"  Total Users          : {len(users):>12,}")
    print(f"  Churned Users        : {churned:>12,}")
    print(f"  High-Risk Users      : {high_risk:>12,}")
    print(f"  Upgrade Candidates   : {len(upgrades):>12,}")
    print(f"  Avg Engagement Score : {avg_eng:>12.3f}")
    print(f"  Avg Health Score     : {avg_health:>12.1f}")
    print(f"  Total MRR            : ${total_mrr:>13,.0f}")
    print(f"  At-Risk MRR          : ${at_risk_mrr:>13,.0f}")
    print("═" * 55 + "\n")


if __name__ == "__main__":
    users, events, cohorts = extract()
    validate(users)
    users, event_agg, upgrades, cohorts = transform(users, events, cohorts)
    load(users, event_agg, upgrades, cohorts)
    summary(users, upgrades)
    log.info("✅ ETL pipeline complete. Outputs in /outputs/")
