from pathlib import Path
from datetime import datetime, timedelta
import csv
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sample_crowd_observations.csv"

def main():
    random.seed(42)
    start = datetime(2026, 1, 1, 9, 0, 0)
    rows = []
    count = 12
    for i in range(60):
        count = max(0, min(130, count + random.randint(-5, 8)))
        ratio = count / 100
        if ratio >= 1:
            density, risk, score = "Critical", "Critical", 85
        elif ratio >= .75:
            density, risk, score = "High", "High", 65
        elif ratio >= .40:
            density, risk, score = "Medium", "Medium", 35
        else:
            density, risk, score = "Low", "Low", 10
        rows.append([ (start + timedelta(minutes=2*i)).isoformat(timespec="seconds"), count, density, risk, score ])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "people_count", "density", "risk_level", "risk_score"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic rows to {OUT}")

if __name__ == "__main__":
    main()
