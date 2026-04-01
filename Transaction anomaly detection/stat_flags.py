import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics  import classification_report

Z_SCORE_THRESHOLD = 3.0
IQR_MULTIPLIER    = 2.5

def apply_stat_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # --- Per-customer baseline (from CSV history) ---
    cust_stats = (
        df.groupby("account_id")["amount"]
        .agg(
            cust_mean  = "mean",
            cust_std   = "std",
            cust_q1    = lambda x: x.quantile(0.25),
            cust_q3    = lambda x: x.quantile(0.75),
            cust_count = "count"
        )
        .reset_index()
    )
    cust_stats["cust_iqr"]      = cust_stats["cust_q3"] - cust_stats["cust_q1"]
    cust_stats["iqr_upper"]     = cust_stats["cust_q3"] + IQR_MULTIPLIER * cust_stats["cust_iqr"]
    df = df.merge(cust_stats, on="account_id", how="left")

    # --- Z-score flag ---
    df["z_score"] = np.where(
        (df["cust_std"] > 0) & (df["cust_count"] >= 5),
        (df["amount"] - df["cust_mean"]) / df["cust_std"],
        np.nan
    )
    df["flag_zscore_outlier"] = df["z_score"].abs() > Z_SCORE_THRESHOLD

    # --- IQR flag ---
    df["flag_iqr_outlier"] = (
        (df["amount"] > df["iqr_upper"]) &
        (df["cust_count"] >= 5)
    )

    # --- Isolation Forest ---
    features = df[["amount", "hour", "day_of_week"]].fillna(0)
    iso = IsolationForest(contamination=0.03, random_state=42, n_estimators=100)
    df["flag_isolation_forest"] = iso.fit_predict(features) == -1

    # --- Bonus: Evaluate against seeded labels (only works with generated data) ---
    if "is_seeded_anomaly" in df.columns:
        flag_cols = [c for c in df.columns if c.startswith("flag_")]
        df["any_flag"] = df[flag_cols].any(axis=1)
        print("\n=== Detection accuracy vs seeded anomalies ===")
        print(classification_report(
            df["is_seeded_anomaly"],
            df["any_flag"],
            target_names=["Normal", "Anomaly"]
        ))

    return df