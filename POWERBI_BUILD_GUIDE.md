# Power BI Dashboard Build Guide (`.pbip` → `.pbix`)

> **Quick Open (Recommended):** A complete **Power BI Project** is already built at `powerbi/Hotel_Booking_Cancellation.pbip` (with all 5 Star-Schema tables, relationships, hierarchies, DAX measures, slicers, and 3 report pages).  
> Simply double-click `powerbi/Hotel_Booking_Cancellation.pbip` to open it in **Power BI Desktop**, click **Refresh** on the Home ribbon to load the CSVs, and use **File → Save As** to export `Hotel_Booking_Cancellation_Dashboard.pbix`.

If you prefer to build the `.pbix` manually from scratch, follow the steps below.

---

## Step 1: Import Star-Schema Data
1. Open **Power BI Desktop**.
2. Click **Get Data → Text/CSV** and import all 5 files from `data/star_schema/`:
   - `fact_bookings.csv`
   - `dim_hotel.csv`
   - `dim_date.csv`
   - `dim_channel.csv`
   - `dim_customer.csv`
3. In **Transform Data (Power Query)**:
   - Verify `dim_date[full_date]` is type **Date** and `dim_date[date_key]` / `fact_bookings[arrival_date_key]` are **Whole Number**.
   - Click **Close & Apply**.

## Step 2: Configure Star-Schema Relationships
In **Model View**, verify/create these **Many-to-One (`*:1`), Single-direction** relationships:
- `fact_bookings[hotel_id]` → `dim_hotel[hotel_id]`
- `fact_bookings[arrival_date_key]` → `dim_date[date_key]`
- `fact_bookings[channel_id]` → `dim_channel[channel_id]`
- `fact_bookings[customer_profile_id]` → `dim_customer[customer_profile_id]`

Mark `dim_date` as the **Date Table** (*Table tools → Mark as date table → `full_date`*).
Sort `dim_date[month_name]` by `dim_date[month_num]`.

## Step 3: Create Hierarchies for Drill-Down
1. **Date Hierarchy** (on `dim_date`): `year` → `quarter` → `month_name` → `full_date`
2. **Channel Hierarchy** (on `dim_channel`): `channel_group` → `market_segment` → `distribution_channel`
3. **Risk Hierarchy** (on `fact_bookings`): `risk_tier` → `lead_time_bucket`

## Step 4: Add DAX Measures
Create a dedicated `_Measures` table (*Enter Data → blank table named `_Measures`*) and paste the measures from `powerbi/dax_measures.dax`.
Format percentage measures as `0.00%` and currency measures as `€#,##0`.

## Step 5: Build the 3-Page Dashboard Layout

### Global Slicers (Top/Left Panel on All Pages — Sync Slicers Enabled)
- `dim_date[year]` (Dropdown / Tile)
- `dim_hotel[hotel_name]` (Tile: City Hotel / Resort Hotel)
- `dim_channel[market_segment]` (Dropdown)
- `fact_bookings[deposit_type]` (Dropdown)
- `fact_bookings[risk_tier]` (Tile)

### Page 1: Executive Overview
- **KPI Cards (Top Row):** `Total Bookings` (`86,637`), `Cancellation Rate %` (`27.68%`), `Revenue Lost to Cancellations` (`€11.48M`), `Avg Lead Time (Days)` (`80.3`), `Average Daily Rate (ADR)` (`€107.18`).
- **Line & Clustered Column Chart:** X-axis = `Date Hierarchy` (enables drill-down Year → Quarter → Month → Day); Column = `Total Bookings`; Line = `Cancellation Rate %`.
- **Clustered Bar Chart:** `market_segment` (or `Channel Hierarchy` for drill-down) vs `Cancellation Rate %` and `Revenue Lost to Cancellations`.
- **Donut Chart:** `hotel_name` share of `Canceled Bookings`.

### Page 2: Lead-Time & Channel Deep Dive
- **Line & Column Chart:** `lead_time_bucket` (sorted 0–7d to 365+d) vs `Total Bookings` & `Cancellation Rate %`.
- **Matrix Visual (with Conditional Formatting):** Rows = `Channel Hierarchy`; Columns = `lead_time_bucket`; Values = `Cancellation Rate %`, `Revenue Lost to Cancellations`.
- **Scatter Plot:** X = `Avg Lead Time (Days)`, Y = `Cancellation Rate %`, Size = `Total Bookings`, Legend = `market_segment`.

### Page 3: High-Risk Booking Profile & Revenue Protection
- **Funnel / Bar Chart:** `Risk Hierarchy` (`risk_tier` → `lead_time_bucket`) vs `Cancellation Rate %` and `Total Bookings`.
- **Bar Chart:** `total_of_special_requests` vs `Cancellation Rate %` (shows drop from 33.49% at 0 requests to 21.84% at 1+ requests).
- **Table / Top-N Visual:** Top 15 Country & Segment combinations by `Revenue Lost to Cancellations`.

## Step 6: Save & Export
Save as `powerbi/Hotel_Booking_Cancellation_Dashboard.pbix`.
