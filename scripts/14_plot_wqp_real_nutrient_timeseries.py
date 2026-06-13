import pandas as pd
import matplotlib.pyplot as plt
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

figures_dir = project_root / "figures"
results_dir = project_root / "results"

figures_dir.mkdir(exist_ok=True)
results_dir.mkdir(exist_ok=True)


# -----------------------------
# 2. Read processed wide daily data
# -----------------------------
df = pd.read_csv(input_path)
df["date"] = pd.to_datetime(df["date"])

# Extract year for annual sample-count summaries.
df["year"] = df["date"].dt.year


# -----------------------------
# 3. Calculate annual valid sample counts
# -----------------------------
annual_counts = (
    df.groupby("year")
    .agg(
        nitrate_n_count=("nitrate_n_mg_l", "count"),
        orthophosphate_p_count=("orthophosphate_p_mg_l", "count"),
        ammonia_n_count=("ammonia_n_mg_l", "count"),
    )
    .reset_index()
)

annual_counts.to_csv(
    results_dir / "wqp_annual_nutrient_sample_counts.csv",
    index=False
)

print("\n=== Annual nutrient sample counts ===")
print(annual_counts.to_string(index=False))


# -----------------------------
# 4. Plot nitrate-N time series
# -----------------------------
nitrate_df = df.dropna(subset=["nitrate_n_mg_l"]).copy()

plt.figure(figsize=(10, 6))

plt.plot(
    nitrate_df["date"],
    nitrate_df["nitrate_n_mg_l"],
    marker="o",
    linewidth=1,
    alpha=0.7,
)

plt.xlabel("Date")
plt.ylabel("Nitrate-N (mg/L as N)")
plt.title("WQP nitrate-N time series at USGS-07191160")
plt.xticks(rotation=45)
plt.tight_layout()

nitrate_figure = figures_dir / "wqp_nitrate_n_timeseries_usgs_07191160.png"
plt.savefig(nitrate_figure, dpi=300)
plt.close()


# -----------------------------
# 5. Plot orthophosphate-P time series
# -----------------------------
ortho_df = df.dropna(subset=["orthophosphate_p_mg_l"]).copy()

plt.figure(figsize=(10, 6))

plt.plot(
    ortho_df["date"],
    ortho_df["orthophosphate_p_mg_l"],
    marker="o",
    linewidth=1,
    alpha=0.7,
)

plt.xlabel("Date")
plt.ylabel("Orthophosphate-P (mg/L as P)")
plt.title("WQP orthophosphate-P time series at USGS-07191160")
plt.xticks(rotation=45)
plt.tight_layout()

ortho_figure = figures_dir / "wqp_orthophosphate_p_timeseries_usgs_07191160.png"
plt.savefig(ortho_figure, dpi=300)
plt.close()


# -----------------------------
# 6. Plot annual sample counts
# -----------------------------
plt.figure(figsize=(10, 6))

plt.plot(
    annual_counts["year"],
    annual_counts["nitrate_n_count"],
    marker="o",
    linewidth=2,
    label="Nitrate-N"
)

plt.plot(
    annual_counts["year"],
    annual_counts["orthophosphate_p_count"],
    marker="o",
    linewidth=2,
    label="Orthophosphate-P"
)

plt.plot(
    annual_counts["year"],
    annual_counts["ammonia_n_count"],
    marker="o",
    linewidth=2,
    label="Ammonia-N"
)

plt.xlabel("Year")
plt.ylabel("Number of valid daily records")
plt.title("Annual sample counts by nutrient variable")
plt.legend()
plt.tight_layout()

count_figure = figures_dir / "wqp_annual_nutrient_sample_counts.png"
plt.savefig(count_figure, dpi=300)
plt.close()


# -----------------------------
# 7. Write simple summary statistics
# -----------------------------
summary = (
    df[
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

summary.to_csv(
    results_dir / "wqp_real_nutrient_value_summary.csv"
)

print("\n=== Nutrient value summary ===")
print(summary)

print("\nFigures saved:")
print(nitrate_figure)
print(ortho_figure)
print(count_figure)
