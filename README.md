# India UPI Spend Forecast 2027

Python forecast and REST API built on 24 months of published UPI totals (2025 and 2026), with a 20,000-row **synthetic** dataset for segment analysis.

## Result
| Measure | Value |
|---|---|
| 2025 actual | ₹299.7 lakh crore |
| 2026 actual | ₹356.7 lakh crore |
| **2027 forecast** | **₹415.6 lakh crore** (about +17%) |
| Second method (trend line) | ₹409.0 lakh crore |
| Merchant payments, rough estimate | ₹128 lakh crore |

| Method | Error on last 6 months |
|---|---|
| Yearly growth (chosen) | 2.03% |
| Trend line | 2.55% |

The forecast covers all UPI, including person-to-person transfers. There is no QR-only total in the data used.

![Forecast](charts/forecast.png)
![Actuals](charts/actuals.png)

## Two kinds of data
| File | Real? | Used for |
|---|---|---|
| `data/upi_monthly.csv` | Published monthly totals (24 rows) | The forecast |
| `data/synthetic_transactions.csv` | **No, generated** (20,000 rows) | Practising filters, grouping, charts and the API |

The synthetic rows follow 2026 monthly volume shares, the November 2026 merchant share (62.6%) and average amounts (₹620 merchant, ₹2,331 person). Cities, user groups, categories and hours are **assumptions**, so their charts are not findings about India. The synthetic data is not used in the forecast.

![Category](charts/synthetic_category.png)
![User group](charts/synthetic_user_group.png)
![City](charts/synthetic_city.png)
![Hour](charts/synthetic_hour.png)

## Flow
```mermaid
flowchart LR
    A[24 months of totals] --> B[Compare two methods] --> C[2027 forecast]
    A --> D[Calibrate generator] --> E[20,000 synthetic rows]
    C --> F[REST API]
    E --> F
    C --> G[Charts]
    E --> G
```

## Run
```bash
pip install -r requirements.txt
python generate_data.py
python automate.py
uvicorn api:app --reload    # http://127.0.0.1:8000/docs
pytest                      # 7 tests
```

| Method | Path | Purpose |
|---|---|---|
| GET | /health | API status |
| GET | /actuals | Monthly totals |
| POST | /actuals | Add the next month |
| GET | /forecast | 2027 forecast |
| GET | /transactions?city=Mumbai&limit=5 | Synthetic rows with filters |
| GET | /segments/category | Synthetic totals by group |

## Sources
- NPCI: https://www.npci.org.in/product/upi/product-statistics
- 2025 months: https://data.indiadispatch.com/payments/upi-transactions
- 2026 months: https://zepio.io/blog/upi-statistics
- December 2026: https://www.business-standard.com/finance/news/upi-transactions-december-2026-record-25-85-billion-npci-digital-payments-127010100299_1.html

## Limitations
Yearly growth assumes recent growth continues. Policy changes and shocks are not modelled. The API has no login.

*Learning project built with AI assistance. Not financial advice.*
