# Data-Quality Audit & Cleaning Report

**Source File:** `hotel_bookings.csv`  
**Cleaning Script:** `python/01_data_audit_and_cleaning.py`  
**Audit Summary JSON:** `outputs/summary_tables/data_quality_audit.json`

---

## 1. Raw Dataset Profile
- **Raw Row Count:** `119,390`
- **Raw Column Count:** `32`
- **Raw Cancellation Rate:** `37.04%` (inflated by `31,994` exact duplicate rows)
- **Hotels Covered:** `City Hotel` (`79,330` raw) and `Resort Hotel` (`40,060` raw)
- **Arrival Years:** `2015`, `2016`, `2017`

---

## 2. Identified Data-Quality Issues & Edge Cases

| Issue Category | Raw Count | Description & Impact | Remediation Applied |
| :--- | :---: | :--- | :--- |
| **Exact Duplicate Bookings** | `31,994` | Identical across all 32 columns; disproportionately concentrated in canceled group/bulk PMS entries, inflating raw cancellation rate from `27.68%` to `37.04%`. | Deduplicated keeping first occurrence (`87,396` rows remaining). |
| **Zero-Night Stays** | `715` (`591` post-dedup) | `stays_in_weekend_nights + stays_in_week_nights = 0`. Invalid for room-night and ADR revenue calculations. | Removed post-dedup (`591` rows removed). |
| **Zero-Guest Bookings** | `180` (`166` post-dedup) | `adults + children + babies = 0`. Ghost/test reservations with no guests. | Removed post-dedup (`166` rows removed). |
| **Missing `country`** | `488` | Null ISO-3 country codes. | Imputed as `'Unknown'` to preserve booking & revenue records. |
| **Missing `children`** | `4` | Null child counts. | Imputed as `0` and cast to integer. |
| **Missing `agent` / `company`** | `16,340` / `112,593` | Nulls represent direct/non-agency or non-corporate bookings. | Imputed as `0` (meaning No Agent / No Company) and cast to integer. |
| **ADR Anomalies** | `2` | 1 negative ADR (`-6.38`) and 1 extreme data-entry outlier (`5400.00`). | Removed (`2` rows removed). |
| **`Undefined` Categories** | `1,169` meal, `2` segment, `5` channel | Ambiguous PMS codes. | Standardized `meal = 'Undefined'` to `'SC'` (Self Catering / No Meal); mapped `market_segment` and `distribution_channel` `'Undefined'` to `'Unknown'`. |

---

## 3. Step-by-Step Row Reconciliation

| Step | Rows Removed | Rows Remaining |
| :--- | :---: | :---: |
| 0. Raw `hotel_bookings.csv` | — | `119,390` |
| 1. Remove exact duplicate rows | `31,994` | `87,396` |
| 2. Remove zero-guest bookings | `166` | `87,230` |
| 3. Remove zero-night stays | `591` | `86,639` |
| 4. Remove negative or extreme ADR (`< 0` or `> 1000`) | `2` | **`86,637`** |

- **Total Rows Removed:** `32,753` (`27.43%` of raw rows)
- **Final Clean Analytical Dataset:** `86,637` rows (`27.68%` cancellation rate)
- **Referential Integrity Check:** `0` orphan foreign keys across all 4 Star-Schema dimensions (`DIM_HOTEL`: 2, `DIM_DATE`: 793, `DIM_CHANNEL`: 26, `DIM_CUSTOMER`: 442).
