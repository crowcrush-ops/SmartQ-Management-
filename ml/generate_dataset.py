"""Create a reproducible synthetic clinic dataset for the optional regression model."""
from pathlib import Path
import random
import pandas as pd

random.seed(42)
rows = []
for _ in range(2500):
    people_ahead = random.randint(0, 22)
    doctor_average = random.choice([9, 10, 11, 12, 14, 16])
    delay = random.choice([0, 0, 0, 5, 10, 15, 20])
    priority_bonus = random.choice([0, 0, 0, -3])
    noise = random.uniform(-4, 4)
    wait_minutes = max(0, people_ahead * doctor_average + delay + priority_bonus + noise)
    rows.append({"people_ahead": people_ahead, "doctor_average": doctor_average, "delay_minutes": delay, "wait_minutes": round(wait_minutes, 1)})

target = Path(__file__).with_name("consultation_dataset.csv")
pd.DataFrame(rows).to_csv(target, index=False)
print(f"Wrote {len(rows)} rows to {target}")
