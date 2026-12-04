from pathlib import Path
import pickle
import pandas as pd
from sklearn.metrics import mean_absolute_error

folder = Path(__file__).parent
data = pd.read_csv(folder / "consultation_dataset.csv")
with (folder / "model.pkl").open("rb") as file:
    artifact = pickle.load(file)
mae = mean_absolute_error(data["wait_minutes"], artifact["model"].predict(data[artifact["features"]]))
print(f"MAE: {mae:.2f} minutes")
