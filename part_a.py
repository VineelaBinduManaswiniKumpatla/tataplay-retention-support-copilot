import pandas as pd

subscribers = pd.read_csv("data/raw/subscribers.csv")
recharges = pd.read_csv("data/raw/recharges.csv")
plans = pd.read_csv("data/raw/plans.csv")

print("Subscribers Shape:", subscribers.shape)
print("Recharges Shape:", recharges.shape)
print("Plans Shape:", plans.shape)

# Check column names
print("\nSubscriber Columns:")
print(subscribers.columns.tolist())

print("\nRecharge Columns:")
print(recharges.columns.tolist())

# Check data types
print("\nSubscriber Data Types:")
print(subscribers.dtypes)

print("\nRecharge Data Types:")
print(recharges.dtypes)

# Subscriber missing values
print("\nSubscriber Missing Values:")

print(subscribers.isnull().sum())

print("\nSubscriber Missing Values Percentage:")

print((subscribers.isnull().sum() / len(subscribers) * 100).round(2))


# Recharge missing values
print("\nRecharge Missing Values:")

print(recharges.isnull().sum())

print("\nRecharge Missing Values Percentage:")

print((recharges.isnull().sum() / len(recharges) * 100).round(2))

# Check duplicate records
print("\nSubscriber Duplicate Rows:")
print(subscribers.duplicated().sum())

print("\nRecharge Duplicate Rows:")
print(recharges.duplicated().sum())


# Check distinct IDs
print("\nDistinct Subscriber IDs:")
print(subscribers["subscriber_id"].nunique())

print("\nDistinct Recharge IDs:")
print(recharges["recharge_id"].nunique())

# Check invalid ages
invalid_ages = subscribers[
    (subscribers["age"] < 10) |
    (subscribers["age"] > 100)
]

print("\nInvalid Ages:")
print(len(invalid_ages))


# Check city spellings
print("\nNumber of City Spellings:")
print(subscribers["city"].nunique())

print("\nCity Spellings:")
print(subscribers["city"].unique())


# Check auto-renew spellings
print("\nNumber of Auto-Renew Spellings:")
print(subscribers["auto_renew"].nunique())

print("\nAuto-Renew Spellings:")
print(subscribers["auto_renew"].unique())


# Check non-numeric recharge amounts
invalid_amounts = pd.to_numeric(
    recharges["amount_inr"], errors="coerce"
).isna().sum()

print("\nNon-Numeric Recharge Amounts:")
print(invalid_amounts)


# Check recharge status spellings
print("\nNumber of Status Spellings:")
print(recharges["status"].nunique())

print("\nStatus Spellings:")
print(recharges["status"].unique())


# Check unknown subscribers
unknown_subscribers = recharges[
    ~recharges["subscriber_id"].isin(
        subscribers["subscriber_id"]
    )
]

print("\nUnknown Subscriber Recharge Rows:")
print(len(unknown_subscribers))

# ==========================================
# Task 3: Clean Subscribers
# ==========================================

print("\n--- Subscriber Data Cleaning ---")

# Remove exact duplicate rows
clean_subscribers = subscribers.drop_duplicates().copy()

print("\nRows Before Removing Duplicates:")
print(len(subscribers))

print("\nRows After Removing Duplicates:")
print(len(clean_subscribers))

print("\nNumber of Duplicate Rows Removed:")
print(len(subscribers) - len(clean_subscribers))

# Standardise city names

city_before = clean_subscribers["city"].copy()

city_mapping = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "madras": "Chennai",
    "chennai": "Chennai",
    "calcutta": "Kolkata",
    "kolkata": "Kolkata",
    "new delhi": "Delhi",
    "delhi": "Delhi",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad",
    "pune": "Pune"
}

clean_subscribers["city"] = (
    clean_subscribers["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

print("\nCity Names Standardised:")
print((city_before != clean_subscribers["city"]).sum())

print("\nNumber of Cities After Cleaning:")
print(clean_subscribers["city"].nunique())

print("\nCity Distribution:")
print(clean_subscribers["city"].value_counts())

print("\nMissing Cities After Cleaning:")
print(clean_subscribers["city"].isna().sum())

# Standardise auto-renew values

auto_renew_before = clean_subscribers["auto_renew"].copy()

auto_renew_mapping = {
    "yes": "Yes",
    "y": "Yes",
    "no": "No",
    "n": "No"
}

clean_subscribers["auto_renew"] = (
    clean_subscribers["auto_renew"]
    .str.strip()
    .str.lower()
    .map(auto_renew_mapping)
)

print("\nAuto-Renew Values Standardised:")
print((auto_renew_before != clean_subscribers["auto_renew"]).sum())

print("\nAuto-Renew Distribution:")
print(clean_subscribers["auto_renew"].value_counts())

print("\nMissing Auto-Renew Values:")
print(clean_subscribers["auto_renew"].isna().sum())

# Handle invalid ages

invalid_age_mask = (
    (clean_subscribers["age"] < 10) |
    (clean_subscribers["age"] > 100)
)

print("\nMissing Ages Before Cleaning:")
print(clean_subscribers["age"].isna().sum())

print("\nInvalid Ages Identified:")
print(invalid_age_mask.sum())

# Convert invalid ages into missing values
clean_subscribers.loc[invalid_age_mask, "age"] = float("nan")

print("\nMissing Ages After Cleaning:")
print(clean_subscribers["age"].isna().sum())

print("\nRemaining Invalid Ages:")
print(
    (
        (clean_subscribers["age"] < 10) |
        (clean_subscribers["age"] > 100)
    ).sum()
)

print("\nTotal Subscriber Rows:")
print(len(clean_subscribers))

# Final subscriber validation

print("\n--- Final Subscriber Validation ---")

print("\nClean Subscriber Shape:")
print(clean_subscribers.shape)

print("\nRemaining Duplicate Rows:")
print(clean_subscribers.duplicated().sum())

print("\nDistinct Subscriber IDs:")
print(clean_subscribers["subscriber_id"].nunique())

print("\nChurn Distribution:")
print(clean_subscribers["churned"].value_counts())

print("\nTotal Churned Subscribers:")
print(clean_subscribers["churned"].sum())

print("\nChurn Percentage:")
print(round(clean_subscribers["churned"].mean() * 100, 2))

print("\nMissing Values After Cleaning:")
print(clean_subscribers.isna().sum())

print("\nCity Names Standardised:")
print((city_before != clean_subscribers["city"]).sum())

# ==========================================
# Task 4: Clean Recharges
# ==========================================

print("\n--- Recharge Data Cleaning ---")

# Remove exact duplicate rows
clean_recharges = recharges.drop_duplicates().copy()

print("\nRows Before Removing Duplicates:")
print(len(recharges))

print("\nRows After Removing Duplicates:")
print(len(clean_recharges))

print("\nDuplicate Recharge Rows Removed:")
print(len(recharges) - len(clean_recharges))

# Remove recharges belonging to unknown subscribers

before_removal = len(clean_recharges)

clean_recharges = clean_recharges[
    clean_recharges["subscriber_id"].isin(
        clean_subscribers["subscriber_id"]
    )
].copy()

print("\nUnknown Subscriber Recharge Rows Removed:")
print(before_removal - len(clean_recharges))

print("\nRecharge Rows After Cleaning:")
print(len(clean_recharges))

# Standardise recharge status

status_before = clean_recharges["status"].copy()

clean_recharges["status"] = (
    clean_recharges["status"]
    .str.strip()
    .str.lower()
)

print("\nRecharge Status Values Standardised:")
print((status_before != clean_recharges["status"]).sum())

print("\nRecharge Status Distribution:")
print(clean_recharges["status"].value_counts())

print("\nDistinct Recharge Statuses:")
print(clean_recharges["status"].nunique())

# Convert recharge amounts to numeric values

clean_recharges["amount_inr"] = pd.to_numeric(
    clean_recharges["amount_inr"],
    errors="coerce"
)

# Identify invalid recharge amounts
invalid_amount_mask = clean_recharges["amount_inr"].isna()

print("\nInvalid Recharge Amounts Before Rebuilding:")
print(invalid_amount_mask.sum())

# Create subscriber-to-monthly-recharge mapping
monthly_recharge_mapping = clean_subscribers.set_index(
    "subscriber_id"
)["monthly_recharge_inr"]

# Rebuild invalid amounts using subscriber monthly recharge
clean_recharges.loc[invalid_amount_mask, "amount_inr"] = (
    clean_recharges.loc[invalid_amount_mask, "subscriber_id"]
    .map(monthly_recharge_mapping)
)

print("\nRecharge Amounts Rebuilt:")
print(invalid_amount_mask.sum())

print("\nRemaining Invalid Recharge Amounts:")
print(clean_recharges["amount_inr"].isna().sum())

print("\nRecharge Amount Data Type:")
print(clean_recharges["amount_inr"].dtype)

# Convert recharge dates into datetime format

clean_recharges["recharge_date"] = pd.to_datetime(
    clean_recharges["recharge_date"],
    format="%Y-%m-%d",
    errors="coerce"
)

print("\nRecharge Date Data Type:")
print(clean_recharges["recharge_date"].dtype)

print("\nInvalid Recharge Dates:")
print(clean_recharges["recharge_date"].isna().sum())

print("\nEarliest Recharge Date:")
print(clean_recharges["recharge_date"].min())

print("\nLatest Recharge Date:")
print(clean_recharges["recharge_date"].max())

# Final recharge validation

print("\n--- Final Recharge Validation ---")

print("\nClean Recharge Shape:")
print(clean_recharges.shape)

print("\nRemaining Duplicate Recharge Rows:")
print(clean_recharges.duplicated().sum())

print("\nDistinct Recharge IDs:")
print(clean_recharges["recharge_id"].nunique())

print("\nMissing Values After Recharge Cleaning:")
print(clean_recharges.isna().sum())

# Calculate total successful recharge revenue

successful_recharges = clean_recharges[
    clean_recharges["status"] == "success"
]

total_successful_revenue = successful_recharges[
    "amount_inr"
].sum()

print("\nTotal Successful Recharge Revenue (INR):")
print(total_successful_revenue)

# Save cleaned datasets

import os

# Create clean data folder
os.makedirs("data/clean", exist_ok=True)

# Save cleaned subscriber data
clean_subscribers.to_csv(
    "data/clean/subscribers.csv",
    index=False
)

# Save cleaned recharge data
clean_recharges.to_csv(
    "data/clean/recharges.csv",
    index=False,
    date_format="%Y-%m-%d"
)

# Save plans data
plans.to_csv(
    "data/clean/plans.csv",
    index=False
)

print("\nAll three clean datasets saved successfully.")

# ==========================================
# Task 5: Store and Query
# ==========================================

import sqlite3

print("\n--- SQLite Database Creation ---")

# Create and connect to SQLite database
conn = sqlite3.connect("data/tataplay.db")

# Store cleaned subscribers
clean_subscribers.to_sql(
    "subscribers",
    conn,
    if_exists="replace",
    index=False
)

# Store cleaned recharges
clean_recharges.to_sql(
    "recharges",
    conn,
    if_exists="replace",
    index=False
)

# Store plans
plans.to_sql(
    "plans",
    conn,
    if_exists="replace",
    index=False
)

conn.commit()

print("\nDatabase created successfully.")

# Verify database tables
tables = pd.read_sql_query(
    "SELECT name FROM sqlite_master WHERE type='table'",
    conn
)

print("\nDatabase Tables:")
print(tables)

# Verify row counts
for table in ["subscribers", "recharges", "plans"]:
    result = pd.read_sql_query(
        f"SELECT COUNT(*) AS total_rows FROM {table}",
        conn
    )

    print(f"\n{table} row count:")
    print(result["total_rows"].iloc[0])

# Close database connection
conn.close()

# ==========================================
# Q1: Revenue by Plan
# ==========================================

conn = sqlite3.connect("data/tataplay.db")

# Read SQL query from the file
with open("sql/queries.sql", "r", encoding="utf-8") as file:
    queries = file.read().split(";")

q1 = queries[0]

# Execute SQL query
q1_result = pd.read_sql_query(q1, conn)

print("\n--- Q1: Revenue by Plan ---")
print(q1_result.to_string(index=False))

conn.close()


# Verify Premium plan using Pandas

premium_check = (
    clean_recharges[
        clean_recharges["status"] == "success"
    ]
    .merge(
        clean_subscribers[
            ["subscriber_id", "plan_id"]
        ],
        on="subscriber_id"
    )
    .merge(
        plans[["plan_id", "plan_name"]],
        on="plan_id"
    )
)

premium_check = premium_check[
    premium_check["plan_name"] == "Premium"
]

print("\nPremium Plan - Pandas Verification:")

print("Total Revenue:",
      premium_check["amount_inr"].sum())

print("Average Recharge:",
      round(premium_check["amount_inr"].mean(), 2))

print("Distinct Subscribers:",
      premium_check["subscriber_id"].nunique())

# ==========================================
# Q2: Subscribers With No Successful Recharge
# ==========================================

conn = sqlite3.connect("data/tataplay.db")

# Read the second SQL query
with open("sql/queries.sql", "r", encoding="utf-8") as file:
    queries = file.read().split(";")

q2 = queries[1]

# Execute SQL query
q2_result = pd.read_sql_query(q2, conn)

print("\n--- Q2: Subscribers With No Successful Recharge ---")

print(q2_result.to_string(index=False))

print("\nTotal Subscribers With No Successful Recharge:")
print(len(q2_result))

print("\nSubscribers With Zero Tenure:")
print((q2_result["tenure_months"] == 0).sum())

conn.close()

# ==========================================
# Q3: Subscriber Ranking Within Each City
# ==========================================

conn = sqlite3.connect("data/tataplay.db")

with open("sql/queries.sql", "r", encoding="utf-8") as file:
    queries = file.read().split(";")

q3 = queries[2]

q3_result = pd.read_sql_query(q3, conn)

print("\n--- Q3: Subscriber Ranking Within Each City ---")

print("\nSample Ranking Results:")
print(q3_result.head(15).to_string(index=False))

# Identify subscribers ranked first
rank_one = q3_result[
    q3_result["revenue_rank"] == 1
]

print("\nRank-1 Subscriber Counts by City:")
print(rank_one.groupby("city").size())

conn.close()

# ==========================================
# Q4: Running Total of Successful Recharges
# ==========================================

conn = sqlite3.connect("data/tataplay.db")

with open("sql/queries.sql", "r", encoding="utf-8") as file:
    queries = file.read().split(";")

q4 = queries[3]

q4_result = pd.read_sql_query(q4, conn)

print("\n--- Q4: Running Total of Successful Recharges ---")

print(q4_result.to_string(index=False))

print("\nTotal Successful Recharge Records:")
print(len(q4_result))

print("\nFinal Running Total (INR):")
print(q4_result["running_total"].iloc[-1])

conn.close()