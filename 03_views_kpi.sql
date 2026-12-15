-- ============================================================================
-- 03_views_kpi.sql
-- Oracle Analytical Views for Reporting & Power BI DirectQuery / Import
-- ============================================================================

-- 1. Monthly Cancellation Rate View (with Hotel breakdown)
CREATE OR REPLACE VIEW vw_monthly_cancellation_kpi AS
SELECT
    d.year,
    d.month_num,
    d.month_name,
    d.year_month,
    h.hotel_name,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    COUNT(*) - SUM(f.is_canceled)                                           AS fulfilled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time), 1)                                              AS avg_lead_time_days,
    ROUND(AVG(f.adr), 2)                                                    AS avg_adr,
    ROUND(SUM(f.estimated_revenue), 2)                                      AS gross_booked_revenue,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost_to_cancel
FROM fact_bookings f
JOIN dim_date  d ON f.arrival_date_key = d.date_key
JOIN dim_hotel h ON f.hotel_id         = h.hotel_id
GROUP BY d.year, d.month_num, d.month_name, d.year_month, h.hotel_name;

-- 2. Channel & Market Segment Cancellation View
CREATE OR REPLACE VIEW vw_channel_cancellation_kpi AS
SELECT
    c.channel_group,
    c.market_segment,
    c.distribution_channel,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time), 1)                                              AS avg_lead_time_days,
    ROUND(AVG(f.adr), 2)                                                    AS avg_adr,
    ROUND(SUM(f.estimated_revenue), 2)                                      AS gross_booked_revenue,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost_to_cancel
FROM fact_bookings f
JOIN dim_channel c ON f.channel_id = c.channel_id
GROUP BY c.channel_group, c.market_segment, c.distribution_channel;

-- 3. Lead-Time Bucket Cancellation View
CREATE OR REPLACE VIEW vw_lead_time_cancellation_kpi AS
SELECT
    f.lead_time_bucket,
    h.hotel_name,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.adr), 2)                                                    AS avg_adr,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost_to_cancel
FROM fact_bookings f
JOIN dim_hotel h ON f.hotel_id = h.hotel_id
GROUP BY f.lead_time_bucket, h.hotel_name;

-- 4. High-Risk Booking Profile View
CREATE OR REPLACE VIEW vw_high_risk_booking_profile AS
SELECT
    f.risk_tier,
    h.hotel_name,
    c.market_segment,
    f.lead_time_bucket,
    f.deposit_type,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_canceled)                                                      AS canceled_bookings,
    ROUND(SUM(f.is_canceled) * 100.0 / NULLIF(COUNT(*), 0), 2)              AS cancellation_rate_pct,
    ROUND(AVG(f.booking_risk_score), 1)                                     AS avg_risk_score,
    ROUND(SUM(f.potential_revenue_loss), 2)                                 AS revenue_lost_to_cancel
FROM fact_bookings f
JOIN dim_hotel   h ON f.hotel_id   = h.hotel_id
JOIN dim_channel c ON f.channel_id = c.channel_id
GROUP BY f.risk_tier, h.hotel_name, c.market_segment, f.lead_time_bucket, f.deposit_type;
