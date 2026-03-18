"""
User Behavior Analysis — Visualization Dashboard
Engagement patterns, churn risk segmentation, cohort retention,
feature adoption, and retention strategy insights.
Run after etl_pipeline.py.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")

BASE = os.path.dirname(__file__)
OUT  = os.path.join(BASE, "outputs")
VIZ  = os.path.join(BASE, "dashboards")
os.makedirs(VIZ, exist_ok=True)

PALETTE = ["#0F3460", "#16213E", "#E94560", "#533483", "#2ECC71",
           "#F39C12", "#3498DB", "#E74C3C", "#9B59B6", "#1ABC9C"]

plt.rcParams.update({
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.grid":         True,
    "grid.alpha":        0.3,
    "figure.facecolor":  "white",
})


def load():
    users   = pd.read_csv(os.path.join(OUT, "clean_users.csv"),        parse_dates=["signup_date"])
    events  = pd.read_csv(os.path.join(OUT, "event_aggregations.csv"))
    upgrades= pd.read_csv(os.path.join(OUT, "upgrade_candidates.csv"))
    cohorts = pd.read_csv(os.path.join(OUT, "cohort_retention.csv"))
    return users, events, upgrades, cohorts


# ── 1. Engagement & Churn Risk Overview ───────────────────────────────────────
def plot_engagement_overview(users):
    fig = plt.figure(figsize=(20, 12), facecolor="#0D1117")
    fig.suptitle("User Engagement & Churn Risk Dashboard",
                 color="white", fontsize=22, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(3, 4, figure=fig, hspace=0.5, wspace=0.35)

    kpis = [
        ("Total Users",       f"{len(users):,}",                                     "#3498DB"),
        ("High Risk Users",   f"{users['is_high_risk'].sum():,}",                     "#E74C3C"),
        ("Avg Health Score",  f"{users['health_score'].mean():.1f}",                  "#2ECC71"),
        ("At-Risk MRR",       f"${users[users['is_high_risk']]['mrr'].sum():,.0f}",   "#F39C12"),
    ]
    for i, (label, val, color) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor(color)
        ax.text(0.5, 0.60, val,   ha="center", va="center", fontsize=24,
                fontweight="bold", color="white", transform=ax.transAxes)
        ax.text(0.5, 0.18, label, ha="center", va="center", fontsize=10,
                color="white",     transform=ax.transAxes)
        ax.axis("off")

    # Engagement score distribution
    ax2 = fig.add_subplot(gs[1, :2])
    for tier, color in zip(["Low","Medium","High","Champion"],
                            ["#E74C3C","#F39C12","#3498DB","#2ECC71"]):
        sub = users[users["engagement_tier"] == tier]["engagement_score"]
        ax2.hist(sub, bins=30, alpha=0.7, label=tier, color=color, edgecolor="none")
    ax2.set_title("Engagement Score Distribution by Tier", color="white", fontsize=13)
    ax2.tick_params(colors="white")
    ax2.set_facecolor("#161B22")
    ax2.legend(facecolor="#0D1117", labelcolor="white", fontsize=9)
    for sp in ax2.spines.values(): sp.set_color("#30363D")

    # Churn risk by plan
    ax3 = fig.add_subplot(gs[1, 2:])
    risk_plan = users.groupby(["plan","churn_risk_label"]).size().unstack(fill_value=0)
    risk_plan = risk_plan.div(risk_plan.sum(axis=1), axis=0) * 100
    risk_plan = risk_plan.reindex(["Free","Starter","Pro","Enterprise"])
    risk_plan[["High Risk","Medium Risk","Low Risk"]].plot(
        kind="bar", ax=ax3, stacked=True,
        color=["#E74C3C","#F39C12","#2ECC71"], edgecolor="none", width=0.65
    )
    ax3.set_title("Churn Risk Distribution by Plan", color="white", fontsize=13)
    ax3.tick_params(colors="white", axis="both")
    ax3.set_facecolor("#161B22")
    ax3.set_xlabel("")
    ax3.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax3.legend(facecolor="#0D1117", labelcolor="white", fontsize=9)
    for sp in ax3.spines.values(): sp.set_color("#30363D")

    # Activity bucket breakdown
    ax4 = fig.add_subplot(gs[2, :2])
    act = users["activity_bucket"].value_counts().reindex(
        ["Today","This Week","2 Weeks","This Month","1-3 Months","Dormant"]
    ).fillna(0)
    colors_act = ["#2ECC71","#27AE60","#F39C12","#E67E22","#E74C3C","#922B21"]
    ax4.bar(act.index, act.values, color=colors_act, edgecolor="none")
    ax4.set_title("Users by Last Login Activity", color="white", fontsize=13)
    ax4.tick_params(colors="white", axis="both")
    ax4.set_facecolor("#161B22")
    ax4.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for sp in ax4.spines.values(): sp.set_color("#30363D")

    # Health score vs churn probability scatter
    ax5 = fig.add_subplot(gs[2, 2:])
    sample = users.sample(n=min(5000, len(users)), random_state=42)
    scatter_colors = sample["churn_risk_label"].map(
        {"High Risk": "#E74C3C", "Medium Risk": "#F39C12", "Low Risk": "#2ECC71"}
    )
    ax5.scatter(sample["health_score"], sample["churn_probability"] * 100,
                c=scatter_colors, alpha=0.25, s=4)
    ax5.set_title("Health Score vs Churn Probability", color="white", fontsize=13)
    ax5.set_xlabel("Health Score", color="white", fontsize=10)
    ax5.set_ylabel("Churn Probability (%)", color="white", fontsize=10)
    ax5.tick_params(colors="white")
    ax5.set_facecolor("#161B22")
    for sp in ax5.spines.values(): sp.set_color("#30363D")

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#E74C3C", label="High Risk"),
        Patch(facecolor="#F39C12", label="Medium Risk"),
        Patch(facecolor="#2ECC71", label="Low Risk"),
    ]
    ax5.legend(handles=legend_elements, facecolor="#0D1117", labelcolor="white", fontsize=9)

    path = os.path.join(VIZ, "01_engagement_overview.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="#0D1117")
    plt.close()
    print(f"  Saved: {path}")


# ── 2. Segmentation Deep-Dive ──────────────────────────────────────────────────
def plot_segmentation(users):
    fig, axes = plt.subplots(2, 3, figsize=(20, 10))
    fig.suptitle("User Segmentation Analysis", fontsize=16, fontweight="bold")

    # Plan distribution
    plan_counts = users["plan"].value_counts().reindex(["Free","Starter","Pro","Enterprise"])
    axes[0,0].bar(plan_counts.index, plan_counts.values,
                  color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
    axes[0,0].set_title("Users by Plan")
    axes[0,0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"{int(x):,}"))
    for bar, val in zip(axes[0,0].patches, plan_counts.values):
        axes[0,0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+200,
                       f"{val:,}", ha="center", fontsize=9, fontweight="bold")

    # MRR by plan
    mrr_plan = users.groupby("plan")["mrr"].sum().reindex(["Free","Starter","Pro","Enterprise"])
    axes[0,1].bar(mrr_plan.index, mrr_plan.values / 1e6,
                  color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
    axes[0,1].set_title("Total MRR by Plan ($M)")
    axes[0,1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}M"))

    # Acquisition source
    src = users["acquisition_source"].value_counts()
    axes[0,2].pie(src.values, labels=src.index, autopct="%1.1f%%",
                  colors=PALETTE[:len(src)],
                  wedgeprops=dict(edgecolor="white", linewidth=1.5))
    axes[0,2].set_title("Acquisition Source Mix")

    # Industry breakdown
    ind = users.groupby("industry")["mrr"].sum().sort_values(ascending=False)
    axes[1,0].barh(ind.index[::-1], ind.values[::-1] / 1e3,
                   color=PALETTE[:len(ind)], edgecolor="white")
    axes[1,0].set_title("MRR by Industry ($K)")
    axes[1,0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.0f}K"))

    # Feature adoption by plan
    fa = users.groupby("plan")["feature_adoption_score"].mean().reindex(["Free","Starter","Pro","Enterprise"])
    axes[1,1].bar(fa.index, fa.values,
                  color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
    axes[1,1].set_title("Avg Feature Adoption Score by Plan")
    axes[1,1].set_ylabel("Score (0–100)")
    axes[1,1].set_ylim(0, 100)

    # Engagement score by acquisition source
    eng_src = users.groupby("acquisition_source")["engagement_score"].mean().sort_values(ascending=False)
    axes[1,2].barh(eng_src.index[::-1], eng_src.values[::-1],
                   color=PALETTE[:len(eng_src)], edgecolor="white")
    axes[1,2].set_title("Avg Engagement Score by Source")
    axes[1,2].set_xlabel("Avg Engagement Score")

    plt.tight_layout()
    path = os.path.join(VIZ, "02_segmentation.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── 3. Cohort Retention ────────────────────────────────────────────────────────
def plot_cohorts(cohorts):
    fig, axes = plt.subplots(1, 3, figsize=(20, 6))
    fig.suptitle("Cohort Retention & Revenue Growth", fontsize=16, fontweight="bold")

    cohorts = cohorts.copy()
    cohorts["cohort_month"] = pd.to_datetime(cohorts["cohort_month"])
    cohorts = cohorts.sort_values("cohort_month")

    # Retention rate over time
    axes[0].plot(cohorts["cohort_month"], cohorts["retention_rate"],
                 color="#3498DB", linewidth=2.5, marker="o", markersize=4)
    axes[0].fill_between(cohorts["cohort_month"], cohorts["retention_rate"], alpha=0.2, color="#3498DB")
    axes[0].set_title("Monthly Retention Rate (%)")
    axes[0].set_ylabel("%")
    axes[0].set_ylim(60, 100)
    axes[0].tick_params(axis="x", rotation=30)

    # Churn rate heatmap (by quarter)
    cohorts["quarter"] = cohorts["cohort_month"].dt.to_period("Q").astype(str)
    qtr_churn = cohorts.groupby("quarter")["churn_rate"].mean().reset_index()
    bar_colors = ["#E74C3C" if v > 25 else "#F39C12" if v > 15 else "#2ECC71" for v in qtr_churn["churn_rate"]]
    axes[1].bar(qtr_churn["quarter"], qtr_churn["churn_rate"], color=bar_colors, edgecolor="white", width=0.6)
    axes[1].set_title("Avg Quarterly Churn Rate (%)")
    axes[1].set_ylabel("%")
    axes[1].tick_params(axis="x", rotation=30)
    axes[1].axhline(20, color="red", linestyle="--", linewidth=1, label="20% benchmark")
    axes[1].legend()

    # MRR per cohort
    axes[2].bar(range(len(cohorts)), cohorts["avg_mrr_per_user"],
                color=PALETTE[:len(cohorts)] if len(cohorts) <= len(PALETTE) else ["#3498DB"]*len(cohorts),
                edgecolor="none", width=0.8)
    axes[2].set_title("Avg MRR per User by Signup Cohort")
    axes[2].set_ylabel("MRR ($)")
    axes[2].set_xticks(range(0, len(cohorts), 6))
    axes[2].set_xticklabels(
        [str(cohorts["cohort_month"].iloc[i])[:7] for i in range(0, len(cohorts), 6)],
        rotation=30, fontsize=8
    )

    plt.tight_layout()
    path = os.path.join(VIZ, "03_cohort_retention.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── 4. Feature Adoption & Behavioral Patterns ─────────────────────────────────
def plot_features(users, events):
    fig, axes = plt.subplots(2, 2, figsize=(18, 10))
    fig.suptitle("Feature Adoption & Behavioral Patterns", fontsize=16, fontweight="bold")

    # Feature adoption score distribution
    axes[0,0].hist(users["feature_adoption_score"], bins=30,
                   color="#533483", edgecolor="white", alpha=0.85)
    axes[0,0].axvline(users["feature_adoption_score"].mean(), color="#E74C3C",
                      linestyle="--", linewidth=2,
                      label=f"Mean: {users['feature_adoption_score'].mean():.1f}")
    axes[0,0].set_title("Feature Adoption Score Distribution")
    axes[0,0].set_xlabel("Score (0–100)")
    axes[0,0].legend()

    # Sessions last 30d by engagement tier
    tier_order = ["Low","Medium","High","Champion"]
    tier_data  = [users[users["engagement_tier"]==t]["sessions_last_30d"].values for t in tier_order]
    bp = axes[0,1].boxplot(tier_data, patch_artist=True, notch=False,
                            medianprops=dict(color="white", linewidth=2))
    tier_colors = ["#E74C3C","#F39C12","#3498DB","#2ECC71"]
    for patch, color in zip(bp["boxes"], tier_colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.8)
    axes[0,1].set_xticklabels(tier_order)
    axes[0,1].set_title("Sessions (Last 30d) by Engagement Tier")
    axes[0,1].set_ylabel("Sessions")

    # Avg session duration by plan
    if len(events) > 0:
        ev_plan = events.merge(
            users[["user_id","plan"]], on="user_id", how="left"
        ).groupby("plan")["avg_duration_sec"].mean().reindex(["Free","Starter","Pro","Enterprise"])
        axes[1,0].bar(ev_plan.index, ev_plan.values / 60,
                      color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
        axes[1,0].set_title("Avg Session Duration by Plan (minutes)")
        axes[1,0].set_ylabel("Minutes")
    else:
        axes[1,0].text(0.5, 0.5, "No event data", ha="center", va="center", transform=axes[1,0].transAxes)

    # Health score by plan
    for i, (plan, color) in enumerate(zip(["Free","Starter","Pro","Enterprise"],
                                           ["#BDC3C7","#3498DB","#9B59B6","#E74C3C"])):
        sub = users[users["plan"]==plan]["health_score"]
        axes[1,1].hist(sub, bins=25, alpha=0.65, label=plan, color=color, edgecolor="none")
    axes[1,1].set_title("Health Score Distribution by Plan")
    axes[1,1].set_xlabel("Health Score (0–100)")
    axes[1,1].legend()

    plt.tight_layout()
    path = os.path.join(VIZ, "04_feature_adoption.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── 5. Retention Strategy — High-Risk Users ───────────────────────────────────
def plot_retention_strategy(users, upgrades):
    fig, axes = plt.subplots(2, 2, figsize=(18, 10))
    fig.suptitle("Retention Strategy — At-Risk Users & Growth Opportunities", fontsize=16, fontweight="bold")

    # High-risk users by plan
    hr = users[users["is_high_risk"]].groupby("plan").size().reindex(["Free","Starter","Pro","Enterprise"]).fillna(0)
    axes[0,0].bar(hr.index, hr.values,
                  color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
    axes[0,0].set_title("High-Risk Users by Plan")
    axes[0,0].set_ylabel("Count")
    for bar, val in zip(axes[0,0].patches, hr.values):
        axes[0,0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+5,
                       f"{int(val):,}", ha="center", fontsize=9, fontweight="bold")

    # At-risk MRR by plan
    risk_mrr = users[users["is_high_risk"]].groupby("plan")["mrr"].sum().reindex(
        ["Free","Starter","Pro","Enterprise"]).fillna(0)
    axes[0,1].bar(risk_mrr.index, risk_mrr.values / 1e3,
                  color=["#BDC3C7","#3498DB","#9B59B6","#E74C3C"], edgecolor="white", width=0.6)
    axes[0,1].set_title("At-Risk MRR by Plan ($K)")
    axes[0,1].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"${x:.1f}K"))

    # Upgrade candidates
    if len(upgrades) > 0:
        up_plan = upgrades["plan"].value_counts()
        axes[1,0].bar(up_plan.index, up_plan.values,
                      color=["#2ECC71","#27AE60"], edgecolor="white", width=0.5)
        axes[1,0].set_title(f"Upgrade Candidates by Current Plan\n({len(upgrades):,} total)")
        axes[1,0].set_ylabel("Count")
    else:
        axes[1,0].text(0.5, 0.5, "No upgrade candidates", ha="center", va="center")

    # Churn risk vs feature adoption
    risk_fa = users.groupby("churn_risk_label")["feature_adoption_score"].mean().reindex(
        ["High Risk","Medium Risk","Low Risk"]
    )
    colors = ["#E74C3C","#F39C12","#2ECC71"]
    axes[1,1].bar(risk_fa.index, risk_fa.values, color=colors, edgecolor="white", width=0.5)
    axes[1,1].set_title("Avg Feature Adoption by Churn Risk\n(Key Insight: low adoption → high churn)")
    axes[1,1].set_ylabel("Feature Adoption Score")
    axes[1,1].set_ylim(0, 100)
    for bar, val in zip(axes[1,1].patches, risk_fa.values):
        axes[1,1].text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                       f"{val:.1f}", ha="center", fontsize=11, fontweight="bold")

    plt.tight_layout()
    path = os.path.join(VIZ, "05_retention_strategy.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


if __name__ == "__main__":
    print("Loading data...")
    users, events, upgrades, cohorts = load()

    print("Generating dashboards...")
    plot_engagement_overview(users)
    plot_segmentation(users)
    plot_cohorts(cohorts)
    plot_features(users, events)
    plot_retention_strategy(users, upgrades)

    print(f"\n✅ All 5 charts saved to /dashboards/")
