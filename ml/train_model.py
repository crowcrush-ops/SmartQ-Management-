"""Train an optional wait-time regression model. Run after generate_dataset.py."""
from pathlib import Path
import pickle
import pandas as pd
from sklearn.linear_model import LinearRegression

folder = Path(__file__).parent
data = pd.read_csv(folder / "consultation_dataset.csv")
features = ["people_ahead", "doctor_average", "delay_minutes"]
model = LinearRegression().fit(data[features], data["wait_minutes"])
with (folder / "model.pkl").open("wb") as file:
    pickle.dump({"model": model, "features": features}, file)
print("Saved model.pkl")
