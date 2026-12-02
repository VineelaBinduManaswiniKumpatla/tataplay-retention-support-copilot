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

### Task 3: Subscriber Data Cleaning

The subscriber dataset was cleaned using the following rules:

1. Removed 15 exact duplicate rows, reducing the dataset from 2,415 to 2,400 records.
2. Standardised city names by removing unnecessary spaces, converting text to lowercase for mapping, and mapping alternative spellings to canonical city names. A total of 892 values were modified.
3. Standardised six auto-renew spellings into two categories, Yes and No. A total of 695 values were modified.
4. Converted six invalid ages outside the range of 10 to 100 into missing values without removing subscriber records.

#### City Distribution After Cleaning

| City | Subscriber Count |
|---|---:|
| Mumbai | 524 |
| Delhi | 436 |
| Chennai | 391 |
| Bengaluru | 386 |
| Hyderabad | 262 |
| Pune | 245 |
| Kolkata | 156 |
| Total | 2400 |

#### Auto-Renew Distribution

| Auto-Renew | Count |
|---|---:|
| No | 1355 |
| Yes | 1045 |

#### Age Cleaning Results

| Metric | Count |
|---|---:|
| Missing ages before duplicate removal | 99 |
| Missing ages after duplicate removal | 98 |
| Invalid ages converted to missing | 6 |
| Final missing ages | 104 |
| Remaining invalid ages | 0 |

#### Churn Distribution

| Category | Count | Percentage |
|---|---:|---:|
| Churned | 514 | 21.42% |
| Not churned | 1886 | 78.58% |
| Total | 2400 | 100% |

#### Remaining Missing Values

| Column | Missing Count |
|---|---:|
| age | 104 |
| payment_mode | 114 |
| next_cycle_recharge_inr | 514 |
| All other columns | 0 |

The cleaned subscriber dataset contains 2,400 rows and 17 columns. No missing values were imputed during this stage. The original raw dataset remains unchanged.

### Task 4: Recharge Data Cleaning

The recharge dataset was cleaned using the following rules:

1. Removed 60 exact duplicate recharge records, reducing the dataset from 13,055 to 12,995 rows.
2. Removed 10 recharge records associated with unknown subscriber IDs, leaving 12,985 valid records.
3. Standardised recharge status values by removing unnecessary spaces and converting text to lowercase. A total of 5,099 values were modified.
4. Converted recharge amounts into numeric format. Reconstructed 364 malformed text amounts using the corresponding subscriber's monthly recharge amount.
5. Converted recharge dates into datetime format using the YYYY-MM-DD format.

#### Recharge Cleaning Results

| Metric | Count |
|---|---:|
| Raw recharge records | 13055 |
| Duplicate records removed | 60 |
| Records after duplicate removal | 12995 |
| Unknown subscriber records removed | 10 |
| Final clean recharge records | 12985 |
| Status values standardised | 5099 |
| Raw non-numeric amounts | 366 |
| Amounts rebuilt after duplicate and unknown subscriber removal | 364 |
| Remaining invalid amounts | 0 |
| Remaining invalid dates | 0 |
| Remaining duplicate rows | 0 |
| Distinct recharge IDs | 12985 |
| Remaining missing values | 0 |

#### Recharge Status Distribution

| Status | Count |
|---|---:|
| success | 11442 |
| failed | 1422 |
| pending | 121 |
| Total | 12985 |

#### Revenue and Date Validation

| Metric | Result |
|---|---|
| Earliest recharge date | 2025-10-01 |
| Latest recharge date | 2026-03-28 |
| Total successful recharge revenue | INR 6,457,573 |
| Clean recharge dataset shape | (12985, 6) |

Malformed recharge amounts were reconstructed using existing subscriber information rather than statistical imputation. No genuinely missing values were filled.

#### Clean Dataset Storage

The following datasets were saved successfully:

- `data/clean/subscribers.csv` — 2,400 rows and 17 columns.
- `data/clean/recharges.csv` — 12,985 rows and 6 columns.
- `data/clean/plans.csv` — 6 rows and 5 columns.

The original raw datasets remain unchanged. All numerical cleaning checkpoints match the project requirements.

### Task 5: SQLite Database and SQL Queries

The three cleaned datasets were stored in a SQLite database using Python's built-in sqlite3 module and Pandas to_sql().

Database location: `data/tataplay.db`

All four SQL queries were stored in `sql/queries.sql` and executed from Python using pd.read_sql_query().

#### Database Table Validation

| Table | Rows | Columns |
|---|---:|---:|
| subscribers | 2400 | 17 |
| recharges | 12985 | 6 |
| plans | 6 | 5 |

#### Q1: Revenue by Plan

The subscribers, recharges and plans tables were joined using subscriber_id and plan_id. Only successful recharge transactions were included in the revenue calculations.

| Plan | Total Revenue (INR) | Average Recharge (INR) | Distinct Subscribers |
|---|---:|---:|---:|
| Premium | 1471199 | 860.35 | 339 |
| Standard | 1323622 | 492.60 | 559 |
| Standard HD | 1283471 | 645.61 | 407 |
| Premium Plus | 1262398 | 1075.30 | 228 |
| Basic | 782554 | 326.61 | 493 |
| Basic Lite | 334329 | 224.83 | 298 |

**Independent Pandas Verification – Premium Plan**

| Metric | SQL Result | Pandas Result |
|---|---:|---:|
| Total revenue | 1471199 | 1471199 |
| Average recharge | 860.35 | 860.35 |
| Distinct subscribers | 339 | 339 |

The SQL and Pandas results matched exactly.

Business insight: Premium generated the highest total revenue, while Premium Plus had the highest average recharge amount.

#### Q2: Subscribers With No Successful Recharge

A LEFT JOIN was used to identify subscribers without any successful recharge transactions during the observation window.

| Metric | Count |
|---|---:|
| Subscribers with no successful recharge | 76 |
| Subscribers with zero tenure | 68 |
| Subscribers with non-zero tenure | 8 |

An INNER JOIN would exclude subscribers without matching successful recharge records. A LEFT JOIN preserves all subscriber records, allowing unmatched records to be identified using the IS NULL condition.

Business insight: Most subscribers without successful recharge transactions are newly registered customers. The remaining eight subscribers may require investigation.

#### Q3: Subscriber Ranking Within Each City

Successful recharge amounts were aggregated for each subscriber. Three SQL window functions were used to rank subscribers independently within each city.

- RANK assigns equal ranks to tied values and skips subsequent ranks.
- DENSE_RANK assigns equal ranks without skipping subsequent ranks.
- ROW_NUMBER assigns a unique sequential number, with subscriber_id used to break revenue ties.

**Rank-1 Subscriber Counts**

| City | Rank-1 Count |
|---|---:|
| Bengaluru | 10 |
| Chennai | 10 |
| Delhi | 5 |
| Hyderabad | 5 |
| Kolkata | 2 |
| Mumbai | 6 |
| Pune | 4 |
| Total | 42 |

**Sample Ranking Results – Bengaluru**

| Subscriber ID | Total Revenue | RANK | DENSE_RANK | ROW_NUMBER |
|---|---:|---:|---:|---:|
| TP00106 | 6876 | 1 | 1 | 1 |
| TP00126 | 6876 | 1 | 1 | 2 |
| TP02394 | 6876 | 1 | 1 | 10 |
| TP00463 | 6582 | 11 | 2 | 11 |
| TP00593 | 6288 | 15 | 3 | 15 |

Ten Bengaluru subscribers shared the highest revenue of INR 6,876. Therefore, the next distinct revenue received RANK 11 and DENSE_RANK 2.

#### Q4: Running Total of Successful Recharges

The cumulative successful recharge revenue for subscriber TP00010 was calculated using the SUM window function. Transactions were ordered by recharge_date and recharge_id.

| Recharge ID | Recharge Date | Amount (INR) | Running Total (INR) |
|---|---|---:|---:|
| R000053 | 2025-10-15 | 498 | 498 |
| R000055 | 2025-12-15 | 498 | 996 |
| R000056 | 2026-01-15 | 498 | 1494 |
| R000057 | 2026-02-15 | 498 | 1992 |
| R000058 | 2026-03-13 | 498 | 2490 |

Total successful recharge records: 5

Final cumulative revenue: INR 2,490

All four SQL query checkpoints matched the project requirements.

### Part A Conclusion

The raw synthetic datasets were successfully audited, cleaned, validated and stored in a SQLite database.

The final trusted dataset contains 2,400 subscribers, 12,985 recharge transactions and six subscription plans. The overall churn rate is 21.42%, and the total successful recharge revenue is INR 6,457,573.

No missing values were imputed during Part A. The cleaned datasets and database provide the foundation for churn prediction, subscriber segmentation, revenue prediction and the AI support copilot in the subsequent parts.


