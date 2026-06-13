import numpy as np
import pandas as pd
from pathlib import Path


# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

raw_path = project_root / "data" / "raw" / "wqp_usgs_07191160_nutrient_results_raw.csv"

processed_dir = project_root / "data" / "processed"
results_dir = project_root / "results"

processed_dir.mkdir(parents=True, exist_ok=True)
results_dir.mkdir(exist_ok=True)

long_output_path = processed_dir / "wqp_usgs_07191160_nutrient_results_processed_long.csv"
wide_output_path = processed_dir / "wqp_usgs_07191160_nutrient_results_wide_daily.csv"

processing_summary_path = results_dir / "wqp_nutrient_processing_summary.csv"
unit_summary_path = results_dir / "wqp_nutrient_unit_summary.csv"
value_summary_path = results_dir / "wqp_nutrient_value_summary.csv"
date_range_path = results_dir / "wqp_nutrient_date_range.csv"


# -----------------------------
# 2. Read WQP raw result data
# -----------------------------
raw_df = pd.read_csv(raw_path, low_memory=False)

print("\n=== Raw data shape ===")
print(raw_df.shape)


# -----------------------------
# 3. Retain key fields used in this demo workflow
# -----------------------------
key_columns = [
    "OrganizationIdentifier",
    "OrganizationFormalName",
    "ActivityIdentifier",
    "ActivityStartDate",
    "MonitoringLocationIdentifier",
    "CharacteristicName",
    "ResultSampleFractionText",
    "ResultMeasureValue",
    "ResultMeasure/MeasureUnitCode",
    "MeasureQualifierCode",
    "ResultStatusIdentifier",
    "ResultDetectionConditionText",
    "ResultAnalyticalMethod/MethodName",
    "DetectionQuantitationLimitMeasure/MeasureValue",
    "DetectionQuantitationLimitMeasure/MeasureUnitCode",
    "ProviderName",
]

available_columns = [col for col in key_columns if col in raw_df.columns]
df = raw_df[available_columns].copy()


# -----------------------------
# 4. Rename columns to analysis-friendly snake_case
# -----------------------------
rename_map = {
    "OrganizationIdentifier": "organization_id",
    "OrganizationFormalName": "organization_name",
    "ActivityIdentifier": "activity_id",
    "ActivityStartDate": "date",
    "MonitoringLocationIdentifier": "station_id",
    "CharacteristicName": "characteristic",
    "ResultSampleFractionText": "sample_fraction",
    "ResultMeasureValue": "result_value_raw",
    "ResultMeasure/MeasureUnitCode": "result_unit",
    "MeasureQualifierCode": "measure_qualifier",
    "ResultStatusIdentifier": "result_status",
    "ResultDetectionConditionText": "detection_condition",
    "ResultAnalyticalMethod/MethodName": "analytical_method",
    "DetectionQuantitationLimitMeasure/MeasureValue": "detection_limit_value",
    "DetectionQuantitationLimitMeasure/MeasureUnitCode": "detection_limit_unit",
    "ProviderName": "provider",
}

df = df.rename(columns=rename_map)


# -----------------------------
# 5. Basic type conversion
# -----------------------------
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["result_value"] = pd.to_numeric(df["result_value_raw"], errors="coerce")
df["detection_limit_value"] = pd.to_numeric(
    df.get("detection_limit_value"),
    errors="coerce"
)


# -----------------------------
# 6. Create basic QA/QC flags
# -----------------------------
df["is_accepted"] = df["result_status"].eq("Accepted")
df["is_non_detect"] = df["detection_condition"].notna()
df["has_numeric_result"] = df["result_value"].notna()

# This flag identifies accepted results with direct numeric values available
# for analysis.
df["is_direct_numeric_result"] = (
    df["is_accepted"] &
    df["has_numeric_result"]
)


# -----------------------------
# 7. Unit conversion factors
# -----------------------------
# Nitrate:
# WQP nitrate records often use mg/l as N.
# This workflow keeps nitrate_n_mg_l as the primary analysis column and also
# reports nitrate_no3_mg_l to make the as-N and as-NO3 distinction explicit.

N_MOLAR_MASS = 14.0067
O_MOLAR_MASS = 15.999
H_MOLAR_MASS = 1.00794

NO3_MOLAR_MASS = N_MOLAR_MASS + 3 * O_MOLAR_MASS
PO4_MOLAR_MASS = 30.973761998 + 4 * O_MOLAR_MASS
P_MOLAR_MASS = 30.973761998
NH4_MOLAR_MASS = N_MOLAR_MASS + 4 * H_MOLAR_MASS

N_TO_NO3_FACTOR = NO3_MOLAR_MASS / N_MOLAR_MASS
PO4_TO_P_FACTOR = P_MOLAR_MASS / PO4_MOLAR_MASS
P_TO_PO4_FACTOR = PO4_MOLAR_MASS / P_MOLAR_MASS
NH4_TO_N_FACTOR = N_MOLAR_MASS / NH4_MOLAR_MASS


# -----------------------------
# 8. Create harmonized analysis-value columns
# -----------------------------
df["nitrate_n_mg_l"] = np.nan
df["nitrate_no3_mg_l"] = np.nan

df["orthophosphate_p_mg_l"] = np.nan
df["orthophosphate_po4_mg_l"] = np.nan

df["ammonia_n_mg_l"] = np.nan
df["ammonia_nh4_mg_l"] = np.nan


# Nitrate: mg/l as N
mask_nitrate_as_n = (
    df["characteristic"].eq("Nitrate") &
    df["result_unit"].eq("mg/l as N") &
    df["is_direct_numeric_result"]
)

df.loc[mask_nitrate_as_n, "nitrate_n_mg_l"] = df.loc[
    mask_nitrate_as_n,
    "result_value"
]

df.loc[mask_nitrate_as_n, "nitrate_no3_mg_l"] = (
    df.loc[mask_nitrate_as_n, "result_value"] * N_TO_NO3_FACTOR
)


# Orthophosphate: mg/l as P
mask_ortho_as_p = (
    df["characteristic"].eq("Orthophosphate") &
    df["result_unit"].eq("mg/l as P") &
    df["is_direct_numeric_result"]
)

df.loc[mask_ortho_as_p, "orthophosphate_p_mg_l"] = df.loc[
    mask_ortho_as_p,
    "result_value"
]

df.loc[mask_ortho_as_p, "orthophosphate_po4_mg_l"] = (
    df.loc[mask_ortho_as_p, "result_value"] * P_TO_PO4_FACTOR
)


# Orthophosphate: mg/l asPO4
mask_ortho_as_po4 = (
    df["characteristic"].eq("Orthophosphate") &
    df["result_unit"].eq("mg/l asPO4") &
    df["is_direct_numeric_result"]
)

df.loc[mask_ortho_as_po4, "orthophosphate_po4_mg_l"] = df.loc[
    mask_ortho_as_po4,
    "result_value"
]

df.loc[mask_ortho_as_po4, "orthophosphate_p_mg_l"] = (
    df.loc[mask_ortho_as_po4, "result_value"] * PO4_TO_P_FACTOR
)


# Ammonia and ammonium: mg/l NH4
mask_ammonia_as_nh4 = (
    df["characteristic"].eq("Ammonia and ammonium") &
    df["result_unit"].eq("mg/l NH4") &
    df["is_direct_numeric_result"]
)

df.loc[mask_ammonia_as_nh4, "ammonia_nh4_mg_l"] = df.loc[
    mask_ammonia_as_nh4,
    "result_value"
]

df.loc[mask_ammonia_as_nh4, "ammonia_n_mg_l"] = (
    df.loc[mask_ammonia_as_nh4, "result_value"] * NH4_TO_N_FACTOR
)


# Ammonia and ammonium: mg/l as N
mask_ammonia_as_n = (
    df["characteristic"].eq("Ammonia and ammonium") &
    df["result_unit"].eq("mg/l as N") &
    df["is_direct_numeric_result"]
)

df.loc[mask_ammonia_as_n, "ammonia_n_mg_l"] = df.loc[
    mask_ammonia_as_n,
    "result_value"
]


# -----------------------------
# 9. Save processed long table
# -----------------------------
df.to_csv(long_output_path, index=False)


# -----------------------------
# 10. Generate daily wide table
# -----------------------------
# Summarize by date and station_id.
# If multiple results are available for the same variable on the same day, use
# the mean. For orthophosphate, converting to orthophosphate_p_mg_l before
# averaging reduces duplicate unit-expression effects when both as-P and as-PO4
# records occur for the same sample context.

wide_df = (
    df.groupby(["date", "station_id"], as_index=False)
    .agg(
        nitrate_n_mg_l=("nitrate_n_mg_l", "mean"),
        nitrate_no3_mg_l=("nitrate_no3_mg_l", "mean"),
        orthophosphate_p_mg_l=("orthophosphate_p_mg_l", "mean"),
        orthophosphate_po4_mg_l=("orthophosphate_po4_mg_l", "mean"),
        ammonia_n_mg_l=("ammonia_n_mg_l", "mean"),
        ammonia_nh4_mg_l=("ammonia_nh4_mg_l", "mean"),
        total_result_rows=("activity_id", "count"),
        non_detect_rows=("is_non_detect", "sum"),
    )
    .sort_values("date")
)

wide_df.to_csv(wide_output_path, index=False)


# -----------------------------
# 11. Write summary tables
# -----------------------------
processing_summary = pd.DataFrame({
    "metric": [
        "raw_rows",
        "processed_long_rows",
        "wide_daily_rows",
        "direct_numeric_rows",
        "non_detect_rows",
        "date_min",
        "date_max",
    ],
    "value": [
        len(raw_df),
        len(df),
        len(wide_df),
        int(df["is_direct_numeric_result"].sum()),
        int(df["is_non_detect"].sum()),
        str(df["date"].min().date()),
        str(df["date"].max().date()),
    ]
})

processing_summary.to_csv(processing_summary_path, index=False)

unit_summary = (
    df.groupby(["characteristic", "result_unit"], dropna=False)
    .size()
    .reset_index(name="row_count")
    .sort_values(["characteristic", "row_count"], ascending=[True, False])
)

unit_summary.to_csv(unit_summary_path, index=False)

value_summary = (
    wide_df[
        [
            "nitrate_n_mg_l",
            "orthophosphate_p_mg_l",
            "ammonia_n_mg_l",
        ]
    ]
    .describe()
    .T
    .round(4)
)

value_summary.to_csv(value_summary_path)

date_range = pd.DataFrame({
    "date_min": [df["date"].min()],
    "date_max": [df["date"].max()],
    "unique_sampling_dates": [df["date"].nunique()],
})

date_range.to_csv(date_range_path, index=False)


# -----------------------------
# 12. Print checks
# -----------------------------
print("\n=== Processing summary ===")
print(processing_summary)

print("\n=== Unit summary ===")
print(unit_summary.to_string(index=False))

print("\n=== Wide daily data shape ===")
print(wide_df.shape)

print("\n=== Wide daily preview ===")
print(wide_df.head(15).to_string(index=False))

print("\n=== Value summary for main analysis variables ===")
print(value_summary)

print("\nFiles saved:")
print(long_output_path)
print(wide_output_path)
print(processing_summary_path)
print(unit_summary_path)
print(value_summary_path)
print(date_range_path)
