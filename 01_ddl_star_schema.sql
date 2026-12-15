-- ============================================================================
-- 01_ddl_star_schema.sql
-- Oracle SQL DDL for Hotel Booking and Cancellation Analysis (Star Schema)
-- Target RDBMS: Oracle Database 19c / 21c / 23ai
-- ============================================================================

-- Drop existing tables safely (child first)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fact_bookings CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_hotel CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_date CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_channel CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_customer CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

-- 1. Dimension: Hotel
CREATE TABLE dim_hotel (
    hotel_id        NUMBER(10)     NOT NULL,
    hotel_name      VARCHAR2(60)   NOT NULL,
    hotel_category  VARCHAR2(60)   NOT NULL,
    CONSTRAINT pk_dim_hotel PRIMARY KEY (hotel_id),
    CONSTRAINT uq_dim_hotel_name UNIQUE (hotel_name)
);

-- 2. Dimension: Date
CREATE TABLE dim_date (
    date_key        NUMBER(8)      NOT NULL,
    full_date       DATE           NOT NULL,
    year            NUMBER(4)      NOT NULL,
    quarter         VARCHAR2(2)    NOT NULL,
    month_num       NUMBER(2)      NOT NULL,
    month_name      VARCHAR2(15)   NOT NULL,
    year_month      VARCHAR2(7)    NOT NULL,
    week_number     NUMBER(2)      NOT NULL,
    day_of_month    NUMBER(2)      NOT NULL,
    day_of_week     VARCHAR2(12)   NOT NULL,
    is_weekend      NUMBER(1)      NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT chk_dim_date_weekend CHECK (is_weekend IN (0, 1))
);

-- 3. Dimension: Booking Channel & Market Segment
CREATE TABLE dim_channel (
    channel_id            NUMBER(10)    NOT NULL,
    market_segment        VARCHAR2(40)  NOT NULL,
    distribution_channel  VARCHAR2(40)  NOT NULL,
    channel_group         VARCHAR2(40)  NOT NULL,
    CONSTRAINT pk_dim_channel PRIMARY KEY (channel_id),
    CONSTRAINT uq_dim_channel_pair UNIQUE (market_segment, distribution_channel)
);

-- 4. Dimension: Customer Profile
CREATE TABLE dim_customer (
    customer_profile_id  NUMBER(10)    NOT NULL,
    customer_type        VARCHAR2(40)  NOT NULL,
    country              VARCHAR2(15)  NOT NULL,
    is_repeated_guest    NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_profile_id),
    CONSTRAINT chk_dim_cust_repeat CHECK (is_repeated_guest IN (0, 1))
);

-- 5. Fact Table: Bookings
CREATE TABLE fact_bookings (
    booking_id                      NUMBER(12)     NOT NULL,
    hotel_id                        NUMBER(10)     NOT NULL,
    arrival_date_key                NUMBER(8)      NOT NULL,
    channel_id                      NUMBER(10)     NOT NULL,
    customer_profile_id             NUMBER(10)     NOT NULL,
    is_canceled                     NUMBER(1)      NOT NULL,
    lead_time                       NUMBER(6)      NOT NULL,
    lead_time_bucket                VARCHAR2(35)   NOT NULL,
    lead_time_log                   NUMBER(8,4)    NOT NULL,
    is_long_lead                    NUMBER(1)      NOT NULL,
    stays_in_weekend_nights         NUMBER(4)      NOT NULL,
    stays_in_week_nights            NUMBER(4)      NOT NULL,
    total_nights                    NUMBER(4)      NOT NULL,
    adults                          NUMBER(4)      NOT NULL,
    children                        NUMBER(4)      NOT NULL,
    babies                          NUMBER(4)      NOT NULL,
    total_guests                    NUMBER(4)      NOT NULL,
    meal                            VARCHAR2(15)   NOT NULL,
    reserved_room_type              VARCHAR2(5)    NOT NULL,
    assigned_room_type              VARCHAR2(5)    NOT NULL,
    room_type_changed               NUMBER(1)      NOT NULL,
    booking_changes                 NUMBER(4)      NOT NULL,
    deposit_type                    VARCHAR2(25)   NOT NULL,
    is_non_refund                   NUMBER(1)      NOT NULL,
    agent_id                        NUMBER(10)     NOT NULL,
    company_id                      NUMBER(10)     NOT NULL,
    days_in_waiting_list            NUMBER(5)      NOT NULL,
    adr                             NUMBER(10,2)   NOT NULL,
    estimated_revenue               NUMBER(12,2)   NOT NULL,
    potential_revenue_loss          NUMBER(12,2)   NOT NULL,
    required_car_parking_spaces     NUMBER(3)      NOT NULL,
    total_of_special_requests       NUMBER(3)      NOT NULL,
    has_special_requests            NUMBER(1)      NOT NULL,
    previous_cancellations          NUMBER(4)      NOT NULL,
    previous_bookings_not_canceled  NUMBER(4)      NOT NULL,
    prior_cancel_ratio              NUMBER(6,4)    NOT NULL,
    booking_risk_score              NUMBER(3)      NOT NULL,
    risk_tier                       VARCHAR2(20)   NOT NULL,
    reservation_status              VARCHAR2(20)   NOT NULL,
    reservation_status_date         DATE           NOT NULL,
    CONSTRAINT pk_fact_bookings PRIMARY KEY (booking_id),
    CONSTRAINT fk_fact_hotel    FOREIGN KEY (hotel_id)            REFERENCES dim_hotel(hotel_id),
    CONSTRAINT fk_fact_date     FOREIGN KEY (arrival_date_key)    REFERENCES dim_date(date_key),
    CONSTRAINT fk_fact_channel  FOREIGN KEY (channel_id)          REFERENCES dim_channel(channel_id),
    CONSTRAINT fk_fact_customer FOREIGN KEY (customer_profile_id) REFERENCES dim_customer(customer_profile_id),
    CONSTRAINT chk_fact_cancel  CHECK (is_canceled IN (0, 1)),
    CONSTRAINT chk_fact_nights  CHECK (total_nights > 0),
    CONSTRAINT chk_fact_guests  CHECK (total_guests > 0),
    CONSTRAINT chk_fact_adr     CHECK (adr >= 0)
);

-- Indexes for analytical query performance
CREATE INDEX idx_fact_arrival_date ON fact_bookings (arrival_date_key);
CREATE INDEX idx_fact_hotel_cancel ON fact_bookings (hotel_id, is_canceled);
CREATE INDEX idx_fact_channel      ON fact_bookings (channel_id);
CREATE INDEX idx_fact_lead_bucket  ON fact_bookings (lead_time_bucket);
CREATE INDEX idx_fact_risk_tier    ON fact_bookings (risk_tier);
