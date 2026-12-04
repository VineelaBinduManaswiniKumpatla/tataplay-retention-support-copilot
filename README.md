# Tata Play Subscriber Retention & Support Copilot

## Overview

This project aims to develop an end-to-end Data Science and AI solution for subscriber retention and customer support using synthetic Tata Play subscription data.

The project consists of four connected parts:

- Part A: Data Foundation
- Part B: Churn Prediction
- Part C: Subscriber Segmentation and Revenue at Risk
- Part D: Support Copilot

## Reproduce

The project uses Python 3.12.10 and a virtual environment. Run the following commands from the repository root in Windows PowerShell. Python 3.12 must be installed.

1. Create a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   ```

2. Activate the virtual environment:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Select the offline mock language model:

   ```powershell
   $env:LLM_MODE = "mock"
   ```

5. Generate the supplied synthetic data:

   ```powershell
   python generate_data.py
   ```

6. Execute Part A:

   ```powershell
   python part_a.py
   ```

7. Execute Part B:

   ```powershell
   python part_b.py
   ```

8. Execute Part C:

   ```powershell
   python part_c.py
   ```

9. Execute Part D:

   ```powershell
   python part_d.py
   ```

Part D uses `llm_client.py` for LLM communication, error handling,
retries and request tracking. The support copilot implementation
is contained in `copilot.py`, while `part_d.py` serves as the
execution entry point.

The first Part D run downloads the free ONNX MiniLM embedding model (approximately 80 MB); subsequent runs can use the local cache. No paid service or API key is required. The supplied generator and mock are used unmodified.

### Environment and Library Versions

| Library | Version Used |
|---|---|
| Python | 3.12.10 |
| pandas | 3.1.2 |
| numpy | 2.5.5 |
| scikit-learn | 1.9.1 |
| joblib | 1.6.0 |
| pydantic | 2.14.4 |
| langchain-core | 1.8.5 |
| chromadb | 1.5.9 |
| requests | 2.34.2 |

Dependency verification using python -m pip check returned "No broken requirements found."

The pandas, numpy and langchain-core versions differ from the supplied reference environment. All reported results reflect the actual execution environment and experimental configurations.

The installed dependency versions are recorded in requirements.txt.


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

## Part B – Churn Prediction

### Task 1: Problem Framing

The objective is to predict subscriber churn in April 2026 using subscriber information and recharge history available up to 31 March 2026.

| Question | Answer |
|---|---|
| What business decision does the prediction support? | Identifying subscribers likely to cancel their subscriptions so that proactive retention actions can be taken. |
| Who acts on the prediction and what action do they take? | The retention desk contacts high-risk subscribers and recommends suitable retention offers or support interventions. |
| What is the exact target column? | `churned` |
| Is the target a number, category or absent? | Binary categorical variable represented by 0 and 1. This is a supervised binary classification problem. |
| What is the cost of an incorrect prediction? | False Negative: INR 1,200. False Positive: INR 300. |

#### Class Distribution

| Class | Count | Percentage |
|---|---:|---:|
| Not churned (0) | 1886 | 78.58% |
| Churned (1) | 514 | 21.42% |
| Total | 2400 | 100% |

The dataset is imbalanced. Therefore, accuracy alone is insufficient for evaluating model performance.

The models will be evaluated using precision, recall, F1-score and business cost.

Business Cost = (1200 × False Negatives) + (300 × False Positives)

### Task 2: Modelling Dataset, Feature Engineering and Data Leakage

The cleaned subscriber and recharge datasets from Part A were used to construct the modelling dataset.

Three additional features were created using recharge history available up to 31 March 2026.

| Feature | Description |
|---|---|
| `n_success_6m` | Number of successful recharges during the six-month observation period. |
| `n_failed_6m` | Number of failed recharges during the six-month observation period. |
| `recency_days` | Number of days between the snapshot date and the latest successful recharge. |

#### Feature Engineering Validation

| Metric | Result |
|---|---:|
| Modelling dataset rows | 2400 |
| Modelling dataset columns | 20 |
| Total successful recharges | 11442 |
| Total failed recharges | 1422 |
| Missing recency values | 76 |

Missing recharge counts were replaced with zero. Missing recency values were retained because those subscribers had no successful recharge history.

A reusable `build_features()` function was implemented for consistent feature generation in subsequent project stages.

#### Train, Validation and Test Split

Stratified splitting was performed using random_state=42.

| Dataset | Rows | Churned | Non-Churned | Churn Percentage |
|---|---:|---:|---:|---:|
| Training | 1440 | 308 | 1132 | 21.39% |
| Validation | 480 | 103 | 377 | 21.46% |
| Testing | 480 | 103 | 377 | 21.46% |

Subscriber ID overlap checks confirmed that all three datasets were mutually exclusive.

#### Data Leakage Experiment

Two Random Forest models were trained to demonstrate the impact of data leakage.

| Model | Validation Accuracy | Validation F1 |
|---|---:|---:|
| With leakage | 0.9833 | 0.9612 |
| Without leakage | 0.8229 | 0.5087 |

The following leakage columns were excluded from all subsequent churn models:

- `closure_request_logged`: Contains information recorded while a subscriber is leaving.
- `next_cycle_recharge_inr`: Contains future recharge information unavailable at prediction time.

Including these columns artificially inflated model performance. Removing them produced a more realistic estimate of predictive performance.

### Task 3: Data Preprocessing

A ColumnTransformer was implemented with separate numerical and categorical preprocessing pipelines.

Numerical preprocessing:

- Median imputation.
- StandardScaler.

Categorical preprocessing:

- Most frequent category imputation.
- OneHotEncoder with handle_unknown="ignore".

The preprocessing pipeline was fitted exclusively on training data.

| Metric | Result |
|---|---:|
| Numerical input features | 12 |
| Categorical input features | 4 |
| Total original input features | 16 |
| Transformed numerical features | 12 |
| One-hot encoded features | 19 |
| Total transformed features | 31 |
| Training shape before preprocessing | (1440, 16) |
| Training shape after preprocessing | (1440, 31) |
| Validation shape after preprocessing | (480, 31) |
| Training median age | 38 |
| Missing values after preprocessing | 0 |

During cross-validation, preprocessing was fitted independently within each training fold using a Pipeline.

### Task 4: Baseline Models and Overfitting

Four baseline models were trained and evaluated using the validation dataset at the default classification threshold.

| Model | Train Accuracy | Validation Accuracy | Precision | Recall | F1 | Business Cost (INR) |
|---|---:|---:|---:|---:|---:|---:|
| Majority Classifier | 0.7861 | 0.7854 | 0.0000 | 0.0000 | 0.0000 | 123600 |
| Logistic Regression | 0.8333 | 0.8333 | 0.6456 | 0.4951 | 0.5604 | 70800 |
| Decision Tree | 1.0000 | 0.7500 | 0.4286 | 0.4951 | 0.4595 | 82800 |
| Random Forest | 1.0000 | 0.8229 | 0.6250 | 0.4369 | 0.5143 | 77700 |

#### Baseline Confusion Matrix Results

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Majority Classifier | 377 | 0 | 103 | 0 |
| Logistic Regression | 349 | 28 | 52 | 51 |
| Decision Tree | 309 | 68 | 52 | 51 |
| Random Forest | 350 | 27 | 58 | 45 |

The majority classifier achieved 78.54% validation accuracy but failed to identify any churners. This demonstrates why accuracy alone is insufficient for an imbalanced classification problem.

Logistic Regression achieved the highest baseline validation F1-score and lowest business cost.

#### Decision Tree Depth Experiment

| Max Depth | Train Accuracy | Validation Accuracy | Train F1 | Validation F1 |
|---:|---:|---:|---:|---:|
| 1 | 0.8146 | 0.7771 | 0.4836 | 0.4339 |
| 2 | 0.8319 | 0.8104 | 0.4424 | 0.4129 |
| 3 | 0.8389 | 0.8062 | 0.4867 | 0.4076 |
| 4 | 0.8438 | 0.8000 | 0.4989 | 0.4217 |
| 5 | 0.8625 | 0.7958 | 0.6400 | 0.5288 |
| 6 | 0.8826 | 0.7979 | 0.7061 | 0.5446 |
| 7 | 0.9076 | 0.7771 | 0.7569 | 0.4880 |
| 8 | 0.9243 | 0.7521 | 0.8222 | 0.4893 |
| 9 | 0.9438 | 0.7583 | 0.8581 | 0.4679 |
| 10 | 0.9569 | 0.7458 | 0.8960 | 0.4404 |

Best decision tree depth: 6

Best validation F1-score: 0.5446

Training accuracy increased as tree depth increased, while validation performance deteriorated beyond depth six. This demonstrates overfitting, where increasingly complex models learn training-specific patterns that do not generalise well.

### Task 5: Hyperparameter Tuning and Cross-Validation

GridSearchCV was used with five-fold StratifiedKFold cross-validation, shuffle=True, random_state=42 and F1 scoring.

Only training data was used for hyperparameter tuning.

#### Logistic Regression

Parameter grid:

- C: 0.01, 0.1, 1, 10, 100

Total combinations: 5

Total cross-validation fits: 25

#### Random Forest

Parameter grid used:

- n_estimators: 50, 100, 200
- max_depth: 4, 6, 8, 10, None
- max_features: 3, 5, sqrt

Total combinations: 45

Total cross-validation fits: 225

#### Cross-Validation Results

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Best C | 100 | Not applicable |
| Best max_depth | Not applicable | 10 |
| Best max_features | Not applicable | 5 |
| Best n_estimators | Not applicable | 50 |
| Mean CV F1 | 0.5073 | 0.4661 |
| CV standard deviation | 0.0352 | 0.0501 |
| Validation accuracy | 0.8292 | 0.8354 |
| Validation F1 at default threshold | 0.5495 | 0.5269 |

Logistic Regression demonstrated greater consistency across cross-validation folds, with a standard deviation of 0.0352 compared with 0.0501 for Random Forest. A lower standard deviation indicates more stable performance across different subsets of training data, increasing confidence in model generalisation.

The Random Forest hyperparameter search evaluated 45 combinations across five folds, resulting in 225 cross-validation fits. Although the results differ from the supplied reference values, the actual experimental results and parameter grid have been documented for reproducibility.

### Task 6: Cost-Based Threshold Selection and Final Testing

The classification threshold was evaluated from 0.10 to 0.90 in increments of 0.05.

Business Cost = (1200 × FN) + (300 × FP)

Threshold selection was performed exclusively on validation data.

#### Validation Threshold Sweep

| Threshold | Logistic Regression Cost (INR) | Random Forest Cost (INR) |
|---:|---:|---:|
| 0.10 | 65400 | 70800 |
| 0.15 | 61200 | 60900 |
| 0.20 | 56400 | 57900 |
| 0.25 | 60600 | 60900 |
| 0.30 | 61500 | 59400 |
| 0.35 | 62400 | 60300 |
| 0.40 | 63900 | 62400 |
| 0.45 | 66600 | 66900 |
| 0.50 | 72300 | 76800 |
| 0.55 | 75300 | 82500 |
| 0.60 | 79500 | 92700 |
| 0.65 | 80400 | 102300 |
| 0.70 | 85800 | 108900 |
| 0.75 | 88500 | 111600 |
| 0.80 | 91800 | 118800 |
| 0.85 | 98400 | 122400 |
| 0.90 | 109200 | 122400 |

#### Optimal Validation Thresholds

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Selected threshold | 0.20 | 0.20 |
| Validation accuracy | 0.7271 | 0.7042 |
| Validation precision | 0.4286 | 0.4076 |
| Validation recall | 0.8155 | 0.8350 |
| Validation F1 | 0.5619 | 0.5478 |
| Minimum validation cost | 56400 | 57900 |

Selected model: Logistic Regression.

Selected classification threshold: 0.20.

#### Final Test Results

Both tuned models were evaluated on the test dataset using their previously selected validation thresholds.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Threshold | 0.20 | 0.20 |
| Accuracy | 0.7521 | 0.7250 |
| Precision | 0.4574 | 0.4319 |
| Recall | 0.8350 | 0.8932 |
| F1-score | 0.5911 | 0.5823 |
| True Negatives | 275 | 256 |
| False Positives | 102 | 121 |
| False Negatives | 17 | 11 |
| True Positives | 86 | 92 |
| Business Cost (INR) | 51000 | 49500 |

#### Business Cost Comparison

| Strategy | Test Business Cost (INR) |
|---|---:|
| No retention action | 123600 |
| Offer everyone | 113100 |
| Selected Logistic Regression model | 51000 |

Estimated cost savings compared with no action: INR 72,600.

Percentage cost reduction: 58.74%.

#### Final Model Acceptance Criteria

| Criterion | Required | Actual | Status |
|---|---:|---:|---|
| Business cost | At most 74160 | 51000 | PASS |
| Recall | At least 0.55 | 0.8350 | PASS |
| F1-score | At least 0.50 | 0.5911 | PASS |

Overall acceptance: PASS.

#### Final Model Selection Justification

Logistic Regression was selected because it achieved the lowest validation business cost of INR 56,400. A threshold of 0.20 was selected because missing a churner is four times more expensive than making an unnecessary retention offer. On the test dataset, the selected model identified 86 of the 103 actual churners and reduced estimated business cost by 58.74% compared with no action. Although Random Forest achieved a slightly lower test cost, the previously selected Logistic Regression model was retained to prevent test-set selection bias.

### Task 7: Model Interpretation, Saving and Scoring

#### Random Forest Feature Importance

| Feature | Importance |
|---|---:|
| support_calls_90d | 0.1931 |
| recency_days | 0.0845 |
| tenure_months | 0.0763 |
| hours_watched_per_week | 0.0736 |
| hd_hours_per_week | 0.0727 |

Support calls were the most important predictive feature in the tuned Random Forest model. Payment recency, subscriber tenure and viewing engagement also contributed substantially to prediction.

#### Logistic Regression Coefficient Interpretation

| Feature | Coefficient | Business Interpretation |
|---|---:|---|
| auto_renew_Yes | -1.3237 | Auto-renewal is associated with lower predicted churn risk. |
| support_calls_90d | 1.0747 | Frequent support calls are associated with higher predicted churn risk. |
| tenure_months | -0.5112 | Longer subscriber tenure is associated with lower predicted churn risk. |
| auto_renew_No | 0.2890 | Absence of auto-renewal contributes positively to predicted churn risk. |
| recency_days | 0.2727 | Longer periods since successful recharge are associated with higher predicted churn risk. |
| n_failed_6m | 0.2111 | Failed recharge activity is associated with higher predicted churn risk. |
| n_success_6m | -0.2183 | Successful recharge activity is associated with lower predicted churn risk. |

Coefficient signs describe associations in the fitted model, holding other model inputs fixed. They do not establish causation.

#### Model Persistence

The selected fitted Logistic Regression pipeline was saved using joblib.

File: `outputs/churn_model.joblib`

The saved model bundle includes:

- Fitted preprocessing and classification pipeline.
- Selected model name.
- Classification threshold of 0.20.
- Required input feature columns.

#### Test Scores

File: `outputs/test_scores.csv`

The file contains subscriber_id, churned, churn_probability and predicted_churn.

| Validation Check | Result |
|---|---:|
| Total rows | 480 |
| Total columns | 4 |
| Distinct subscriber IDs | 480 |
| Predicted churners | 188 |
| Predicted non-churners | 292 |
| Reloaded probability match | True |
| Reloaded prediction match | True |

The saved model was reloaded and verified to reproduce identical predictions and matching probabilities within numerical tolerance.

The order of model development was stratified data splitting, training-only preprocessing, model training, cross-validation and hyperparameter tuning, validation-based threshold and model selection, and final test evaluation. No test row was used for imputation, scaling, encoding, model training, hyperparameter tuning or threshold selection. The test dataset was reserved exclusively for final performance evaluation and model persistence verification.

### Part B Conclusion

A leakage-free churn prediction pipeline was successfully developed using engineered recharge features, training-only preprocessing, stratified data splitting, cross-validation and cost-based threshold optimisation.

Logistic Regression was selected with C=100 and a classification threshold of 0.20. The selected model achieved a test recall of 83.50%, F1-score of 0.5911 and an estimated business cost reduction of 58.74% compared with taking no action.

All three final model acceptance criteria were satisfied. The saved model and test scores will be reused in Parts C and D.

## Part C – Segments, Spend Model and Revenue at Risk

### Task 1 – K-Means Clustering

The clean subscriber dataset contained 2,400 subscribers. Three features were selected for clustering:

- tenure_months
- hours_watched_per_week
- monthly_recharge_inr

All three features contained zero missing values. StandardScaler was applied to obtain features with approximately zero mean and unit population standard deviation.

K-Means was evaluated for K values from 2 to 8 using random_state=42 and n_init=10.

| K | Inertia | Silhouette Score | Inertia Reduction (%) |
|---:|---:|---:|---:|
| 2 | 3728.2189 | 0.4199 | N/A |
| 3 | 2812.9584 | 0.3464 | 24.5495 |
| 4 | 2193.9332 | 0.3400 | 22.0062 |
| 5 | 1781.0921 | 0.3434 | 18.8174 |
| 6 | 1502.4758 | 0.3440 | 15.6430 |
| 7 | 1292.8304 | 0.3638 | 13.9533 |
| 8 | 1191.4169 | 0.3355 | 7.8443 |

Selected K: 3.

The elbow analysis shows diminishing inertia improvements as the number of clusters increases. K=3 provides a 24.55% reduction in inertia compared with K=2 and has the highest silhouette score among the permitted choices of K=3, 4 and 5. Three segments also provide simpler and more interpretable business retention strategies. Although K=2 has the highest overall silhouette score, it is outside the permitted selection range.

### Task 2 – Segment Profiling and Assignment

| Cluster | Segment | Size | Mean Tenure | Mean Weekly Hours | Mean Monthly Recharge (INR) | Churn Rate (%) |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Premium | 651 | 34.1874 | 31.7286 | 872.5975 | 11.0599 |
| 1 | Established Budget | 717 | 32.4156 | 13.3622 | 404.2371 | 16.0391 |
| 2 | At-Risk | 1032 | 8.1453 | 13.3974 | 464.7519 | 31.6860 |

Total segmented subscribers: 2,400.

**Business interpretation:**

- Premium: Highest average monthly recharge, high engagement and relatively low churn. Focus on loyalty and maintaining service quality.
- Established Budget: Long-standing subscribers with lower recharge amounts and moderate engagement. Focus on affordable plans and relevant engagement initiatives.
- At-Risk: Relatively new subscribers with the highest observed churn rate. Focus on proactive onboarding, support and retention interventions.

Premium was identified using the highest mean monthly recharge. At-Risk was identified using the highest observed churn rate. Churn labels were used only for descriptive segment profiling, not as clustering features.

#### Manual New Subscriber Assignment

New subscriber characteristics:

- Tenure: 4 months
- Weekly watching hours: 15
- Monthly recharge: INR 520

Standardisation formula:

z = (x - mean) / standard deviation

| Feature | Value | Scaler Mean | Scaler Standard Deviation | Standardised Value |
|---|---:|---:|---:|---:|
| Tenure | 4 | 22.460000 | 15.303351 | -1.206272 |
| Weekly hours | 15 | 18.359208 | 10.413543 | -0.322581 |
| Monthly recharge | 520 | 557.301250 | 261.045940 | -0.142892 |

Scaled cluster centroids:

| Cluster | Tenure | Weekly Hours | Monthly Recharge |
|---:|---:|---:|---:|
| 0 | 0.766329 | 1.283844 | 1.207819 |
| 1 | 0.650552 | -0.479856 | -0.586349 |
| 2 | -0.935393 | -0.476478 | -0.354533 |

Euclidean distance is calculated as the square root of the sum of squared differences between the standardised subscriber values and the corresponding cluster centroid.

For Cluster 2:

Distance = sqrt((-1.206272 + 0.935393)^2 + (-0.322581 + 0.476478)^2 + (-0.142892 + 0.354533)^2)

| Cluster | Euclidean Distance |
|---:|---:|
| 0 | 2.880308 |
| 1 | 1.915511 |
| 2 | 0.376632 |

Cluster 2 has the minimum Euclidean distance. Therefore, the new subscriber is assigned to the At-Risk segment.

The manual assignment was independently confirmed using K-Means predict(), which also returned Cluster 2.

Output: outputs/segments.csv

- Rows: 2,400
- Unique subscriber IDs: 2,400
- Columns: subscriber_id, cluster, segment
- Missing segment assignments: 0

### Task 3 – Collinearity, Ridge and Lasso

#### Correlation Analysis

Pearson correlations were calculated for weekly watching hours, HD hours, sports hours and channels watched.

The following five feature pairs had correlations greater than 0.90:

| Feature 1 | Feature 2 | Correlation |
|---|---|---:|
| hours_watched_per_week | hd_hours_per_week | 0.9788 |
| hours_watched_per_week | sports_hours_per_week | 0.9469 |
| hours_watched_per_week | channels_watched | 0.9378 |
| hd_hours_per_week | sports_hours_per_week | 0.9267 |
| hd_hours_per_week | channels_watched | 0.9208 |

These results indicate strong multicollinearity among viewing-related features. Correlated predictors contain overlapping information, making individual regression coefficients potentially unstable even when overall prediction accuracy is high.

#### Regression Dataset Preparation

Target: next_cycle_recharge_inr.

Only subscribers with an available next-cycle recharge value were used to train and evaluate the spend model.

- Available target rows: 1,886
- Training rows: 1,508
- Test rows: 378
- Test proportion: 20%
- Random state: 42
- Missing training features: 0

Regression features:

- tenure_months
- hours_watched_per_week
- hd_hours_per_week
- sports_hours_per_week
- channels_watched
- monthly_recharge_inr

The churn target, subscriber identifier and closure request information were excluded from regression predictors.

StandardScaler was included in each regression pipeline and fitted using training data only. During cross-validation, scaling was fitted separately inside each training fold.

#### Model Selection and Alpha Search

Linear Regression, Ridge Regression and Lasso Regression were compared.

Ridge and Lasso alpha values were evaluated using five-fold KFold cross-validation with shuffle=True, random_state=42 and R² scoring on regression training rows only.

| Alpha | Ridge Mean CV R² | Lasso Mean CV R² |
|---:|---:|---:|
| 0.01 | 0.994142 | 0.994143 |
| 0.10 | 0.994142 | 0.994145 |
| 1.00 | 0.994141 | 0.994141 |
| 10.00 | 0.994020 | 0.992922 |
| 100.00 | 0.986840 | 0.876132 |

Best Ridge alpha: 0.01.

Best Lasso alpha: 0.1.

Alpha selection used full-precision cross-validation results rather than the rounded values displayed in the table.

#### Regression Test Performance

| Model | Alpha | Test R² | MAE (INR) | RMSE (INR) |
|---|---:|---:|---:|---:|
| Linear Regression | 0 | 0.993014 | 20.112733 | 24.668033 |
| Ridge | 0.01 | 0.993014 | 20.112367 | 24.667596 |
| Lasso | 0.1 | 0.993040 | 20.072203 | 24.622212 |

All three models achieved approximately 0.993 test R², matching the reference performance.

Lasso achieved slightly lower test prediction errors, while Ridge was retained for the revenue-at-risk calculation as required by the assignment.

#### Regression Coefficients

The coefficients below correspond to standardised input features.

| Feature | Linear | Ridge | Lasso |
|---|---:|---:|---:|
| tenure_months | -0.009231 | -0.009319 | 0.000000 |
| hours_watched_per_week | -5.281189 | -5.268944 | 0.000000 |
| hd_hours_per_week | 33.848569 | 33.841149 | 30.965587 |
| sports_hours_per_week | 25.104870 | 25.103024 | 23.821201 |
| channels_watched | 1.063327 | 1.063129 | 0.020138 |
| monthly_recharge_inr | 269.894882 | 269.890846 | 269.589495 |

The best Lasso model, with alpha=0.1, removed tenure_months and hours_watched_per_week by assigning zero coefficients.

Weekly watching hours are highly correlated with HD and sports watching hours. These related predictors already contain much of the same information, so Lasso can remove redundant predictors while maintaining prediction accuracy. Tenure contributes little additional predictive information after accounting for the other features.

An additional training-only sensitivity experiment was conducted:

| Lasso Alpha | Zero Coefficient Features |
|---:|---|
| 0.1 | tenure_months, hours_watched_per_week |
| 1.0 | tenure_months, hours_watched_per_week, channels_watched |
| 10.0 | tenure_months, channels_watched |

At alpha=1.0, Lasso removed all three features listed in the assignment reference. However, alpha=0.1 was retained as the best Lasso model because it achieved the highest training cross-validation R².

### Task 3b – Coefficient Stability Analysis

Five subsamples were drawn without replacement from the regression training dataset. Each subsample contained 80% of the training rows, corresponding to 1,206 subscribers.

Linear Regression and Ridge Regression were fitted independently on each subsample using StandardScaler.

The coefficient of hours_watched_per_week was recorded.

| Random Seed | Sample Rows | Linear Coefficient | Ridge Coefficient |
|---:|---:|---:|---:|
| 42 | 1206 | -5.091902 | -5.077273 |
| 43 | 1206 | -6.622762 | -6.606964 |
| 44 | 1206 | -4.008740 | -3.994543 |
| 45 | 1206 | -4.131128 | -4.115941 |
| 46 | 1206 | -5.661482 | -5.646175 |

Population standard deviation was calculated using ddof=0.

| Model | Coefficient Population Standard Deviation |
|---|---:|
| Linear Regression | 0.976078 |
| Ridge (alpha=0.01) | 0.975651 |

The cross-validation-selected Ridge model demonstrated only marginally greater coefficient stability because its alpha value applies a very small regularisation penalty.

An additional Ridge sensitivity experiment was conducted using the same five subsamples:

| Ridge Alpha | Coefficient Population Standard Deviation |
|---:|---:|
| 0.01 | 0.975651 |
| 1.0 | 0.936871 |
| 10.0 | 0.754344 |
| 100.0 | 0.481587 |

Increasing Ridge regularisation reduced the observed coefficient variability in this experiment. However, excessive regularisation also reduced cross-validation prediction performance.

The exact stability values differ from the assignment reference because the implementation uses its own alpha selection, scaling and subsampling configuration. The reference values were not copied or forced.

Individual coefficients should be interpreted cautiously when predictors are strongly correlated. A model may achieve excellent prediction accuracy while individual feature coefficients remain sensitive to changes in training data.

### Task 4 – Revenue at Risk

The 480 Part B test subscribers were joined with the clean subscriber dataset using subscriber_id.

The cross-validation-selected Ridge model with alpha=0.01 was used to estimate each subscriber's next-cycle recharge amount.

Revenue at risk = churn probability x predicted next-cycle recharge.

Subscribers were ranked in descending order of revenue at risk, with subscriber_id used to break ties. The top 15 subscribers were retained. Actual churn labels were used only to evaluate the completed ranking.

#### Top 15 Retention Priorities

| Rank | Subscriber ID | Segment | Churn Probability | Predicted Recharge (INR) | Revenue at Risk (INR) | Actual Churn |
|---:|---|---|---:|---:|---:|---:|
| 1 | TP00909 | Premium | 0.9322 | 1139.7755 | 1062.5406 | 1 |
| 2 | TP02346 | Premium | 0.9607 | 1015.3609 | 975.5029 | 1 |
| 3 | TP00798 | Premium | 0.9590 | 976.2275 | 936.2263 | 1 |
| 4 | TP02228 | Premium | 0.7324 | 1196.7653 | 876.5531 | 1 |
| 5 | TP00453 | At-Risk | 0.7784 | 1039.7913 | 809.3232 | 1 |
| 6 | TP00986 | At-Risk | 0.8568 | 910.6247 | 780.2037 | 1 |
| 7 | TP02317 | Premium | 0.5933 | 1118.6444 | 663.6385 | 1 |
| 8 | TP01015 | Premium | 0.5411 | 1196.9412 | 647.6486 | 0 |
| 9 | TP00061 | At-Risk | 0.7421 | 867.7262 | 643.9754 | 1 |
| 10 | TP00834 | At-Risk | 0.8805 | 728.7500 | 641.6542 | 1 |
| 11 | TP00437 | At-Risk | 0.9062 | 703.2072 | 637.2612 | 1 |
| 12 | TP01620 | At-Risk | 0.6949 | 895.3869 | 622.2278 | 1 |
| 13 | TP01548 | Premium | 0.4649 | 1323.2853 | 615.1751 | 0 |
| 14 | TP00667 | At-Risk | 0.9452 | 584.7772 | 552.7235 | 0 |
| 15 | TP02113 | Premium | 0.8684 | 624.8880 | 542.6578 | 1 |

#### Acceptance Criteria

| Metric | Requirement | Actual Result | Status |
|---|---|---|---|
| Test subscribers scored | 480 | 480 | PASS |
| Priority subscribers | 15 | 15 | PASS |
| Actual churners in top 15 | At least 9 | 12 | PASS |

- Actual churner proportion in top 15: 80%.
- Total estimated revenue at risk: INR 11,007.31.
- Output: outputs/retention_priority.csv.
- Output shape: 15 rows and 7 columns.

This is a retrospective retention priority list using subscribers whose actual churn outcomes are already known.

The spend model was trained on subscribers with observed next-cycle recharge amounts, so its predictions estimate potential recharge conditional on continued service. Some Part B test subscribers may overlap with the regression training dataset; therefore, the combined revenue-at-risk ranking should not be interpreted as a fully independent prospective evaluation.

### Part C Conclusion

Part C successfully segmented all 2,400 subscribers into three interpretable business groups, demonstrated multicollinearity and regularisation effects, developed a next-cycle recharge prediction model and ranked the highest-value retention opportunities.

The final retention priority list contains 12 actual churners among the top 15 subscribers, exceeding the minimum requirement of nine. Both required output CSV files were generated successfully.

## Part D – Support Copilot: Prompts, Validation, Retrieval and Retention Briefs

### Task 1 – Reliable LLM Client

A reusable `call_llm()` function uses the supplied deterministic mock by default and the model name `openai/gpt-4o-mini`. The request includes Authorization and Content-Type headers, model, messages, temperature and maximum tokens. The function returns text only on HTTP 200, retries HTTP 429 only (up to three retries, with delays of 0.05, 0.10 and 0.20 seconds), raises immediate errors on HTTP 400, 401 and 404, and prints a warning when `finish_reason` is `length`.

Setting `LLM_MODE=live` selects the optional real endpoint using `requests` and an `OPENROUTER_API_KEY` environment variable. No real API key is embedded in the implementation. All reported experiments used mock mode; live mode was not tested.

#### Client Demonstrations

| Demonstration | Observed Result |
|---|---|
| Missing authorization header | HTTP 401 Unauthorized; 1 request |
| Incorrect endpoint URL | HTTP 404 Not Found; 1 request |
| max_tokens=3 | finish_reason=length; response: I am |
| Memory without history | I do not know your name. |
| Memory with history | Your name is Priya. |
| Invalid payload | HTTP 400 Bad Request; 1 request |
| Rate-limit test: successful requests | 30 |
| Rate-limited responses | 3 |
| Recovered rate limits | 3 |
| Total requests in rate-limit test | 33 |

The mock and client statistics were reset before each independent demonstration. The memory test shows that conversation history must be included in the messages payload; the mock does not retain conversational memory between independent requests.

### Task 2 – Ticket Classification and Prompt Engineering

The dataset contains 150 tickets, of which 146 are readable and four are unreadable. Classification was evaluated on the 146 readable tickets only. The four permitted labels are `billing`, `signal`, `plan_change` and `cancellation`.

LangChain ChatPromptTemplate and StrOutputParser were used to compare three system prompts:

- Weak: `TICKET CLASSIFIER` followed by the instruction to classify the customer support ticket.
- Strong zero-shot: a classifier role, the task, the four allowed labels, and the instruction to reply with only the label.
- Few-shot: the strong prompt plus all 13 supplied labelled examples from `data/raw/few_shot_examples.csv`, formatted as Ticket and Label pairs.

#### Classification Results

| Prompt | Valid Labels | Correct | Accuracy | Recovered Rate Limits | Total Requests |
|---|---:|---:|---:|---:|---:|
| Weak | 0/146 | N/A | N/A | 18 | 164 |
| Zero-shot | 146/146 | 123 | 84.25% | 18 | 164 |
| Few-shot | 146/146 | 142 | 97.26% | 18 | 164 |

The weak prompt returned explanatory sentences rather than standalone labels. Few-shot prompting improved accuracy by 13.01 percentage points over zero-shot prompting. The reference classification counts were reproduced exactly.

#### Few-Shot Error Analysis

| Ticket | Actual Category | Predicted Category | Explanation |
|---|---|---|---|
| T0041 | plan_change | billing | Previous recharge mentioned alongside the requested plan change |
| T0094 | cancellation | signal | Cancellation requested because of a picture-freezing issue |
| T0110 | signal | cancellation | Negated cancellation alongside signal loss |
| T0136 | signal | cancellation | Negated cancellation alongside signal loss |

Proposed fix: Add instructions and labelled examples that distinguish the primary requested action from background topics and negated intentions. Route genuinely ambiguous multi-intent tickets to clarification or human review.

Chain-of-thought prompting may justify its extra token and processing cost for complex tickets with conflicting intents, negation or multiple dependent decisions. For routine single-intent tickets, direct few-shot classification is preferable because it is simpler and less expensive.

Output: `outputs/ticket_classification.csv` (146 rows, seven columns).

### Task 3 – Validated Structured Extraction

The Pydantic `TicketRecord` model contains four fields:

- subscriber_id: string or null when not mentioned in the ticket.
- category: billing, signal, plan_change, cancellation or other.
- urgency: integer between 1 and 5 inclusive.
- wants_refund: Boolean.

LangChain PydanticOutputParser and JSON syntax checking were used for validation. The original ticket was preserved in conversation history, and invalid responses were retried up to twice using a `VALIDATION ERROR:` message. Records that still failed were marked `manual_review` rather than crashing the extraction run.

#### Validation Demonstrations

| Input | Result | Field | Error Type |
|---|---|---|---|
| urgency="3" | Converted to integer 3 | urgency | None |
| urgency=9 | Rejected | urgency | less_than_equal |
| category="refund" | Rejected | category | literal_error |

#### Extraction Results

| Metric | Result |
|---|---:|
| Total tickets | 150 |
| Valid on first attempt | 118 |
| Valid after one retry | 28 |
| Valid after two retries | 0 |
| First-attempt failures | 32 |
| Manual review | 4 |
| Total validated records | 146 |
| Final validation success rate | 97.33% |
| Rate limits recovered | 23 |
| Successful API requests | 186 |
| Total API requests | 209 |

The manual-review IDs were T0018, T0059, T0104 and T0141, corresponding to the four unreadable tickets. All extraction reference counts matched exactly. The run completed without crashing.

Example validated record:

```json
{"ticket_id":"T0001","status":"valid","attempts":1,"record":{"subscriber_id":"TP02169","category":"cancellation","urgency":5,"wants_refund":false},"error":null}
```

Output: `outputs/ticket_extractions.jsonl` (150 records, including processing status, attempt count, nested extraction and errors where applicable).

### Task 4 – Retrieval-Augmented Policy Assistant

The five supplied policy files were split into fixed-length character chunks of size 400 with an overlap of 60. ChromaDB was configured as an in-memory collection with cosine distance using the built-in ONNXMiniLM_L6_V2 embedding function, which runs all-MiniLM-L6-v2 without PyTorch. Cosine similarity was calculated as one minus cosine distance.

#### Policy Chunk Distribution

| Policy File | Characters | Chunks |
|---|---:|---:|
| cancellation_policy.txt | 663 | 2 |
| plan_change_policy.txt | 751 | 3 |
| recharge_and_refund_policy.txt | 970 | 3 |
| retention_offers_policy.txt | 850 | 3 |
| technical_support_policy.txt | 717 | 2 |
| Total | 3951 | 13 |

#### Retrieval Evaluation

The evaluation contains 16 questions: 12 answerable and four unanswerable. Three chunks were retrieved for each question.

| Question Topic | Top-1 Similarity | Expected Fact |
|---|---:|---|
| Failed recharge refund | 0.6366 | 5 working days |
| Cash recharge refund | 0.5745 | 10 working days |
| Wrong subscriber ID | 0.4385 | 24 hours |
| Automatic payment failure | 0.4531 | twice |
| Downgrade timing | 0.4919 | next billing cycle |
| Add-on pack limit | 0.4072 | maximum of 3 |
| HD box cost | 0.6169 | INR 250 |
| Long-term subscriber discount | 0.6119 | 15 percent |
| Consecutive retention offers | 0.4822 | 180 days |
| Picture freezing | 0.3340 | 2 hours |
| Premium engineer visit | 0.5398 | 24 hours |
| Set top box non-return | 0.5757 | INR 1,000 |
| Cricket final | 0.069392 | Unanswerable |
| Paneer recipe | -0.046615 | Unanswerable |
| Student discount | 0.295445 | Unanswerable |
| International roaming | 0.303702 | Unanswerable |
| Retrieval Metric | Result |
|---|---:|
| Correct policy file in top 3 | 12/12 |
| Correct fact in top 3 | 12/12 |
| Minimum answerable similarity | 0.333993 |
| Maximum answerable similarity | 0.636555 |
| Maximum unanswerable similarity | 0.303702 |
| Similarity margin | 0.030291 |
| Selected rejection threshold | 0.318848 |

The rejection threshold was calculated as the midpoint between the minimum answerable and maximum unanswerable similarities. Questions below the threshold returned the following exact sentence without an LLM request:

> I don't have enough information to answer that.

#### Grounded and Ungrounded Answer Evaluation

The grounded system prompt instructed the model to answer using only retrieved context. The user prompt supplied the three policy chunks with their source filenames and the question. The ungrounded comparison used a basic instruction without retrieved policy context.

| Metric | Result |
|---|---:|
| Questions sent to grounded model | 12 |
| Questions rejected before model call | 4 |
| Correct answerable responses | 12/12 |
| Correct fallback responses | 4/4 |
| Grounded rate limits recovered | 1 |
| Grounded total API requests | 13 |
| Overall grounded correct responses | 16/16 |
| Overall ungrounded correct responses | 0/16 |

For the failed recharge question, the grounded response correctly stated that the amount is returned to the original payment method within five working days. The ungrounded mock instead invented a three-working-day processing time and an INR 500 fee. All four unanswerable questions received the exact fallback without an LLM call.

The observed 100% grounded evaluation accuracy is specific to these 16 synthetic questions and the deterministic mock. It does not establish real-world accuracy.

#### Keyword Retrieval Baseline

The keyword baseline ranks chunks by the number of shared unique lowercase alphabetic words after stopword removal. Ties preserve the original chunk ordering.

| Retrieval Method | Correct Files in Top 3 | Correct Facts in Top 3 |
|---|---:|---:|
| Keyword overlap | 10/12 | 6/12 |
| Semantic embeddings | 12/12 | 12/12 |

The supplied reference reports a keyword baseline of 9/12. Our explicitly stated keyword method produced 10/12 file hits and 6/12 fact hits. These observed values are retained rather than adjusted to match the reference. Semantic retrieval performed better on this paraphrased evaluation set.

#### Chunk Size Comparison

| Chunk Size | Overlap | Chunks | Correct Files in Top 3 | Correct Facts in Top 3 |
|---:|---:|---:|---:|---:|
| 400 | 60 | 13 | 12/12 | 12/12 |
| 200 | 30 | 25 | 12/12 | 11/12 |

The smaller chunks failed to retrieve the expected fact "twice" for the question about automatic payment failures. The 400-character configuration was retained because it retrieved all expected facts with fewer chunks.

Output: `outputs/rag_eval.csv` (16 rows, 18 columns).

### Task 5 – Personalised Retention Briefs

The 15 priority subscribers from Part C were loaded from `retention_priority.csv`. The saved Logistic Regression pipeline was reloaded from `churn_model.joblib`, and the reusable Part B `build_features()` function rebuilt its inputs. All 15 recalculated probabilities matched the saved values exactly, with a maximum absolute difference of 0.0.

Subscriber tenure and failed recharges between 1 October 2025 and 31 March 2026 were retrieved using parameterised SQLite queries. The SQL failed recharge counts matched the rebuilt Part B feature counts.

#### Risk Bands and Offer Rules

| Risk Band | Churn Probability |
|---|---|
| High | >= 0.40 |
| Medium | >= 0.20 and < 0.40 |
| Low | < 0.20 |
| Condition | Recommended Offer |
|---|---|
| High and at least 3 failed recharges | Auto-renew setup call and 7-day grace extension |
| High, otherwise tenure at least 12 months | 15% loyalty discount on next three recharges |
| High, otherwise | Free add-on pack for 2 months |
| Medium or Low | No retention offer |

The failed-recharge rule takes precedence over the tenure rule. All 15 priority subscribers were High risk. Risk bands are separate from K-Means segment labels and the Part B classification threshold.

For each subscriber, three policy chunks were retrieved using a retention-specific semantic query containing risk band, tenure and failed recharge count. The model received these facts and the retrieved policy context, and returned a JSON object validated against `RetentionBrief` (subscriber_id, risk_band, recommended_action and policy_source). Independent checks confirmed subscriber identity, risk band, policy provenance and exact offer-rule consistency.

#### Validated Retention Recommendations

| Subscriber ID | Risk | Tenure Months | Failed Recharges | Offer |
|---|---|---:|---:|---|
| TP00909 | High | 27 | 5 | Auto-renew and grace extension |
| TP02346 | High | 52 | 4 | Auto-renew and grace extension |
| TP00798 | High | 13 | 3 | Auto-renew and grace extension |
| TP02228 | High | 22 | 1 | Loyalty discount |
| TP00453 | High | 6 | 1 | Free add-on pack |
| TP00986 | High | 0 | 0 | Free add-on pack |
| TP02317 | High | 34 | 2 | Loyalty discount |
| TP01015 | High | 16 | 2 | Loyalty discount |
| TP00061 | High | 0 | 0 | Free add-on pack |
| TP00834 | High | 10 | 2 | Free add-on pack |
| TP00437 | High | 1 | 0 | Free add-on pack |
| TP01620 | High | 5 | 1 | Free add-on pack |
| TP01548 | High | 34 | 2 | Loyalty discount |
| TP00667 | High | 7 | 1 | Free add-on pack |
| TP02113 | High | 50 | 3 | Auto-renew and grace extension |

All 15 briefs passed validation and cited `retention_offers_policy.txt` from the retrieved context.

#### Offer Distribution

| Offer | Subscribers |
|---|---:|
| Free add-on pack for two months | 7 |
| Auto-renew setup call and seven-day grace extension | 4 |
| 15% loyalty discount on the next three recharges | 4 |
| No retention offer | 0 |
| Total | 15 |

#### Final Verification

| Metric | Result |
|---|---|
| Priority subscribers | 15 |
| Saved model | Logistic Regression |
| Saved classification threshold | 0.20 |
| Saved probability match | PASS |
| Maximum probability difference | 0.0 |
| SQL feature consistency | PASS |
| Validated briefs | 15/15 |
| Offer rule consistency | PASS |
| Rate limits recovered | 1 |
| Total API requests | 16 |

Output: `outputs/retention_briefs.jsonl` (15 validated briefs with subscriber facts, risk probabilities, recommended actions, policy sources and validation status).

### Part D Conclusion

The Support Copilot integrates reliable model communication, prompt engineering, validated structured extraction, semantic retrieval, grounded policy answers and personalised retention recommendations. All four required outputs were reported as successfully generated in the completed Part D run:

| Output | Records | Status |
|---|---:|---|
| outputs/ticket_classification.csv | 146 | PASS |
| outputs/ticket_extractions.jsonl | 150 | PASS |
| outputs/rag_eval.csv | 16 | PASS |
| outputs/retention_briefs.jsonl | 15 | PASS |

The implementation reproduces the main deterministic checkpoints and connects the preceding analytics and machine learning stages to policy-supported customer retention decisions.

## Limitations and Next Steps

### Limitations

1. **Synthetic data:** Subscriber, recharge and ticket data is artificially generated and may not capture real customer behaviour.
2. **Single observation window:** The project uses one six-month observation period and one churn month. Seasonal and future-period performance is not established.
3. **Deterministic mock:** The language-model results reflect a fixed offline mock rather than a real generative model; live-mode behaviour is untested.
4. **Retrospective priority list:** The top 15 subscribers come from a test dataset with known outcomes. The ranking is a retrospective demonstration, not a prospective intervention experiment.
5. **Thin retrieval margin:** The answerable/unanswerable similarity separation is only 0.030291. Unseen questions may be accepted or rejected incorrectly.
6. **Conditional spend predictions:** The regression model is trained on observed next-cycle recharge targets. Its estimates represent potential spending conditional on continued service, not guaranteed revenue.
7. **Regression and churn split overlap:** Some churn test subscribers may overlap with regression training rows because the models use separate splits. The combined ranking is not a fully independent prospective evaluation.
8. **Small retrieval evaluation:** Only 16 questions were used, and the rejection threshold was selected on those same questions. Independent calibration and evaluation are required.
9. **Multi-intent classification:** Four few-shot errors remain because of competing or negated intents. Human review and better intent recognition are needed for complex tickets.
10. **Offer effectiveness and eligibility:** The briefs follow the prescribed assignment rules, but actual offer history, customer acceptance, retention improvement and realised financial benefits are not established.

### Next Steps

- Validate the models on appropriately anonymised real data across multiple observation periods.
- Use temporal validation, probability calibration and drift monitoring.
- Measure the effectiveness and cost of retention offers through controlled experiments.
- Improve multi-intent classification and human escalation workflows.
- Evaluate a real language model with independent accuracy, latency, safety and cost measurements.
- Expand policy questions and calibrate the rejection threshold on separate validation data.
- Add production monitoring, eligibility checks, access controls, credential management and audit logging.

### Overall Conclusion

The Tata Play Subscriber Retention and Support Copilot combines data cleaning, SQL analytics, cost-sensitive churn prediction, customer segmentation, recharge estimation, revenue-at-risk prioritisation and policy-grounded language-model workflows. It demonstrates an integrated approach to proactive retention and customer support while documenting observed results and their limitations.
