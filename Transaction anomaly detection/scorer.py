import pandas as pd
from openpyxl        import load_workbook
from openpyxl.styles import PatternFill, Font
from datetime        import datetime
import os

FLAG_WEIGHTS = {
    "flag_large_txn":         3,
    "flag_dormant_active":    3,
    "flag_high_velocity":     3,
    "flag_foreign_txn":       2,
    "flag_round_number":      2,
    "flag_zscore_outlier":    2,
    "flag_isolation_forest":  2,
    "flag_off_hours":         1,
    "flag_weekend_large":     1,
    "flag_iqr_outlier":       1,
}

def score_and_export(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    os.makedirs("output", exist_ok=True)
    date_str = datetime.today().strftime("%Y%m%d")

    # Compute weighted risk score
    df["risk_score"] = sum(
        df[f].astype(int) * w
        for f, w in FLAG_WEIGHTS.items() if f in df.columns
    )
    df["flags_triggered"] = sum(
        df[f].astype(int)
        for f in FLAG_WEIGHTS if f in df.columns
    )
    df["risk_tier"] = pd.cut(
        df["risk_score"],
        bins=[-1, 0, 2, 4, 999],
        labels=["Clean", "Low", "Medium", "High"]
    )
    df = df.sort_values("risk_score", ascending=False)

    # Print tier summary
    print("\n=== Risk tier summary ===")
    print(df["risk_tier"].value_counts().to_string())

    # Export 1: High-priority Excel alert sheet (color-coded)
    alert_cols = [
        "transaction_id", "account_id", "transaction_date",
        "amount", "channel", "country_code", "status",
        "risk_score", "risk_tier", "flags_triggered"
    ] + [c for c in df.columns if c.startswith("flag_")]

    alerts = df[df["risk_tier"] == "High"][alert_cols]
    xl_path = f"output/alerts_HIGH_{date_str}.xlsx"
    alerts.to_excel(xl_path, index=False)

    # Color-code Excel rows by risk (red for True flags)
    wb = load_workbook(xl_path)
    ws = wb.active
    red_fill   = PatternFill("solid", fgColor="FDECEA")
    hdr_font   = Font(bold=True, color="FFFFFF")
    hdr_fill   = PatternFill("solid", fgColor="085041")
    for cell in ws[1]:
        cell.font = hdr_font; cell.fill = hdr_fill
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if cell.value is True:
                cell.fill = red_fill
    wb.save(xl_path)

    # Export 2: Full scored CSV for Power BI
    csv_path = f"output/all_scored_{date_str}.csv"
    df.to_csv(csv_path, index=False)

    print(f"\nSaved {len(alerts):,} HIGH alerts → {xl_path}")
    print(f"Saved full results  → {csv_path}")
    return df