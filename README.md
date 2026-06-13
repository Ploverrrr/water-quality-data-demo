# Water Quality Data Demo

## Overview

This repository is a public-safe environmental data workflow demo showing how Python and pandas can be used to clean, quality-check, summarize, and visualize water-quality monitoring data. It combines a reproducible simulated dataset for QA/QC practice with a clearly documented public Water Quality Portal (WQP) example, emphasizing traceable data processing, exploratory visualization, and cautious interpretation.

The project is designed for scientific data analysis and environmental data workflow portfolio use. It is not a regulatory assessment, management-grade environmental analysis, or complete water-quality modeling pipeline.

## What This Repository Demonstrates

- Python/pandas workflow organization for environmental monitoring data
- Missing-value checks and rule-based QA/QC flagging
- Construction of analysis-ready clean variables while preserving original values
- Time-series, rolling-average, station-comparison, and correlation visualizations
- Public WQP data retrieval with `curl` and reproducible processing scripts
- Unit harmonization and long-to-wide restructuring for nutrient records
- Cautious exploratory interpretation with clear limitations

## Data Sources and Public-Safety Note

This repository contains only simulated toy data and public WQP snapshots used for workflow demonstration.

- `data/toy_water_quality.csv` is simulated toy data generated within this project.
- `data/raw/wqp_*` files are public Water Quality Portal snapshots used for demo purposes.
- `data/processed/wqp_*` and `results/wqp_*` files are derived exploratory outputs from those public snapshots.

The WQP outputs are included to demonstrate a public-data processing workflow. They should not be interpreted as regulatory findings, management recommendations, or complete environmental conclusions. Anyone using WQP records for real decision-making should recheck the data directly from the source and document the retrieval date, query parameters, quality filters, and analysis assumptions.

No private monitoring data, credentials, API keys, or restricted datasets are included.

## Repository Structure

```text
water-quality-data-demo/
├── README.md
├── LICENSE
├── requirements.txt
├── data/
│   ├── toy_water_quality.csv
│   ├── raw/
│   │   ├── wqp_benton_county_nutrient_station_summary_raw.csv
│   │   └── wqp_usgs_07191160_nutrient_results_raw.csv
│   └── processed/
│       ├── wqp_benton_county_nutrient_station_summary_processed.csv
│       ├── wqp_usgs_07191160_nutrient_results_processed_long.csv
│       └── wqp_usgs_07191160_nutrient_results_wide_daily.csv
├── scripts/
│   ├── 01_generate_toy_water_quality_data.py
│   ├── 02_inspect_water_quality_data.py
│   ├── 03_flag_missing_and_outliers.py
│   ├── ...
│   └── 16_nitrate_orthophosphate_relationship.py
├── figures/
│   └── generated PNG demo figures
├── results/
│   └── generated CSV summaries
└── notebooks/
    └── data_quality_notes.md
```

## Workflow

The workflow is organized as numbered scripts in `scripts/`.

**Offline toy-data workflow**

Scripts `01` through `10` generate and analyze a simulated water-quality dataset. This part can be run without internet access after installing the Python dependencies.

Key steps:

1. Generate toy monitoring data.
2. Inspect columns, missing values, station counts, and date ranges.
3. Flag potential outliers without deleting original observations.
4. Create analysis-ready clean variables.
5. Produce time-series, rolling-average, monthly, station-comparison, and exploratory relationship figures.

**Online public WQP workflow**

Scripts `11` through `16` use public Water Quality Portal data. The download scripts require internet access and the `curl` command-line tool.

Key steps:

1. Download a public WQP station/characteristic summary for Benton County, Arkansas.
2. Download public nutrient result records for station `USGS-07191160`.
3. Process WQP records into long and daily wide tables.
4. Harmonize selected nutrient units.
5. Summarize annual sample coverage and nutrient values.
6. Create exploratory public-data nutrient visualizations.

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the offline toy-data workflow from the repository root:

```bash
python scripts/01_generate_toy_water_quality_data.py
python scripts/02_inspect_water_quality_data.py
python scripts/03_flag_missing_and_outliers.py
python scripts/04_create_analysis_ready_dataset.py
python scripts/05_plot_nitrate_timeseries.py
python scripts/06_plot_nitrate_rolling_average.py
python scripts/07_monthly_nitrate_summary.py
python scripts/08_plot_station_comparison.py
python scripts/09_flow_rainfall_nitrate_relationship.py
python scripts/10_temperature_dissolved_oxygen_relationship.py
```

Run the public WQP workflow from the repository root:

```bash
python scripts/11_download_wqp_station_summary.py
python scripts/12_download_wqp_result_data.py
python scripts/13_process_wqp_result_data.py
python scripts/14_plot_wqp_real_nutrient_timeseries.py
python scripts/15_annual_nutrient_trend_summary.py
python scripts/16_nitrate_orthophosphate_relationship.py
```

If network access is unavailable, the included public WQP snapshot files can still be used to run scripts `13` through `16`.

## Selected Demo Outputs

**Missing-value QA/QC summary**

![Missing-value QA/QC summary](figures/missing_values_barplot.png)

*Demo QA/QC figure showing missing-value counts in the simulated toy water-quality dataset.*

**Nitrate time series**

![Nitrate time series](figures/nitrate_timeseries_by_station.png)

*Exploratory toy-data time-series visualization showing cleaned nitrate values by monitoring station.*

**Temperature and dissolved oxygen relationship**

![Temperature and dissolved oxygen relationship](figures/temperature_vs_dissolved_oxygen_by_station.png)

*Toy-data scatter plot demonstrating an exploratory environmental relationship visualization pattern, not a real field-data conclusion.*

**Public WQP nutrient example**

![Public WQP nitrate time series](figures/wqp_nitrate_n_timeseries_usgs_07191160.png)

*Exploratory public WQP nitrate-N time-series output included as a workflow demonstration, not a regulatory or management-grade assessment.*

## Requirements

- Python 3.9 or newer recommended
- `pandas`
- `numpy`
- `matplotlib`
- `curl` for public WQP download scripts

## Reproducibility Notes

All scripts use paths resolved relative to the repository root through `Path(__file__).resolve().parents[1]`, so they can be run from the repository root without editing local paths.

Generated outputs are written to predictable folders:

- `data/raw/` for public WQP downloaded snapshots
- `data/processed/` for processed WQP tables
- `results/` for CSV summaries
- `figures/` for PNG figures

The toy-data workflow is deterministic enough for demonstration because the generator script sets a random seed. Public WQP results may change if the data are re-downloaded from the source in the future.

## Limitations

- The toy dataset is simulated and should not be used for real environmental inference.
- The WQP files are public data snapshots and may not represent the latest source records.
- The WQP analysis is exploratory and does not include complete hydrologic, land-use, censored-data, seasonal, or regulatory analysis.
- Correlations and trend lines are visualization aids only and should not be interpreted as causal evidence.
- Public WQP data should be rechecked from the source before any real decision-making.

## Skills Demonstrated

- Python scripting for scientific data workflows
- pandas data cleaning, reshaping, grouping, and summary generation
- Environmental QA/QC flagging and analysis-ready dataset construction
- Matplotlib-based scientific visualization
- Public monitoring data retrieval and provenance-aware processing
- Reproducible folder organization and documentation
- Conservative interpretation of public environmental data

## License

Code in this repository is released under the MIT License. Demo data, public WQP snapshots, derived outputs, and figures are included for workflow demonstration only and should not be reused as scientific evidence or regulatory conclusions.
