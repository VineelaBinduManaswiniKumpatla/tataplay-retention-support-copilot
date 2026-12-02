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