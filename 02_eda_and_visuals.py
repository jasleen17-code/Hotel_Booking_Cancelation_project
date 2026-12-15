"""
02_eda_and_visuals.py
Generates validated summary tables and publication-grade charts for:
- Cancellation rate by month (and City vs Resort Hotel)
- Cancellation rate by channel (Market Segment & Distribution Channel)
- Cancellation rate by lead-time bucket
- High-risk booking profile & key cancellation drivers
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_PATH = BASE_DIR / "data" / "cleaned_hotel_bookings.csv"
SUM_DIR = BASE_DIR / "outputs" / "summary_tables"
FIG_DIR = BASE_DIR / "outputs" / "figures"

SUM_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
PALETTE_PRIMARY = "#1B365D"
PALETTE_ACCENT = "#D9534F"
PALETTE_TEAL = "#2A9D8F"
PALETTE_GOLD = "#E9C46A"


def agg_metrics(grouped: pd.core.groupby.DataFrameGroupBy) -> pd.DataFrame:
    """Compute standardized booking & cancellation KPIs for any groupby object."""
    res = grouped.agg(
        total_bookings=("booking_id", "count"),
        canceled_bookings=("is_canceled", "sum"),
        avg_lead_time=("lead_time", "mean"),
        avg_adr=("adr", "mean"),
        estimated_revenue=("estimated_revenue", "sum"),
        revenue_loss=("potential_revenue_loss", "sum"),
    ).reset_index()
    res["cancel_rate_pct"] = (res["canceled_bookings"] / res["total_bookings"] * 100).round(2)
    res["avg_lead_time"] = res["avg_lead_time"].round(1)
    res["avg_adr"] = res["avg_adr"].round(2)
    res["estimated_revenue"] = res["estimated_revenue"].round(2)
    res["revenue_loss"] = res["revenue_loss"].round(2)
    return res


def export_summary_tables(df: pd.DataFrame) -> dict:
    """Generate and save all analytical summary tables."""
    # 1. By Month
    by_month = agg_metrics(df.groupby(["arrival_month_num", "arrival_date_month"])).sort_values("arrival_month_num")
    by_month.to_csv(SUM_DIR / "cancellation_by_month.csv", index=False)

    # 2. By Year-Month
    by_ym = agg_metrics(df.groupby("arrival_year_month")).sort_values("arrival_year_month")
    by_ym.to_csv(SUM_DIR / "cancellation_by_year_month.csv", index=False)

    # 3. By Channel (Market Segment & Distribution Channel)
    by_segment = agg_metrics(df.groupby("market_segment")).sort_values("cancel_rate_pct", ascending=False)
    by_segment.to_csv(SUM_DIR / "cancellation_by_market_segment.csv", index=False)

    by_channel = agg_metrics(df.groupby("distribution_channel")).sort_values("cancel_rate_pct", ascending=False)
    by_channel.to_csv(SUM_DIR / "cancellation_by_distribution_channel.csv", index=False)

    # 4. By Lead-Time Bucket
    lead_order = [
        "0-7d (Last Minute)",
        "8-30d (Short-Term)",
        "31-90d (Medium-Term)",
        "91-180d (Long-Term)",
        "181-365d (Very Long-Term)",
        "365+d (Advance >1 Yr)",
    ]
    by_lead = agg_metrics(df.groupby("lead_time_bucket"))
    by_lead["lead_time_bucket"] = pd.Categorical(by_lead["lead_time_bucket"], categories=lead_order, ordered=True)
    by_lead = by_lead.sort_values("lead_time_bucket")
    by_lead.to_csv(SUM_DIR / "cancellation_by_lead_time.csv", index=False)

    # 5. By Hotel
    by_hotel = agg_metrics(df.groupby("hotel"))
    by_hotel.to_csv(SUM_DIR / "cancellation_by_hotel.csv", index=False)

    # 6. By Deposit Type
    by_deposit = agg_metrics(df.groupby("deposit_type")).sort_values("cancel_rate_pct", ascending=False)
    by_deposit.to_csv(SUM_DIR / "cancellation_by_deposit.csv", index=False)

    # 7. High-Risk Profile Summary
    risk_order = ["Low Risk", "Medium Risk", "High Risk", "Critical Risk"]
    by_risk = agg_metrics(df.groupby("risk_tier"))
    by_risk["risk_tier"] = pd.Categorical(by_risk["risk_tier"], categories=risk_order, ordered=True)
    by_risk = by_risk.sort_values("risk_tier")
    by_risk.to_csv(SUM_DIR / "cancellation_by_risk_tier.csv", index=False)

    # Top high-risk segment combinations (min 100 bookings)
    high_risk_combos = agg_metrics(
        df.groupby(["hotel", "market_segment", "lead_time_bucket", "deposit_type"])
    )
    high_risk_combos = high_risk_combos[high_risk_combos["total_bookings"] >= 100].sort_values(
        "cancel_rate_pct", ascending=False
    )
    high_risk_combos.head(20).to_csv(SUM_DIR / "high_risk_booking_profiles.csv", index=False)

    return {
        "by_month": by_month,
        "by_segment": by_segment,
        "by_channel": by_channel,
        "by_lead": by_lead,
        "by_hotel": by_hotel,
        "by_deposit": by_deposit,
        "by_risk": by_risk,
    }


def make_charts(df: pd.DataFrame, tables: dict) -> None:
    """Create 5 high-resolution analytical charts."""
    # Chart 1: Monthly Cancellation Rate by Hotel Type
    fig, ax1 = plt.subplots(figsize=(12, 6))
    monthly_hotel = (
        df.groupby(["arrival_month_num", "arrival_date_month", "hotel"])["is_canceled"]
        .mean()
        .mul(100)
        .reset_index()
        .sort_values("arrival_month_num")
    )
    month_labels = (
        df[["arrival_month_num", "arrival_date_month"]]
        .drop_duplicates()
        .sort_values("arrival_month_num")["arrival_date_month"]
        .str[:3]
        .tolist()
    )
    for hotel_name, color in [("City Hotel", PALETTE_PRIMARY), ("Resort Hotel", PALETTE_TEAL)]:
        sub = monthly_hotel[monthly_hotel["hotel"] == hotel_name]
        ax1.plot(sub["arrival_month_num"], sub["is_canceled"], marker="o", linewidth=2.5, label=hotel_name, color=color)

    overall_m = tables["by_month"]
    ax1.plot(
        overall_m["arrival_month_num"],
        overall_m["cancel_rate_pct"],
        linestyle="--",
        linewidth=2,
        color=PALETTE_ACCENT,
        label="Overall Average",
    )
    ax1.set_xticks(range(1, 13))
    ax1.set_xticklabels(month_labels)
    ax1.set_ylabel("Cancellation Rate (%)")
    ax1.set_ylim(0, 45)
    ax1.set_title("Monthly Cancellation Rate by Hotel Type (2015–2017, Cleaned Data)", fontsize=14, fontweight="bold", pad=12)
    ax1.legend(frameon=True)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "01_monthly_cancellation_rate.png", dpi=200)
    plt.close()

    # Chart 2: Cancellation Rate & Volume by Market Segment
    seg = tables["by_segment"].copy()
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(seg["market_segment"], seg["cancel_rate_pct"], color=PALETTE_PRIMARY)
    ax.invert_yaxis()
    ax.set_xlabel("Cancellation Rate (%)")
    ax.set_title("Cancellation Rate & Booking Volume by Market Segment", fontsize=14, fontweight="bold", pad=12)
    for bar, (_, row) in zip(bars, seg.iterrows()):
        ax.text(
            bar.get_width() + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{row['cancel_rate_pct']:.1f}%  (n={int(row['total_bookings']):,})",
            va="center",
            fontsize=9.5,
        )
    ax.set_xlim(0, seg["cancel_rate_pct"].max() + 18)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "02_channel_cancellation_analysis.png", dpi=200)
    plt.close()

    # Chart 3: Lead-Time Bucket vs Cancellation Rate
    lead = tables["by_lead"].copy()
    fig, ax1 = plt.subplots(figsize=(11, 6))
    x = np.arange(len(lead))
    bars = ax1.bar(x, lead["total_bookings"], color="#CBD5E1", width=0.55, label="Total Bookings")
    ax1.set_ylabel("Total Bookings", color="#475569")
    ax1.tick_params(axis="y", labelcolor="#475569")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lead["lead_time_bucket"], rotation=18, ha="right")

    ax2 = ax1.twinx()
    ax2.plot(x, lead["cancel_rate_pct"], color=PALETTE_ACCENT, marker="o", linewidth=2.8, label="Cancellation Rate (%)")
    ax2.set_ylabel("Cancellation Rate (%)", color=PALETTE_ACCENT)
    ax2.tick_params(axis="y", labelcolor=PALETTE_ACCENT)
    ax2.set_ylim(0, 60)
    for xi, rate in zip(x, lead["cancel_rate_pct"]):
        ax2.text(xi, rate + 1.8, f"{rate:.1f}%", ha="center", fontweight="bold", color=PALETTE_ACCENT, fontsize=9.5)

    ax1.set_title("Booking Volume & Cancellation Rate by Lead-Time Bucket", fontsize=14, fontweight="bold", pad=12)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "03_lead_time_cancellation_curve.png", dpi=200)
    plt.close()

    # Chart 4: High-Risk Profile & Key Drivers (2x2)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

    risk = tables["by_risk"]
    colors_risk = [PALETTE_TEAL, PALETTE_GOLD, "#F4A261", PALETTE_ACCENT]
    b1 = axes[0].bar(risk["risk_tier"], risk["cancel_rate_pct"], color=colors_risk)
    axes[0].set_title("Cancellation Rate by Composite Risk Tier", fontweight="bold")
    axes[0].set_ylabel("Cancellation Rate (%)")
    axes[0].set_ylim(0, 105)
    for bar, (_, r) in zip(b1, risk.iterrows()):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2,
            f"{r['cancel_rate_pct']:.1f}%\n(n={int(r['total_bookings']):,})",
            ha="center",
            fontsize=9,
        )

    # Special requests vs cancellation
    sr = agg_metrics(df.groupby("total_of_special_requests"))
    b2 = axes[1].bar(sr["total_of_special_requests"].astype(str), sr["cancel_rate_pct"], color=PALETTE_PRIMARY)
    axes[1].set_title("Cancellation Rate by Special Requests Count", fontweight="bold")
    axes[1].set_xlabel("Total Special Requests")
    axes[1].set_ylabel("Cancellation Rate (%)")
    axes[1].set_ylim(0, 45)
    for bar, (_, r) in zip(b2, sr.iterrows()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1,
            f"{r['cancel_rate_pct']:.1f}%",
            ha="center",
            fontsize=9,
        )

    plt.suptitle("High-Risk Booking Profile & Behavioral Drivers", fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "04_high_risk_booking_profile.png", dpi=200, bbox_inches="tight")
    plt.close()


def main() -> None:
    df = pd.read_csv(CLEAN_PATH)
    tables = export_summary_tables(df)
    make_charts(df, tables)
    print("Summary tables and charts generated successfully.")
    print("\n--- Monthly Cancellation ---")
    print(tables["by_month"][["arrival_date_month", "total_bookings", "cancel_rate_pct"]].to_string(index=False))
    print("\n--- Market Segment Cancellation ---")
    print(tables["by_segment"][["market_segment", "total_bookings", "cancel_rate_pct", "avg_lead_time"]].to_string(index=False))
    print("\n--- Lead-Time Bucket Cancellation ---")
    print(tables["by_lead"][["lead_time_bucket", "total_bookings", "cancel_rate_pct", "revenue_loss"]].to_string(index=False))
    print("\n--- Risk Tier Summary ---")
    print(tables["by_risk"][["risk_tier", "total_bookings", "cancel_rate_pct", "revenue_loss"]].to_string(index=False))


if __name__ == "__main__":
    main()
