import pandas as pd
import numpy as np

def load_transactions(filepath: str = "data/transactions.csv") -> pd.DataFrame:
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df):,} rows from {filepath}")

    # --- Fix data types ---
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["amount"]           = pd.to_numeric(df["amount"], errors="coerce")
    df["account_id"]       = df["account_id"].astype(str).str.strip()
    df["status"]           = df["status"].str.strip().str.capitalize()
    df["country_code"]     = df["country_code"].str.strip().str.upper()

    # --- Derive time features ---
    df["hour"]        = pd.to_datetime(df["transaction_time"], format="%H:%M:%S").dt.hour
    df["day_of_week"] = df["transaction_date"].dt.dayofweek  # 0=Mon, 6=Sun
    df["is_weekend"]  = df["day_of_week"] >= 5
    df["date_only"]   = df["transaction_date"].dt.date

    # --- Drop rows missing critical fields ---
    before = len(df)
    df = df.dropna(subset=["account_id", "amount", "transaction_date"])
    df = df[df["amount"] > 0]
    print(f"After cleaning: {len(df):,} rows ({before - len(df)} dropped)")

    # --- Summary ---
    print(f"Date range : {df['transaction_date'].min().date()} → {df['transaction_date'].max().date()}")
    print(f"Accounts   : {df['account_id'].nunique():,} unique")
    print(f"Avg amount : ${df['amount'].mean():,.2f}")

    return df