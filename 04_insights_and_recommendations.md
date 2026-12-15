# Insights Summary & Strategic Recommendations

## 1. Executive Summary
Across **86,637** validated hotel bookings (`2015–2017`), **23,985 bookings were canceled (27.68%)**, resulting in **€11.48M in lost gross room revenue** (out of €34.45M booked). Cancellations are not uniform: they are heavily concentrated in **City Hotel (30.20% vs 23.71% Resort)**, **peak summer/spring months (August 32.36%, July 31.99%)**, **Online Travel Agencies (35.55%)**, and **long-lead bookings (>90 days, reaching 41.00% at 365+ days)**.

---

## 2. Key Analytical Findings

### A. Cancellation Rate by Month (Seasonality)
- **Peak Cancellation Months:** **August (`32.36%`, n=11,194)**, **July (`31.99%`, n=9,988)**, **April (`30.53%`, n=7,870)**, and **June (`30.45%`, n=7,721)**.
- **Lowest Cancellation Months:** **November (`21.40%`, n=4,916)**, **January (`22.29%`, n=4,638)**, and **February (`23.30%`, n=6,030)**.
- **Insight:** Peak summer demand coincides with speculative early booking and free-cancellation OTA shopping, creating the highest absolute revenue exposure in July–August.

### B. Cancellation Rate by Channel & Market Segment
- **Online TA** dominates volume (`51,285` bookings, `59.2%` of all clean bookings) and exhibits the **highest major-segment cancellation rate at `35.55%`** (avg lead time `80.2` days).
- **Groups** has a `27.21%` cancellation rate (`4,891` bookings) with the longest average lead time (`148.1` days).
- **Direct (`14.87%`)**, **Offline TA/TO (`14.95%`)**, and **Corporate (`12.20%`)** bookings are more than **2× more reliable** than Online TA.
- By `distribution_channel`, **TA/TO (`31.15%`, €10.36M lost)** accounts for **90.2%** of all cancellation revenue loss.

### C. Cancellation Rate by Lead-Time Bucket (Monotonic Escalation)
| Lead-Time Bucket | Bookings | Cancellation Rate | Revenue Lost (EUR) |
| :--- | :---: | :---: | :---: |
| `0-7d (Last Minute)` | 17,855 | **8.51%** | €385,213 |
| `8-30d (Short-Term)` | 16,234 | **25.50%** | €1,767,351 |
| `31-90d (Medium-Term)` | 22,633 | **32.14%** | €3,305,095 |
| `91-180d (Long-Term)` | 18,190 | **35.07%** | €3,462,951 |
| `181-365d (Very Long-Term)` | 11,164 | **39.79%** | €2,505,593 |
| `365+d (Advance >1 Yr)` | 561 | **41.00%** | €52,440 |

- Bookings placed **>180 days in advance** cancel at nearly **5× the rate** of last-minute (`0–7d`) bookings.

### D. High-Risk Booking Profile
Using our composite `booking_risk_score` (0–100) and multi-dimensional segmentation, two distinct high-risk profiles emerge:

1. **Highest-Propensity Profile (`Critical Risk` — `98.11%` cancel rate, `n=1,004`):**
   - **Attributes:** `Non Refund` deposit (`94.70%` overall cancel rate) + `Groups` or `Offline TA/TO` + `181–365+ days` lead time + `0` special requests.
   - **Example:** `City Hotel | Groups | 365+d | Non Refund` had **100.00% cancellation** (`115/115`); `City Hotel | Groups | 181–365d | Non Refund` had **99.49% cancellation** (`197/198`). (Typically reflects speculative/unconfirmed group blocks entered with placeholder Non-Refund flags.)

2. **Highest-Revenue-Loss Profile (`High-Volume OTA Risk` — `42%–55%` cancel rate, `€6.87M+` combined loss):**
   - **Attributes:** `Online TA` + `No Deposit` + `31–365 days` lead time + `0` special requests.
   - **Top Revenue-Loss Segments:**
     - `City Hotel | Online TA | 31–90d | No Deposit`: **€1.78M lost** (`39.16%` cancel rate, `n=10,801`)
     - `City Hotel | Online TA | 91–180d | No Deposit`: **€1.63M lost** (`42.21%` cancel rate, `n=8,254`)
     - `Resort Hotel | Online TA | 91–180d | No Deposit`: **€1.22M lost** (`46.50%` cancel rate, `n=3,499`)
     - `Resort Hotel | Online TA | 181–365d | No Deposit`: **€1.08M lost** (`54.99%` cancel rate, `n=2,335`)

3. **Behavioral Engagement Signals:**
   - **Special Requests:** Bookings with `0` special requests cancel at **`33.49%`**, vs **`21.84%`** for bookings with `1+` special requests.
   - **Room Assignment:** Bookings where the assigned room differed from reserved (e.g., upgrades/reassignments) canceled at only **`4.80%`**, vs **`31.60%`** when unchanged.

---

## 3. Actionable Recommendations

1. **Tiered Deposit & Cancellation Policy for Long-Lead Online TA (`>90 days`):**
   Require a **1-night refundable deposit or credit-card pre-authorization** at `T-30 days` for `Online TA | No Deposit` bookings with lead time `> 90 days`, targeting the **€5.86M+** revenue-loss pool in the 91–365d buckets.
2. **Automated Pre-Arrival Engagement at `T-14` and `T-7` Days:**
   Trigger personalized upsell/preference emails (room preference, parking, early check-in) to `0-special-request` OTA bookings. Moving a guest from `0` to `1+` special requests correlates with an **11.65 percentage-point drop** in cancellation rate.
3. **Dynamic Overbooking Buffers by Risk Tier & Month:**
   Calibrate overbooking buffers using `risk_tier` and `month_name`—applying higher buffers in **July–August** (`32%+` cancel rate) at **City Hotel** and conservative buffers in **November–January** (`21–22%`).
4. **Channel Shift Incentives Toward Direct & Corporate:**
   Offer value-add perks (free breakfast, late checkout, or loyalty points) for **Direct** bookings (`14.87%` cancel rate vs `35.55%` Online TA) to reduce OTA commission and cancellation volatility.
