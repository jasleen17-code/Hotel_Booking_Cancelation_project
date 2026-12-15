-- ============================================================================
-- 04_analytical_queries.sql
-- Production Oracle SQL Queries for Hotel Booking & Cancellation Analysis
-- ============================================================================

-- Q1: Executive KPI Summary by Hotel
SELECT
    h.hotel_name,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time), 1)                                              AS avg_lead_time_days,
    ROUND(AVG(f.total_nights), 2)                                           AS avg_length_of_stay,
    ROUND(AVG(f.adr), 2)                                                    AS avg_daily_rate,
    ROUND(SUM(f.estimated_revenue), 2)                                      AS total_booked_revenue,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS potential_revenue_loss
FROM fact_bookings f
JOIN dim_hotel h ON f.hotel_id = h.hotel_id
GROUP BY h.hotel_name
ORDER BY total_bookings DESC;

-- Q2: Monthly Cancellation Rate (Calendar Month Seasonality)
SELECT
    d.month_num,
    d.month_name,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost
FROM fact_bookings f
JOIN dim_date d ON f.arrival_date_key = d.date_key
GROUP BY d.month_num, d.month_name
ORDER BY d.month_num;

-- Q3: Year-Month Trend with Month-over-Month (MoM) Cancellation Rate Change
WITH monthly_stats AS (
    SELECT
        d.year_month,
        COUNT(*)                                                   AS total_bookings,
        SUM(f.is_canceled)                                         AS canceled_bookings,
        ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2) AS cancel_rate_pct
    FROM fact_bookings f
    JOIN dim_date d ON f.arrival_date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    total_bookings,
    canceled_bookings,
    cancel_rate_pct,
    LAG(cancel_rate_pct) OVER (ORDER BY year_month) AS prev_month_cancel_pct,
    ROUND(cancel_rate_pct - LAG(cancel_rate_pct) OVER (ORDER BY year_month), 2) AS mom_change_pp
FROM monthly_stats
ORDER BY year_month;

-- Q4: Cancellation Rate by Market Segment & Distribution Channel
SELECT
    c.market_segment,
    c.distribution_channel,
    COUNT(*)                                                                AS total_bookings,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)                      AS share_of_bookings_pct,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time), 1)                                              AS avg_lead_time_days,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost
FROM fact_bookings f
JOIN dim_channel c ON f.channel_id = c.channel_id
GROUP BY c.market_segment, c.distribution_channel
ORDER BY total_bookings DESC;

-- Q5: Cancellation Rate by Lead-Time Bucket
SELECT
    f.lead_time_bucket,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.adr), 2)                                                    AS avg_adr,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost
FROM fact_bookings f
GROUP BY f.lead_time_bucket
ORDER BY cancellation_rate_pct ASC;

-- Q6: High-Risk Booking Profile Identification (Min 100 Bookings)
SELECT
    h.hotel_name,
    c.market_segment,
    f.lead_time_bucket,
    f.deposit_type,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost
FROM fact_bookings f
JOIN dim_hotel   h ON f.hotel_id   = h.hotel_id
JOIN dim_channel c ON f.channel_id = c.channel_id
GROUP BY h.hotel_name, c.market_segment, f.lead_time_bucket, f.deposit_type
HAVING COUNT(*) >= 100
ORDER BY cancellation_rate_pct DESC, revenue_lost DESC
FETCH FIRST 15 ROWS ONLY;

-- Q7: Behavioral Drivers - Special Requests & Room Type Assignment
SELECT
    CASE WHEN f.total_of_special_requests = 0 THEN '0 Requests' ELSE '1+ Requests' END AS special_req_flag,
    CASE WHEN f.room_type_changed = 1 THEN 'Room Upgraded/Changed' ELSE 'Same Room' END AS room_change_flag,
    COUNT(*)                                                                AS total_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct
FROM fact_bookings f
GROUP BY
    CASE WHEN f.total_of_special_requests = 0 THEN '0 Requests' ELSE '1+ Requests' END,
    CASE WHEN f.room_type_changed = 1 THEN 'Room Upgraded/Changed' ELSE 'Same Room' END
ORDER BY cancellation_rate_pct DESC;

-- Q8: Top 15 Guest Countries by Booking Volume & Cancellation Rate
SELECT
    cu.country,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost
FROM fact_bookings f
JOIN dim_customer cu ON f.customer_profile_id = cu.customer_profile_id
GROUP BY cu.country
ORDER BY total_bookings DESC
FETCH FIRST 15 ROWS ONLY;
