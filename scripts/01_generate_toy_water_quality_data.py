import numpy as np
import pandas as pd
from pathlib import Path

# -----------------------------
# 1. Set random seed
# -----------------------------
# This makes the simulated dataset reproducible.
# If someone else runs this script, they will get the same numbers.
np.random.seed(42)

# -----------------------------
# 2. Define project paths
# -----------------------------
project_root = Path(__file__).resolve().parents[1]
data_dir = project_root / "data"
data_dir.mkdir(exist_ok=True)

output_path = data_dir / "toy_water_quality.csv"

# -----------------------------
# 3. Define monitoring design
# -----------------------------
stations = ["Upstream", "Midstream", "Downstream"]

# Weekly sampling for six months
dates = pd.date_range(
    start="2024-01-01",
    end="2024-06-30",
    freq="W"
)

records = []

# -----------------------------
# 4. Generate toy water quality data
# -----------------------------
for station in stations:
    for date in dates:
        month = date.month

        # Simple seasonal temperature pattern:
        # warmer in later months
        temperature = 8 + month * 2 + np.random.normal(0, 1.5)

        # Dissolved oxygen tends to decrease when temperature increases
        dissolved_oxygen = 12 - 0.25 * temperature + np.random.normal(0, 0.5)

        # Rainfall is intermittent and skewed
        rainfall = max(0, np.random.gamma(shape=1.5, scale=4) - 2)

        # Flow increases after rainfall
        flow = 20 + 1.8 * rainfall + np.random.normal(0, 3)

        # Nutrients differ by station
        if station == "Upstream":
            nitrate_base = 1.5
            phosphate_base = 0.05
            turbidity_base = 5
        elif station == "Midstream":
            nitrate_base = 2.2
            phosphate_base = 0.08
            turbidity_base = 8
        else:
            nitrate_base = 3.0
            phosphate_base = 0.12
            turbidity_base = 12

        # Nutrients and turbidity increase slightly with rainfall/flow
        nitrate = nitrate_base + 0.04 * rainfall + np.random.normal(0, 0.25)
        phosphate = phosphate_base + 0.003 * rainfall + np.random.normal(0, 0.015)
        turbidity = turbidity_base + 0.8 * rainfall + np.random.normal(0, 2)

        # pH stays mostly neutral to slightly alkaline
        ph = 7.3 + np.random.normal(0, 0.25)

        records.append({
            "date": date,
            "station": station,
            "temperature_c": round(temperature, 2),
            "dissolved_oxygen_mg_l": round(dissolved_oxygen, 2),
            "rainfall_mm": round(rainfall, 2),
            "flow_m3_s": round(flow, 2),
            "nitrate_mg_l": round(nitrate, 3),
            "phosphate_mg_l": round(phosphate, 3),
            "turbidity_ntu": round(turbidity, 2),
            "ph": round(ph, 2)
        })

df = pd.DataFrame(records)

# -----------------------------
# 5. Add a few missing values
# -----------------------------
missing_indices = np.random.choice(df.index, size=8, replace=False)
df.loc[missing_indices[:3], "nitrate_mg_l"] = np.nan
df.loc[missing_indices[3:6], "phosphate_mg_l"] = np.nan
df.loc[missing_indices[6:], "dissolved_oxygen_mg_l"] = np.nan

# -----------------------------
# 6. Add a few obvious outliers
# -----------------------------
df.loc[df.sample(1, random_state=1).index, "nitrate_mg_l"] = 15.0
df.loc[df.sample(1, random_state=2).index, "ph"] = 10.8
df.loc[df.sample(1, random_state=3).index, "turbidity_ntu"] = 120.0

# -----------------------------
# 7. Save dataset
# -----------------------------
df.to_csv(output_path, index=False)

print(f"Toy water quality dataset saved to: {output_path}")
print(f"Number of rows: {len(df)}")
print(f"Number of columns: {len(df.columns)}")
print("\nPreview:")
print(df.head())