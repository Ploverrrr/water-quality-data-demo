import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path


# -----------------------------
# 1. Path setup
# -----------------------------
project_root = Path(__file__).resolve().parents[1]

input_path = (
    project_root
    / "data"
    / "processed"
    / "wqp_usgs_07191160_nutrient_results_wide_daily.csv"
)

results_dir = project_root / "results"
figures_dir = project_root / "figures"

results_dir.mkdir(exist_ok=True)
figures_dir.mkdir(exist_ok=True)


# -----------------------------
# 2. Read processed daily wide table
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])


# -----------------------------
# 3. Retain dates with both nitrate-N and orthophosphate-P values
# -----------------------------
paired_df = df.dropna(
    subset=["nitrate_n_mg_l", "orthophosphate_p_mg_l"]
).copy()

paired_output_path = (
    results_dir / "wqp_paired_nitrate_orthophosphate_records.csv"
)
paired_df.to_csv(paired_output_path, index=False)


# -----------------------------
# 4. Calculate Pearson and Spearman correlations
# -----------------------------
# Pearson emphasizes linear relationships.
# Spearman emphasizes monotonic relationships and is more robust to skewed
# distributions and extreme values.

pearson_corr = paired_df["nitrate_n_mg_l"].corr(
    paired_df["orthophosphate_p_mg_l"],
    method="pearson"
)

spearman_corr = paired_df["nitrate_n_mg_l"].corr(
    paired_df["orthophosphate_p_mg_l"],
    method="spearman"
)

correlation_summary = pd.DataFrame({
    "relationship": ["nitrate_n_vs_orthophosphate_p"],
    "sample_count": [len(paired_df)],
    "pearson_correlation": [pearson_corr],
    "spearman_correlation": [spearman_corr],
}).round(4)

correlation_output_path = (
    results_dir / "wqp_nitrate_orthophosphate_correlation.csv"
)
correlation_summary.to_csv(correlation_output_path, index=False)


# -----------------------------
# 5. Plot scatter plot with simple trend line
# -----------------------------
x = paired_df["nitrate_n_mg_l"]
y = paired_df["orthophosphate_p_mg_l"]

plt.figure(figsize=(8, 6))

plt.scatter(
    x,
    y,
    alpha=0.7,
    s=35
)

# Simple linear trend line for exploratory visualization only; this does not
# imply causality.
slope, intercept = np.polyfit(x, y, deg=1)
x_line = np.linspace(x.min(), x.max(), 100)
y_line = slope * x_line + intercept

plt.plot(
    x_line,
    y_line,
    linewidth=2
)

plt.xlabel("Nitrate-N (mg/L as N)")
plt.ylabel("Orthophosphate-P (mg/L as P)")
plt.title("Paired relationship between nitrate-N and orthophosphate-P")
plt.tight_layout()

scatter_figure_path = (
    figures_dir / "wqp_nitrate_vs_orthophosphate_scatter.png"
)
plt.savefig(scatter_figure_path, dpi=300)
plt.close()


# -----------------------------
# 6. Print result checks
# -----------------------------
print("\n=== Paired nitrate-N and orthophosphate-P records ===")
print(f"Number of paired records: {len(paired_df)}")
print(f"Date range: {paired_df['date'].min().date()} to {paired_df['date'].max().date()}")

print("\n=== Correlation summary ===")
print(correlation_summary.to_string(index=False))

print("\n=== Paired value summary ===")
paired_value_summary = (
    paired_df[["nitrate_n_mg_l", "orthophosphate_p_mg_l"]]
    .describe()
    .T
    .round(4)
)
print(paired_value_summary)

paired_value_summary.to_csv(
    results_dir / "wqp_paired_nutrient_value_summary.csv"
)

print("\nFiles saved:")
print(paired_output_path)
print(correlation_output_path)
print(scatter_figure_path)
