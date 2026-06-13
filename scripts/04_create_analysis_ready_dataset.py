import pandas as pd
import numpy as np
from pathlib import Path

# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = project_root / "results" / "toy_water_quality_with_flags.csv"
results_dir = project_root / "results"
results_dir.mkdir(exist_ok=True)

output_clean_path = results_dir / "toy_water_quality_analysis_ready.csv"
output_qc_summary_path = results_dir / "qc_action_summary.csv"

# -----------------------------
# 2. Read data with quality flags
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# -----------------------------
# 3. Create clean columns
# -----------------------------
# Key principles:
# The original columns are not modified.
# Clean columns are used for downstream analysis and visualization.
# If a value is flagged by the corresponding quality flag, set only the
# clean-column value to NA.

df["nitrate_mg_l_clean"] = df["nitrate_mg_l"].mask(
    df["flag_high_nitrate"]
)

df["ph_clean"] = df["ph"].mask(
    df["flag_unrealistic_ph"]
)

df["turbidity_ntu_clean"] = df["turbidity_ntu"].mask(
    df["flag_high_turbidity"] | df["flag_negative_turbidity"]
)

df["dissolved_oxygen_mg_l_clean"] = df["dissolved_oxygen_mg_l"].mask(
    df["flag_unrealistic_do"]
)

# No outlier rule is currently defined for phosphate, so the clean version
# remains equal to the original value.
df["phosphate_mg_l_clean"] = df["phosphate_mg_l"]

# No outlier rules are currently defined for temperature, rainfall, or flow,
# so their clean versions retain the original values.
df["temperature_c_clean"] = df["temperature_c"]
df["rainfall_mm_clean"] = df["rainfall_mm"]
df["flow_m3_s_clean"] = df["flow_m3_s"]

# -----------------------------
# 4. Add overall QC status
# -----------------------------
df["qc_status"] = np.where(
    df["flag_potential_outlier"],
    "flagged_potential_outlier",
    "ok"
)

# -----------------------------
# 5. Generate QC action summary
# -----------------------------
qc_variables = [
    ("nitrate_mg_l", "nitrate_mg_l_clean"),
    ("ph", "ph_clean"),
    ("turbidity_ntu", "turbidity_ntu_clean"),
    ("dissolved_oxygen_mg_l", "dissolved_oxygen_mg_l_clean"),
    ("phosphate_mg_l", "phosphate_mg_l_clean"),
    ("temperature_c", "temperature_c_clean"),
    ("rainfall_mm", "rainfall_mm_clean"),
    ("flow_m3_s", "flow_m3_s_clean"),
]

summary_records = []

for raw_col, clean_col in qc_variables:
    original_missing = df[raw_col].isna().sum()
    final_missing = df[clean_col].isna().sum()
    values_set_to_na_by_qc = final_missing - original_missing

    summary_records.append({
        "raw_variable": raw_col,
        "clean_variable": clean_col,
        "original_missing_count": original_missing,
        "final_missing_count": final_missing,
        "values_set_to_na_by_qc": values_set_to_na_by_qc
    })

qc_summary = pd.DataFrame(summary_records)

# -----------------------------
# 6. Save outputs
# -----------------------------
df.to_csv(output_clean_path, index=False)
qc_summary.to_csv(output_qc_summary_path, index=False)

# -----------------------------
# 7. Print checks
# -----------------------------
print("\n=== QC action summary ===")
print(qc_summary)

print("\n=== QC status count ===")
print(df["qc_status"].value_counts())

print("\n=== Clean dataset preview ===")
preview_cols = [
    "date",
    "station",
    "nitrate_mg_l",
    "nitrate_mg_l_clean",
    "ph",
    "ph_clean",
    "turbidity_ntu",
    "turbidity_ntu_clean",
    "qc_status"
]

print(df[preview_cols].head(15))

print("\nOutput files saved:")
print(output_clean_path)
print(output_qc_summary_path)
