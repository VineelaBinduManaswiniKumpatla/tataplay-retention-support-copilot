# tataplay-retention-support-copilot
# Tata Play Subscriber Retention & Support Copilot

## Overview

This project aims to develop an end-to-end Data Science and AI solution for subscriber retention and customer support using synthetic Tata Play subscription data.

The project consists of four connected parts:

- Part A: Data Foundation
- Part B: Churn Prediction
- Part C: Subscriber Segmentation and Revenue at Risk
- Part D: Support Copilot

## Reproduce

The project uses Python 3.12.10 and a virtual environment.

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and execute the scripts:

```bash
pip install -r requirements.txt
python generate_data.py
python part_a.py
```

## Part A – Data Foundation

### Task 1: Environment Setup and Data Generation

The supplied `generate_data.py` and `mock_llm.py` files were saved without modification.

Data generation output:

```text
generated: subscribers=2415 recharges_raw=13055 tickets=150 policy_files=5
```

### Task 2: Raw Data Audit

#### Dataset Shapes

| Dataset | Rows | Columns |
|---|---:|---:|
| Subscribers | 2415 | 17 |
| Recharges | 13055 | 6 |
| Plans | 6 | 5 |

#### Subscriber Data Audit

| Column | Data Type | Missing Count | Missing Percentage |
|---|---|---:|---:|
| subscriber_id | str | 0 | 0.00% |
| city | str | 0 | 0.00% |
| plan_id | str | 0 | 0.00% |
| tenure_months | int64 | 0 | 0.00% |
| age | float64 | 99 | 4.10% |
| payment_mode | str | 116 | 4.80% |
| auto_renew | str | 0 | 0.00% |
| add_on_count | int64 | 0 | 0.00% |
| monthly_recharge_inr | int64 | 0 | 0.00% |
| hours_watched_per_week | float64 | 0 | 0.00% |
| hd_hours_per_week | float64 | 0 | 0.00% |
| sports_hours_per_week | float64 | 0 | 0.00% |
| channels_watched | int64 | 0 | 0.00% |
| support_calls_90d | int64 | 0 | 0.00% |
| closure_request_logged | str | 0 | 0.00% |
| next_cycle_recharge_inr | float64 | 516 | 21.37% |
| churned | int64 | 0 | 0.00% |

#### Recharge Data Audit

| Column | Data Type | Missing Count | Missing Percentage |
|---|---|---:|---:|
| recharge_id | str | 0 | 0.00% |
| subscriber_id | str | 0 | 0.00% |
| recharge_date | str | 0 | 0.00% |
| amount_inr | str | 0 | 0.00% |
| status | str | 0 | 0.00% |
| channel | str | 0 | 0.00% |

#### Data Quality Findings

| Audit Metric | Count |
|---|---:|
| Subscriber duplicate rows | 15 |
| Distinct subscriber IDs | 2400 |
| Invalid ages | 6 |
| City spelling variations | 22 |
| Auto-renew spelling variations | 6 |
| Recharge duplicate rows | 60 |
| Distinct recharge IDs | 12995 |
| Non-numeric recharge amounts | 366 |
| Recharge status spelling variations | 6 |
| Unknown subscriber recharge rows | 10 |

The raw data audit identified duplicate records, missing values, inconsistent categorical values, invalid ages, non-numeric recharge amounts and recharge records associated with unknown subscribers.

No missing values were filled, and no raw data was modified during the audit.

## Part B – Churn Prediction

## Part C – Segments and Revenue

## Part D – Support Copilot

## Limitations and Next Steps
