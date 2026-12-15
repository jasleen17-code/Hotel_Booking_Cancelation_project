"""
01_data_audit_and_cleaning.py
Senior Data Analyst Pipeline: Hotel Booking and Cancellation Analysis
- Audits raw hotel_bookings.csv for data quality issues (zero-night stays, missing country,
  duplicate bookings, zero-guest bookings, negative/extreme ADR, undefined categories).
- Cleans and standardizes the dataset with full before/after audit logging.
- Engineers lead-time features, revenue features, and a composite booking risk score.
- Exports cleaned dataset and Star-Schema dimension/fact CSVs for Oracle SQL & Power BI.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "hotel_bookings.csv"
DATA_DIR = BASE_DIR / "data"
STAR_DIR = DATA_DIR / "star_schema"
OUTPUT_SUM_DIR = BASE_DIR / "outputs" / "summary_tables"

DATA_DIR.mkdir(parents=True, exist_ok=True)
STAR_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_SUM_DIR.mkdir(parents=True, exist_ok=True)

MONTH_MAP = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}


def audit_raw_data(df: pd.DataFrame) -> dict:
    """Compute comprehensive data-quality audit metrics on raw dataframe."""
    total_nights = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    total_guests = df["adults"].fillna(0) + df["children"].fillna(0) + df["babies"].fillna(0)

    audit = {
        "raw_rows": int(len(df)),
        "raw_columns": int(df.shape[1]),
        "raw_cancel_rate_pct": round(float(df["is_canceled"].mean() * 100), 2),
        "missing_values": {
            col: int(cnt) for col, cnt in df.isnull().sum().items() if cnt > 0
        },
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "zero_night_stays": int((total_nights == 0).sum()),
        "zero_guest_bookings": int((total_guests == 0).sum()),
        "negative_adr_rows": int((df["adr"] < 0).sum()),
        "extreme_adr_gt_1000_rows": int((df["adr"] > 1000).sum()),
        "max_adr_raw": float(df["adr"].max()),
        "min_adr_raw": float(df["adr"].min()),
        "undefined_meal_rows": int((df["meal"] == "Undefined").sum()),
        "undefined_market_segment_rows": int((df["market_segment"] == "Undefined").sum()),
        "undefined_dist_channel_rows": int((df["distribution_channel"] == "Undefined").sum()),
    }
    return audit


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Apply deterministic cleaning rules and track step-by-step row impacts."""
    steps = []
    work = df.copy()
    steps.append({"step": "Raw dataset", "rows_remaining": len(work), "rows_removed": 0})

    # 1. Remove exact duplicates
    before = len(work)
    work = work.drop_duplicates(keep="first").reset_index(drop=True)
    steps.append({
        "step": "Remove exact duplicate rows",
        "rows_remaining": len(work),
        "rows_removed": before - len(work),
    })

    # 2. Impute missing values before guest/night checks
    work["children"] = work["children"].fillna(0).astype(int)
    work["country"] = work["country"].fillna("Unknown")
    work["agent"] = work["agent"].fillna(0).astype(int)
    work["company"] = work["company"].fillna(0).astype(int)

    # 3. Standardize 'Undefined' categories
    work["meal"] = work["meal"].replace({"Undefined": "SC"})
    work["market_segment"] = work["market_segment"].replace({"Undefined": "Unknown"})
    work["distribution_channel"] = work["distribution_channel"].replace({"Undefined": "Unknown"})

    # 4. Remove zero-guest bookings (adults + children + babies == 0)
    before = len(work)
    total_guests = work["adults"] + work["children"] + work["babies"]
    work = work[total_guests > 0].copy()
    steps.append({
        "step": "Remove zero-guest bookings",
        "rows_remaining": len(work),
        "rows_removed": before - len(work),
    })

    # 5. Remove zero-night stays (stays_in_weekend_nights + stays_in_week_nights == 0)
    before = len(work)
    total_nights = work["stays_in_weekend_nights"] + work["stays_in_week_nights"]
    work = work[total_nights > 0].copy()
    steps.append({
        "step": "Remove zero-night stays",
        "rows_remaining": len(work),
        "rows_removed": before - len(work),
    })

    # 6. Remove negative ADR and extreme data-entry outlier ADR (> 1000)
    before = len(work)
    work = work[(work["adr"] >= 0) & (work["adr"] <= 1000)].copy()
    steps.append({
        "step": "Remove negative or extreme outlier ADR (<0 or >1000)",
        "rows_remaining": len(work),
        "rows_removed": before - len(work),
    })

    work = work.reset_index(drop=True)
    return work, {"cleaning_steps": steps, "clean_rows": int(len(work))}


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create date, lead-time, stay, revenue, and cancellation-risk features."""
    work = df.copy()

    # Arrival date features
    work["arrival_month_num"] = work["arrival_date_month"].map(MONTH_MAP)
    work["arrival_date"] = pd.to_datetime(
        dict(
            year=work["arrival_date_year"],
            month=work["arrival_month_num"],
            day=work["arrival_date_day_of_month"],
        )
    )
    work["arrival_year_month"] = work["arrival_date"].dt.strftime("%Y-%m")
    work["arrival_date_key"] = work["arrival_date"].dt.strftime("%Y%m%d").astype(int)

    # Stay & guest metrics
    work["total_nights"] = work["stays_in_weekend_nights"] + work["stays_in_week_nights"]
    work["total_guests"] = work["adults"] + work["children"] + work["babies"]

    # Python Lead-Time Features
    bins = [-1, 7, 30, 90, 180, 365, 10000]
    labels = [
        "0-7d (Last Minute)",
        "8-30d (Short-Term)",
        "31-90d (Medium-Term)",
        "91-180d (Long-Term)",
        "181-365d (Very Long-Term)",
        "365+d (Advance >1 Yr)",
    ]
    work["lead_time_bucket"] = pd.cut(work["lead_time"], bins=bins, labels=labels).astype(str)
    work["lead_time_log"] = np.log1p(work["lead_time"]).round(4)
    work["is_long_lead"] = (work["lead_time"] > 90).astype(int)

    # Operational & behavioral features
    work["room_type_changed"] = (work["reserved_room_type"] != work["assigned_room_type"]).astype(int)
    work["is_non_refund"] = (work["deposit_type"] == "Non Refund").astype(int)
    work["has_special_requests"] = (work["total_of_special_requests"] > 0).astype(int)

    prior_total = work["previous_cancellations"] + work["previous_bookings_not_canceled"]
    work["prior_cancel_ratio"] = np.where(
        prior_total > 0, (work["previous_cancellations"] / prior_total).round(4), 0.0
    )

    # Financial impact features
    work["estimated_revenue"] = (work["adr"] * work["total_nights"]).round(2)
    work["potential_revenue_loss"] = np.where(
        work["is_canceled"] == 1, work["estimated_revenue"], 0.0
    ).round(2)

    # Composite Cancellation Risk Score (0-100) for high-risk booking profiling
    score = (
        np.where(work["lead_time"] > 180, 25, np.where(work["lead_time"] > 90, 18, np.where(work["lead_time"] > 30, 10, 0)))
        + np.where(work["deposit_type"] == "Non Refund", 30, 0)
        + np.where(work["total_of_special_requests"] == 0, 15, 0)
        + np.where(work["market_segment"].isin(["Online TA", "Groups"]), 12, 0)
        + np.where(work["room_type_changed"] == 0, 8, 0)
        + np.where(work["previous_cancellations"] > 0, 10, 0)
    )
    work["booking_risk_score"] = np.clip(score, 0, 100).astype(int)
    work["risk_tier"] = pd.cut(
        work["booking_risk_score"],
        bins=[-1, 24, 49, 69, 100],
        labels=["Low Risk", "Medium Risk", "High Risk", "Critical Risk"],
    ).astype(str)

    # Surrogate booking_id
    work.insert(0, "booking_id", np.arange(1, len(work) + 1))
    return work


def export_star_schema(df: pd.DataFrame) -> None:
    """Split cleaned dataset into normalized Star-Schema tables for Oracle SQL & Power BI."""
    # 1. dim_hotel
    dim_hotel = (
        df[["hotel"]]
        .drop_duplicates()
        .sort_values("hotel")
        .reset_index(drop=True)
    )
    dim_hotel.insert(0, "hotel_id", np.arange(1, len(dim_hotel) + 1))
    dim_hotel = dim_hotel.rename(columns={"hotel": "hotel_name"})
    dim_hotel["hotel_category"] = np.where(
        dim_hotel["hotel_name"].str.contains("City"), "Urban / Business & Leisure", "Coastal / Leisure Resort"
    )
    dim_hotel.to_csv(STAR_DIR / "dim_hotel.csv", index=False)

    # 2. dim_date
    dates = df[["arrival_date_key", "arrival_date"]].drop_duplicates().sort_values("arrival_date_key")
    dim_date = pd.DataFrame({
        "date_key": dates["arrival_date_key"],
        "full_date": dates["arrival_date"].dt.strftime("%Y-%m-%d"),
        "year": dates["arrival_date"].dt.year,
        "quarter": "Q" + dates["arrival_date"].dt.quarter.astype(str),
        "month_num": dates["arrival_date"].dt.month,
        "month_name": dates["arrival_date"].dt.strftime("%B"),
        "year_month": dates["arrival_date"].dt.strftime("%Y-%m"),
        "week_number": dates["arrival_date"].dt.isocalendar().week.astype(int),
        "day_of_month": dates["arrival_date"].dt.day,
        "day_of_week": dates["arrival_date"].dt.strftime("%A"),
        "is_weekend": dates["arrival_date"].dt.dayofweek.isin([4, 5]).astype(int),
    })
    dim_date.to_csv(STAR_DIR / "dim_date.csv", index=False)

    # 3. dim_channel
    dim_channel = (
        df[["market_segment", "distribution_channel"]]
        .drop_duplicates()
        .sort_values(["market_segment", "distribution_channel"])
        .reset_index(drop=True)
    )
    dim_channel.insert(0, "channel_id", np.arange(1, len(dim_channel) + 1))
    dim_channel["channel_group"] = np.where(
        dim_channel["market_segment"].isin(["Online TA", "Offline TA/TO"]),
        "Travel Agency",
        np.where(dim_channel["market_segment"] == "Direct", "Direct", dim_channel["market_segment"]),
    )
    dim_channel.to_csv(STAR_DIR / "dim_channel.csv", index=False)

    # 4. dim_customer
    dim_customer = (
        df[["customer_type", "country", "is_repeated_guest"]]
        .drop_duplicates()
        .sort_values(["country", "customer_type", "is_repeated_guest"])
        .reset_index(drop=True)
    )
    dim_customer.insert(0, "customer_profile_id", np.arange(1, len(dim_customer) + 1))
    dim_customer.to_csv(STAR_DIR / "dim_customer.csv", index=False)

    # 5. fact_bookings (join foreign keys)
    fact = (
        df.merge(dim_hotel[["hotel_id", "hotel_name"]], left_on="hotel", right_on="hotel_name", how="left")
        .merge(dim_channel[["channel_id", "market_segment", "distribution_channel"]], on=["market_segment", "distribution_channel"], how="left")
        .merge(dim_customer[["customer_profile_id", "customer_type", "country", "is_repeated_guest"]], on=["customer_type", "country", "is_repeated_guest"], how="left")
    )

    fact_cols = [
        "booking_id", "hotel_id", "arrival_date_key", "channel_id", "customer_profile_id",
        "is_canceled", "lead_time", "lead_time_bucket", "lead_time_log", "is_long_lead",
        "stays_in_weekend_nights", "stays_in_week_nights", "total_nights",
        "adults", "children", "babies", "total_guests",
        "meal", "reserved_room_type", "assigned_room_type", "room_type_changed",
        "booking_changes", "deposit_type", "is_non_refund",
        "agent", "company", "days_in_waiting_list",
        "adr", "estimated_revenue", "potential_revenue_loss",
        "required_car_parking_spaces", "total_of_special_requests", "has_special_requests",
        "previous_cancellations", "previous_bookings_not_canceled", "prior_cancel_ratio",
        "booking_risk_score", "risk_tier",
        "reservation_status", "reservation_status_date",
    ]
    fact_out = fact[fact_cols].rename(columns={"agent": "agent_id", "company": "company_id"})
    fact_out.to_csv(STAR_DIR / "fact_bookings.csv", index=False)


def main() -> None:
    print("Loading raw dataset...")
    raw_df = pd.read_csv(RAW_PATH)

    raw_audit = audit_raw_data(raw_df)
    clean_df, clean_audit = clean_data(raw_df)
    feat_df = engineer_features(clean_df)

    # Save cleaned flat dataset
    clean_out_path = DATA_DIR / "cleaned_hotel_bookings.csv"
    feat_df.to_csv(clean_out_path, index=False)

    # Export star schema
    export_star_schema(feat_df)

    # Save audit summary JSON
    audit_report = {
        **raw_audit,
        **clean_audit,
        "clean_cancel_rate_pct": round(float(feat_df["is_canceled"].mean() * 100), 2),
        "total_estimated_revenue": round(float(feat_df["estimated_revenue"].sum()), 2),
        "total_potential_revenue_loss": round(float(feat_df["potential_revenue_loss"].sum()), 2),
    }
    with open(OUTPUT_SUM_DIR / "data_quality_audit.json", "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)

    print("Audit & cleaning complete:")
    print(json.dumps(audit_report, indent=2))


if __name__ == "__main__":
    main()
