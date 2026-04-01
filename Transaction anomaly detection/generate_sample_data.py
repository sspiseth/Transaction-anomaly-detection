import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random, os

random.seed(42)
np.random.seed(42)

ACCOUNTS = [f"ACC{str(i).zfill(4)}" for i in range(1, 201)]  # 200 accounts
CHANNELS  = ["ATM", "ONLINE", "BRANCH", "MOBILE"]
TYPES     = ["DEBIT", "CREDIT"]
MERCHANTS = ["GROCERY", "UTILITY", "TRANSFER", "RETAIL", "RESTAURANT"]
COUNTRIES = ["KH"] * 18 + ["TH", "SG"]  # 90% domestic

# Each account has its own "normal" spending profile
account_profiles = {
    acc: {
        "mean": random.uniform(50, 800),
        "std": random.uniform(20, 200),
        "status": "Dormant" if random.random() < 0.08 else "Active"
    }
    for acc in ACCOUNTS
}

def random_datetime(days_back=90):
    base = datetime.today() - timedelta(days=random.randint(0, days_back))
    # Business hours weighted: 70% between 8am-8pm
    if random.random() < 0.70:
        hour = random.randint(8, 20)
    else:
        hour = random.choice(list(range(0, 8)) + list(range(21, 24)))
    return base.replace(hour=hour, minute=random.randint(0, 59))

rows = []

# --- Normal transactions (4,850 rows) ---
for i in range(4850):
    acc = random.choice(ACCOUNTS)
    profile = account_profiles[acc]
    amount = max(1, np.random.normal(profile["mean"], profile["std"]))
    dt = random_datetime()
    rows.append({
        "transaction_id":   f"TXN{str(i).zfill(6)}",
        "account_id":       acc,
        "transaction_date": dt.strftime("%Y-%m-%d"),
        "transaction_time": dt.strftime("%H:%M:%S"),
        "amount":           round(amount, 2),
        "transaction_type": random.choice(TYPES),
        "channel":          random.choice(CHANNELS),
        "country_code":     random.choice(COUNTRIES),
        "merchant_category":random.choice(MERCHANTS),
        "status":           profile["status"],
        "is_seeded_anomaly": False  # ground truth label
    })

# --- Seeded anomalies (150 rows) ---
anomaly_types = [
    # (description, overrides dict)
    ("large_txn",      {"amount": random.uniform(60000, 200000)}),
    ("round_number",   {"amount": random.choice([10000, 20000, 50000])}),
    ("off_hours",      {"transaction_time": "02:30:00", "amount": random.uniform(500, 5000)}),
    ("foreign_txn",    {"country_code": "US", "amount": random.uniform(1000, 8000)}),
    ("dormant_active", {"status": "Dormant", "amount": random.uniform(200, 3000)}),
]

for j in range(150):
    acc = random.choice(ACCOUNTS)
    profile = account_profiles[acc]
    atype, overrides = random.choice(anomaly_types)
    dt = random_datetime()
    row = {
        "transaction_id":    f"TXN{str(5000+j).zfill(6)}",
        "account_id":        acc,
        "transaction_date":  dt.strftime("%Y-%m-%d"),
        "transaction_time":  dt.strftime("%H:%M:%S"),
        "amount":            round(np.random.normal(profile["mean"], profile["std"]), 2),
        "transaction_type":  random.choice(TYPES),
        "channel":           random.choice(CHANNELS),
        "country_code":      "KH",
        "merchant_category": random.choice(MERCHANTS),
        "status":            profile["status"],
        "is_seeded_anomaly":  True
    }
    row.update(overrides)
    rows.append(row)

df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
os.makedirs("data", exist_ok=True)
df.to_csv("data/transactions.csv", index=False)
print(f"Generated {len(df):,} rows → data/transactions.csv")
print(f"Anomalies seeded: {df['is_seeded_anomaly'].sum()}")