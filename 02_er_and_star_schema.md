# ER & Star-Schema Data Model

## 1. Star-Schema Architecture

The analytical data model follows a **Kimball Star Schema** designed for both **Oracle Database** (`sql/01_ddl_star_schema.sql`) and **Power BI** (`data/star_schema/*.csv`).

- **Grain:** One row per unique, valid hotel booking (`booking_id`), after removing exact duplicates, zero-guest bookings, zero-night stays, and invalid ADR outliers (`86,637` rows).
- **Fact Table:** `FACT_BOOKINGS` (`86,637` rows)
- **Dimension Tables:**
  - `DIM_HOTEL` (`2` rows)
  - `DIM_DATE` (`793` rows)
  - `DIM_CHANNEL` (`26` rows)
  - `DIM_CUSTOMER` (`442` rows)

```mermaid
erDiagram
    DIM_HOTEL ||--o{ FACT_BOOKINGS : "hotel_id"
    DIM_DATE ||--o{ FACT_BOOKINGS : "arrival_date_key"
    DIM_CHANNEL ||--o{ FACT_BOOKINGS : "channel_id"
    DIM_CUSTOMER ||--o{ FACT_BOOKINGS : "customer_profile_id"

    DIM_HOTEL {
        NUMBER hotel_id PK
        VARCHAR2 hotel_name
        VARCHAR2 hotel_category
    }

    DIM_DATE {
        NUMBER date_key PK
        DATE full_date
        NUMBER year
        VARCHAR2 quarter
        NUMBER month_num
        VARCHAR2 month_name
        VARCHAR2 year_month
        NUMBER week_number
        NUMBER day_of_month
        VARCHAR2 day_of_week
        NUMBER is_weekend
    }

    DIM_CHANNEL {
        NUMBER channel_id PK
        VARCHAR2 market_segment
        VARCHAR2 distribution_channel
        VARCHAR2 channel_group
    }

    DIM_CUSTOMER {
        NUMBER customer_profile_id PK
        VARCHAR2 customer_type
        VARCHAR2 country
        NUMBER is_repeated_guest
    }

    FACT_BOOKINGS {
        NUMBER booking_id PK
        NUMBER hotel_id FK
        NUMBER arrival_date_key FK
        NUMBER channel_id FK
        NUMBER customer_profile_id FK
        NUMBER is_canceled
        NUMBER lead_time
        VARCHAR2 lead_time_bucket
        NUMBER lead_time_log
        NUMBER is_long_lead
        NUMBER total_nights
        NUMBER total_guests
        VARCHAR2 deposit_type
        NUMBER adr
        NUMBER estimated_revenue
        NUMBER potential_revenue_loss
        NUMBER total_of_special_requests
        NUMBER room_type_changed
        NUMBER booking_risk_score
        VARCHAR2 risk_tier
        VARCHAR2 reservation_status
        DATE reservation_status_date
    }
```

## 2. Power BI Relationship Configuration

| From Table (Many) | From Column | To Table (One) | To Column | Cardinality | Cross-Filter Direction |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fact_bookings` | `hotel_id` | `dim_hotel` | `hotel_id` | Many-to-One (`*:1`) | Single |
| `fact_bookings` | `arrival_date_key` | `dim_date` | `date_key` | Many-to-One (`*:1`) | Single |
| `fact_bookings` | `channel_id` | `dim_channel` | `channel_id` | Many-to-One (`*:1`) | Single |
| `fact_bookings` | `customer_profile_id` | `dim_customer` | `customer_profile_id` | Many-to-One (`*:1`) | Single |

## 3. Engineered Feature Dictionary

| Column | Formula / Logic | Purpose |
| :--- | :--- | :--- |
| `total_nights` | `stays_in_weekend_nights + stays_in_week_nights` | Eliminates zero-night anomalies; base for revenue calculation |
| `total_guests` | `adults + children + babies` | Eliminates zero-guest anomalies |
| `lead_time_bucket` | 6 buckets: `0-7d`, `8-30d`, `31-90d`, `91-180d`, `181-365d`, `365+d` | Non-linear cancellation curve segmentation |
| `lead_time_log` | `ln(1 + lead_time)` | Stabilizes right-skewed lead time for modeling |
| `is_long_lead` | `1` if `lead_time > 90` else `0` | Binary flag for long-horizon booking risk |
| `room_type_changed` | `1` if `reserved_room_type != assigned_room_type` else `0` | Captures operational upgrades/reassignments |
| `estimated_revenue` | `adr * total_nights` | Gross booked room revenue (EUR) |
| `potential_revenue_loss` | `estimated_revenue` if `is_canceled = 1` else `0` | Revenue at risk / lost to cancellations (EUR) |
| `booking_risk_score` | Weighted 0–100 score (lead time, deposit, special requests, segment, room change, prior cancellations) | Ranks bookings by cancellation propensity |
| `risk_tier` | `Low` (0–24), `Medium` (25–49), `High` (50–69), `Critical` (70–100) | Actionable tier for revenue & overbooking management |
