-- ============================================================
--  User Behavior Analysis — SQL Queries
-- ============================================================

-- ── 1. Engagement Pattern Summary ───────────────────────────
SELECT
    engagement_tier,
    plan,
    COUNT(*)                              AS users,
    ROUND(AVG(engagement_score), 3)       AS avg_engagement,
    ROUND(AVG(sessions_last_30d), 1)      AS avg_sessions_30d,
    ROUND(AVG(health_score), 1)           AS avg_health_score,
    ROUND(AVG(feature_adoption_score), 1) AS avg_feature_adoption,
    ROUND(AVG(mrr), 2)                    AS avg_mrr
FROM clean_users
GROUP BY engagement_tier, plan
ORDER BY avg_engagement DESC;


-- ── 2. High-Risk User Identification ────────────────────────
SELECT
    user_id,
    plan,
    industry,
    country,
    ROUND(engagement_score, 3)       AS engagement_score,
    ROUND(churn_probability, 3)      AS churn_probability,
    days_since_login,
    sessions_last_30d,
    features_used_count,
    ROUND(health_score, 1)           AS health_score,
    ROUND(mrr, 2)                    AS mrr,
    churn_risk_label,
    activity_bucket
FROM clean_users
WHERE is_high_risk = 1
ORDER BY mrr DESC, churn_probability DESC
LIMIT 500;


-- ── 3. Churn Rate by Plan & Segment ─────────────────────────
SELECT
    plan,
    engagement_tier,
    COUNT(*)                                              AS total_users,
    SUM(CASE WHEN is_churned THEN 1 ELSE 0 END)          AS churned,
    ROUND(SUM(CASE WHEN is_churned THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)                         AS churn_rate_pct,
    ROUND(AVG(mrr), 2)                                   AS avg_mrr,
    ROUND(SUM(CASE WHEN is_churned THEN mrr ELSE 0 END), 2) AS mrr_at_risk
FROM clean_users
GROUP BY plan, engagement_tier
ORDER BY churn_rate_pct DESC;


-- ── 4. Feature Adoption vs Retention ────────────────────────
SELECT
    features_used_count,
    COUNT(*)                                              AS users,
    ROUND(AVG(engagement_score), 3)                      AS avg_engagement,
    ROUND(AVG(churn_probability), 3)                     AS avg_churn_prob,
    ROUND(SUM(CASE WHEN is_churned THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)                         AS actual_churn_rate_pct
FROM clean_users
GROUP BY features_used_count
ORDER BY features_used_count;


-- ── 5. Cohort Retention Analysis ────────────────────────────
SELECT
    cohort_month,
    cohort_size,
    churned,
    ROUND(retention_rate, 2)          AS retention_rate_pct,
    ROUND(churn_rate, 2)              AS churn_rate_pct,
    ROUND(mrr_total, 2)               AS total_mrr,
    ROUND(avg_mrr_per_user, 2)        AS avg_mrr_per_user,
    ROUND(avg_engagement, 3)          AS avg_engagement_score
FROM cohort_retention
ORDER BY cohort_month;


-- ── 6. Acquisition Channel Quality ──────────────────────────
SELECT
    acquisition_source,
    COUNT(*)                               AS users,
    ROUND(AVG(engagement_score), 3)        AS avg_engagement,
    ROUND(AVG(health_score), 1)            AS avg_health_score,
    ROUND(SUM(CASE WHEN is_churned THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)           AS churn_rate_pct,
    ROUND(SUM(mrr), 2)                     AS total_mrr,
    ROUND(AVG(mrr), 2)                     AS avg_mrr,
    SUM(CASE WHEN plan != 'Free' THEN 1 ELSE 0 END) AS paid_users
FROM clean_users
GROUP BY acquisition_source
ORDER BY avg_engagement DESC;


-- ── 7. Upgrade Candidate Prioritisation ─────────────────────
SELECT
    user_id,
    plan,
    ROUND(engagement_score, 3)        AS engagement_score,
    features_used_count,
    sessions_last_30d,
    ROUND(upgrade_priority, 1)        AS upgrade_priority_score,
    days_since_login
FROM upgrade_candidates
WHERE upgrade_priority > 70
ORDER BY upgrade_priority DESC
LIMIT 200;


-- ── 8. Behavioral Engagement KPIs ───────────────────────────
SELECT
    u.plan,
    ROUND(AVG(e.total_events), 1)      AS avg_events_per_user,
    ROUND(AVG(e.unique_actions), 1)    AS avg_unique_actions,
    ROUND(AVG(e.unique_features), 1)   AS avg_features_explored,
    ROUND(AVG(e.avg_duration_sec)/60, 1) AS avg_session_min,
    ROUND(AVG(e.error_rate), 2)        AS avg_error_rate_pct
FROM event_aggregations e
JOIN clean_users u ON e.user_id = u.user_id
GROUP BY u.plan
ORDER BY avg_events_per_user DESC;


-- ── 9. Dormant User Re-engagement Targets ───────────────────
SELECT
    user_id,
    plan,
    industry,
    acquisition_source,
    days_since_login,
    sessions_last_30d,
    ROUND(engagement_score, 3)        AS engagement_score,
    ROUND(mrr, 2)                     AS mrr,
    features_used_count,
    support_tickets
FROM clean_users
WHERE activity_bucket IN ('1-3 Months', 'Dormant')
  AND is_churned = 0
  AND plan != 'Free'
ORDER BY mrr DESC, days_since_login DESC
LIMIT 500;


-- ── 10. NPS Score Segmentation ──────────────────────────────
SELECT
    CASE
        WHEN nps_score >= 9 THEN 'Promoter'
        WHEN nps_score >= 7 THEN 'Passive'
        ELSE 'Detractor'
    END                                AS nps_segment,
    plan,
    COUNT(*)                           AS respondents,
    ROUND(AVG(engagement_score), 3)    AS avg_engagement,
    ROUND(AVG(health_score), 1)        AS avg_health_score,
    ROUND(AVG(mrr), 2)                 AS avg_mrr,
    ROUND(SUM(CASE WHEN is_churned THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)       AS churn_rate_pct
FROM clean_users
WHERE nps_score IS NOT NULL
GROUP BY nps_segment, plan
ORDER BY nps_segment, plan;
