import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

data_path = project_root / "data" / "toy_water_quality.csv"
results_dir = project_root / "results"
figures_dir = project_root / "figures"

results_dir.mkdir(exist_ok=True)
figures_dir.mkdir(exist_ok=True)

# -----------------------------
# 2. Read input data
# -----------------------------
df = pd.read_csv(data_path)
df["date"] = pd.to_datetime(df["date"])

# -----------------------------
# 3. Summarize missing values
# -----------------------------
missing_summary = df.isna().sum().reset_index()
missing_summary.columns = ["variable", "missing_count"]
missing_summary["missing_percent"] = (
    missing_summary["missing_count"] / len(df) * 100
).round(2)

missing_summary.to_csv(
    results_dir / "missing_value_summary.csv",
    index=False
)

print("\n=== Missing value summary ===")
print(missing_summary)

# -----------------------------
# 4. Plot missing-value counts
# -----------------------------
missing_to_plot = missing_summary[missing_summary["missing_count"] > 0]

plt.figure(figsize=(8, 5))
plt.bar(
    missing_to_plot["variable"],
    missing_to_plot["missing_count"]
)
plt.ylabel("Missing value count")
plt.xlabel("Variable")
plt.title("Missing values in toy water quality dataset")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(figures_dir / "missing_values_barplot.png", dpi=300)
plt.close()

# -----------------------------
# 5. Flag potential outliers
# -----------------------------
# This step does not delete outliers. It adds True/False flags so later
# analyses can retain, exclude, or describe these records transparently.

df["flag_high_nitrate"] = df["nitrate_mg_l"] > 10
df["flag_unrealistic_ph"] = (df["ph"] < 6) | (df["ph"] > 9)
df["flag_high_turbidity"] = df["turbidity_ntu"] > 50
df["flag_negative_turbidity"] = df["turbidity_ntu"] < 0
df["flag_unrealistic_do"] = df["dissolved_oxygen_mg_l"] < 0

# Mark a record as a potential outlier if any quality flag is True.
flag_columns = [
    "flag_high_nitrate",
    "flag_unrealistic_ph",
    "flag_high_turbidity",
    "flag_negative_turbidity",
    "flag_unrealistic_do"
]

df["flag_potential_outlier"] = df[flag_columns].any(axis=1)

# -----------------------------
# 6. Save flagged records
# -----------------------------
outlier_records = df[df["flag_potential_outlier"]].copy()

outlier_records.to_csv(
    results_dir / "flagged_potential_outliers.csv",
    index=False
)

df.to_csv(
    results_dir / "toy_water_quality_with_flags.csv",
    index=False
)

print("\n=== Records flagged as potential outliers ===")
print(
    outlier_records[
        [
            "date",
            "station",
            "nitrate_mg_l",
            "ph",
            "turbidity_ntu",
            "dissolved_oxygen_mg_l",
            "flag_high_nitrate",
            "flag_unrealistic_ph",
            "flag_high_turbidity",
            "flag_negative_turbidity",
            "flag_unrealistic_do"
        ]
    ]
)

print("\nOutput files saved:")
print(results_dir / "toy_water_quality_with_flags.csv")
print(results_dir / "flagged_potential_outliers.csv")
print(figures_dir / "missing_values_barplot.png")
