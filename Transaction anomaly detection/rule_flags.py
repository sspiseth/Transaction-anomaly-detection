import pandas as pd

LARGE_TXN_THRESHOLD  = 50_000
ROUND_NUMBER_MOD     = 1_000
OFF_HOURS_START      = 22
OFF_HOURS_END        = 5
HIGH_VELOCITY_COUNT  = 10
HIGH_VELOCITY_AMOUNT = 20_000
HOME_COUNTRY         = "KH"  # change to your bank's country

def apply_rule_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Rule 1: Large single transaction
    df["flag_large_txn"] = df["amount"] >= LARGE_TXN_THRESHOLD

    # Rule 2: Suspiciously round number (structuring)
    df["flag_round_number"] = (
        (df["amount"] % ROUND_NUMBER_MOD == 0) &
        (df["amount"] >= 5_000)
    )

    # Rule 3: Dormant account with activity
    df["flag_dormant_active"] = df["status"].str.lower() == "dormant"

    # Rule 4: Off-hours transaction
    df["flag_off_hours"] = (
        (df["hour"] >= OFF_HOURS_START) |
        (df["hour"] < OFF_HOURS_END)
    )

    # Rule 5: Foreign transaction
    df["flag_foreign_txn"] = (
        df["country_code"].notna() &
        (df["country_code"] != HOME_COUNTRY)
    )

    # Rule 6: High daily velocity (many txns OR high total per account per day)
    grp = df.groupby(["account_id", "date_only"])
    df["daily_txn_count"]  = grp["transaction_id"].transform("count")
    df["daily_txn_amount"] = grp["amount"].transform("sum")
    df["flag_high_velocity"] = (
        (df["daily_txn_count"]  > HIGH_VELOCITY_COUNT) |
        (df["daily_txn_amount"] > HIGH_VELOCITY_AMOUNT)
    )

    # Rule 7: Weekend + large amount
    df["flag_weekend_large"] = (
        df["is_weekend"] & (df["amount"] >= 10_000)
    )

    flag_cols  = [c for c in df.columns if c.startswith("flag_")]
    total_flagged = df[flag_cols].any(axis=1).sum()
    print(f"Rule flags applied — {total_flagged:,} transactions flagged")
    for col in flag_cols:
        n = df[col].sum()
        if n > 0:
            print(f"  {col}: {n}")
    return df