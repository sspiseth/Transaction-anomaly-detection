from load_csv   import load_transactions
from rule_flags  import apply_rule_flags
from stat_flags  import apply_stat_flags
from scorer      import score_and_export
import logging, os
from datetime import datetime

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    handlers=[
        logging.FileHandler(f"logs/detector_{datetime.today().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)

def run(csv_path: str = "data/transactions.csv"):
    logging.info("=== Anomaly Detector starting ===")

    logging.info("Step 1/4 — Loading CSV...")
    df = load_transactions(csv_path)

    logging.info("Step 2/4 — Applying rule-based flags...")
    df = apply_rule_flags(df)

    logging.info("Step 3/4 — Applying statistical flags...")
    df = apply_stat_flags(df)

    logging.info("Step 4/4 — Scoring and exporting...")
    df = score_and_export(df)

    logging.info("=== Done ===")
    return df

if __name__ == "__main__":
    # Change path here if using your own CSV file
    run("data/transactions.csv")