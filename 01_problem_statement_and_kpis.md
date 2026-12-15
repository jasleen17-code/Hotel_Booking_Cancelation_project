# Problem Statement & KPI Definitions

## 1. Business Problem Statement

Hotel operators face substantial revenue leakage and inventory forecasting uncertainty due to booking cancellations. Across the 2015–2017 booking demand dataset (`86,637` validated bookings after deduplication and quality filtering), **27.68% of all bookings (`23,985` reservations)** were canceled, representing **€11.48 million** in lost gross booked room revenue (`33.32%` of total €34.45M booked revenue).

Without granular visibility into *when* bookings cancel (seasonality), *where* they originate (OTA vs Direct vs Groups), and *how far in advance* they are placed (lead time), revenue managers cannot optimize overbooking buffers, deposit policies, or targeted pre-arrival engagement.

### Project Objectives
1. **Audit & Cleanse** raw PMS booking records (`119,390` rows) to resolve duplicate entries, zero-night stays, zero-guest records, missing countries, and ADR outliers.
2. **Engineer Lead-Time & Risk Features** in Python to quantify non-linear cancellation escalation and build an actionable composite booking risk score (`0–100`).
3. **Model & Query in Oracle SQL** using a normalized Kimball Star Schema (`FACT_BOOKINGS` + 4 dimensions) with production views and analytical queries.
4. **Deliver Decision-Ready BI** with DAX measures, slicers, drill-down hierarchies, and executive insights profiling high-risk bookings.

---

## 2. Core KPI Definitions

| KPI Name | Business Definition | Mathematical Formula | Observed Benchmark (Clean) |
| :--- | :--- | :--- | :--- |
| **Total Bookings** | Count of valid, deduplicated reservations | $\text{COUNT}(\text{booking\_id})$ | `86,637` |
| **Canceled Bookings** | Reservations where `is_canceled = 1` | $\sum \text{is\_canceled}$ | `23,985` |
| **Cancellation Rate (%)** | Share of total bookings that were canceled | $\frac{\text{Canceled Bookings}}{\text{Total Bookings}} \times 100$ | `27.68%` |
| **Average Lead Time (Days)** | Mean days elapsed between booking date and arrival date | $\frac{1}{N}\sum \text{lead\_time}$ | `80.3 days` |
| **Average Daily Rate (ADR)** | Mean nightly room rate across valid bookings | $\frac{1}{N}\sum \text{adr}$ | `€107.18` |
| **Avg Length of Stay** | Mean total nights (`weekend + week`) per booking | $\frac{1}{N}\sum \text{total\_nights}$ | `3.65 nights` |
| **Gross Booked Revenue** | Total estimated room revenue before cancellations | $\sum (\text{adr} \times \text{total\_nights})$ | `€34,446,254.93` |
| **Revenue Lost to Cancellations** | Estimated room revenue lost from canceled bookings | $\sum (\text{estimated\_revenue} \mid \text{is\_canceled}=1)$ | `€11,478,642.98` |
| **Realized Revenue** | Revenue retained from fulfilled/non-canceled bookings | $\text{Gross Booked Revenue} - \text{Revenue Lost}$ | `€22,967,611.95` |
| **Long-Lead Share (%)** | Share of bookings placed $> 90$ days before arrival | $\frac{\text{Bookings with lead\_time} > 90}{\text{Total Bookings}} \times 100$ | `34.53%` (`29,915`) |
| **High/Critical Risk Share (%)** | Share of bookings with composite risk score $\ge 50$ | $\frac{\text{High + Critical Risk Bookings}}{\text{Total Bookings}} \times 100$ | `10.83%` (`9,384`) |
