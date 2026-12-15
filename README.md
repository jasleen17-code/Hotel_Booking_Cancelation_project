# Hotel Booking and Cancellation Analysis

**Domain:** Travel, Transport, and Food  
**Role:** Senior Data Analyst  
**Tech Stack:** Python (pandas, numpy, matplotlib, seaborn, Jupyter), Oracle SQL (DDL, SQL*Loader, Views, Analytical Queries), Power BI (Star Schema, DAX, Slicers & Drill-Down)

---

## Project Overview

This end-to-end analytics project investigates hotel booking demand and cancellation drivers across **119,390 raw reservations** (`2015–2017`) for **City Hotel** and **Resort Hotel**. After rigorous data-quality auditing and deduplication (`86,637` clean bookings), the analysis quantifies **€11.48M in revenue lost to cancellations (27.68% cancellation rate)** and profiles high-risk bookings by **month**, **channel**, **lead time**, **deposit type**, and **guest engagement**.

### Key Results at a Glance
- **Clean Dataset:** `86,637` valid bookings (removed `31,994` exact duplicates, `591` zero-night stays, `166` zero-guest bookings, and `2` ADR outliers).
- **Overall Cancellation Rate:** `27.68%` (`City Hotel: 30.20%`, `Resort Hotel: 23.71%`).
- **Peak Cancellation Months:** August (`32.36%`), July (`31.99%`), April (`30.53%`).
- **Highest-Risk Channel:** `Online TA` (`35.55%` cancel rate, `51,285` bookings).
- **Lead-Time Escalation:** Rises monotonically from `8.51%` (`0–7 days`) to `41.00%` (`365+ days`).
- **Composite Risk Tiers:** `Low Risk (11.59%)` → `Medium Risk (30.68%)` → `High Risk (58.87%)` → `Critical Risk (98.11%)`.

---

## Repository Structure

```text
├── hotel_bookings.csv                          # Original raw dataset (119,390 rows)
├── README.md                                   # Project documentation & setup guide
├── data/
│   ├── cleaned_hotel_bookings.csv              # Cleaned dataset with engineered features (86,637 rows)
│   └── star_schema/                            # Star-schema CSVs for Oracle SQL & Power BI
│       ├── dim_hotel.csv                       # 2 rows
│       ├── dim_date.csv                        # 793 rows
│       ├── dim_channel.csv                     # 26 rows
│       ├── dim_customer.csv                    # 442 rows
│       └── fact_bookings.csv                   # 86,637 rows
├── python/
│   ├── 01_data_audit_and_cleaning.py           # Audit, deduplication, edge-case cleaning, lead-time & risk features
│   ├── 02_eda_and_visuals.py                   # Validated summary tables & high-res charts
│   └── hotel_booking_analysis.ipynb            # Interactive Jupyter notebook
├── sql/
│   ├── 01_ddl_star_schema.sql                  # Oracle SQL DDL (tables, PK/FK/CHECK constraints, indexes)
│   ├── 02_load_data.sql                        # Oracle SQL*Loader instructions & integrity checks
│   ├── ctl/fact_bookings.ctl                   # SQL*Loader control file
│   ├── 03_views_kpi.sql                        # Oracle analytical views
│   └── 04_analytical_queries.sql               # 8 production Oracle SQL queries
├── powerbi/
│   ├── POWERBI_BUILD_GUIDE.md                  # Step-by-step Power BI Desktop (.pbix) build guide
│   └── dax_measures.dax                        # Complete DAX measures library
├── docs/
│   ├── 01_problem_statement_and_kpis.md        # Problem statement & formal KPI definitions
│   ├── 02_er_and_star_schema.md                # Mermaid ER diagram & feature dictionary
│   ├── 03_data_quality_report.md               # Raw vs clean audit & edge-case log
│   └── 04_insights_and_recommendations.md      # Executive insights & high-risk booking profile
└── outputs/
    ├── figures/                                # 4 analytical charts (.png)
    └── summary_tables/                         # 9 validated summary CSVs & audit JSON
```

---

## How to Run & Reproduce

### 1. Python Pipeline
```powershell
python python/01_data_audit_and_cleaning.py
python python/02_eda_and_visuals.py
```
Or open `python/hotel_booking_analysis.ipynb` in Jupyter / VS Code.

### 2. Oracle SQL
1. Execute `sql/01_ddl_star_schema.sql` in Oracle SQL Developer / SQL*Plus to create the Star Schema.
2. Load `data/star_schema/*.csv` using SQL*Loader (`sql/02_load_data.sql` & `sql/ctl/fact_bookings.ctl`).
3. Create reporting views via `sql/03_views_kpi.sql` and run `sql/04_analytical_queries.sql`.

### 3. Power BI Dashboard (`.pbix`)
Follow `powerbi/POWERBI_BUILD_GUIDE.md` to import the 5 pre-built Star-Schema CSVs (`data/star_schema/`), configure the 1-to-many relationships, paste `powerbi/dax_measures.dax`, and save `Hotel_Booking_Cancellation_Dashboard.pbix`.
