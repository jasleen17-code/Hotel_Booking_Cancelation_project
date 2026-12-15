OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/star_schema/fact_bookings.csv'
INTO TABLE fact_bookings
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    booking_id,
    hotel_id,
    arrival_date_key,
    channel_id,
    customer_profile_id,
    is_canceled,
    lead_time,
    lead_time_bucket,
    lead_time_log,
    is_long_lead,
    stays_in_weekend_nights,
    stays_in_week_nights,
    total_nights,
    adults,
    children,
    babies,
    total_guests,
    meal,
    reserved_room_type,
    assigned_room_type,
    room_type_changed,
    booking_changes,
    deposit_type,
    is_non_refund,
    agent_id,
    company_id,
    days_in_waiting_list,
    adr,
    estimated_revenue,
    potential_revenue_loss,
    required_car_parking_spaces,
    total_of_special_requests,
    has_special_requests,
    previous_cancellations,
    previous_bookings_not_canceled,
    prior_cancel_ratio,
    booking_risk_score,
    risk_tier,
    reservation_status,
    reservation_status_date DATE "YYYY-MM-DD"
)
