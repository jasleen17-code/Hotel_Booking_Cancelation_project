-- ============================================================================
-- 02_load_data.sql
-- Oracle SQL*Loader Instructions & Post-Load Validation Script
-- ============================================================================
-- Run the following SQL*Loader commands from the project root directory
-- (replace <user>/<password>@<tns_alias> with your Oracle connection):
--
--   sqlldr userid=<user>/<password>@<tns_alias> control=sql/ctl/dim_hotel.ctl    log=sql/logs/dim_hotel.log
--   sqlldr userid=<user>/<password>@<tns_alias> control=sql/ctl/dim_date.ctl     log=sql/logs/dim_date.log
--   sqlldr userid=<user>/<password>@<tns_alias> control=sql/ctl/dim_channel.ctl  log=sql/logs/dim_channel.log
--   sqlldr userid=<user>/<password>@<tns_alias> control=sql/ctl/dim_customer.ctl log=sql/logs/dim_customer.log
--   sqlldr userid=<user>/<password>@<tns_alias> control=sql/ctl/fact_bookings.ctl log=sql/logs/fact_bookings.log direct=true
--
-- ============================================================================
-- Post-Load Row Count & Integrity Verification
-- ============================================================================

SELECT 'DIM_HOTEL'    AS table_name, COUNT(*) AS row_count FROM dim_hotel
UNION ALL
SELECT 'DIM_DATE'     AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL
SELECT 'DIM_CHANNEL'  AS table_name, COUNT(*) AS row_count FROM dim_channel
UNION ALL
SELECT 'DIM_CUSTOMER' AS table_name, COUNT(*) AS row_count FROM dim_customer
UNION ALL
SELECT 'FACT_BOOKINGS' AS table_name, COUNT(*) AS row_count FROM fact_bookings;

-- Expected clean row count in FACT_BOOKINGS: 86,637
-- Verify referential integrity (should return 0 rows)
SELECT COUNT(*) AS orphan_hotel_refs
FROM fact_bookings f
LEFT JOIN dim_hotel h ON f.hotel_id = h.hotel_id
WHERE h.hotel_id IS NULL;
