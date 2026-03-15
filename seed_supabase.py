import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend import database as db
from backend.ml_model import calculate_impact_score

CSV_PATH = "data/alumni_dataset.csv"


def seed():
    print(f"📂 Loading dataset from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH)

    # Cast float columns to integer to match your schema
    int_cols = ["mentorship_hours", "volunteer_activity", "donation_history"]
    for col in int_cols:
        if col in df.columns:
            df[col] = df[col].round(0).astype(int)

    records = df.to_dict(orient="records")

    print("⚙️  Computing impact scores...")
    for r in records:
        r["impact_score"] = calculate_impact_score(r)
        for k, v in r.items():
            if hasattr(v, "item"):
                r[k] = v.item()

    print(f"🚀 Inserting {len(records)} alumni into Supabase...")
    inserted = db.bulk_insert_alumni(records)
    print(f"✅ Done — {inserted} rows upserted.")


if __name__ == "__main__":
    seed()