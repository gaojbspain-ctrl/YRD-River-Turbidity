# Regional decline in river turbidity coexists with persistent high-turbidity reaches across the Yangtze River Delta

This repository provides a fitted model for estimating river turbidity from Sentinel-2 surface reflectance in the Yangtze River Delta (YRD), synthetic example inputs and processed grid and river-segment estimates.

## Run the example

Extract all files into one directory. In that directory, run the following commands in a Python environment (tested with Python 3.14).

```shell
python -m pip install numpy==2.4.6 pandas==3.0.3
python Turbidity_Retrieval.py
```

Compare the generated `predictions.csv` with `Expected_Predictions.csv`. The 12 rows of `Synthetic_Reflectance.csv` interpolate between two illustrative spectra. They contain no measured turbidity or station observations. This example checks software operation only.

## Apply the model

```shell
python Turbidity_Retrieval.py --input my_reflectance.csv --out my_predictions.csv
```

Use a CSV with the nine column names in the example. Each row represents one screened water spectrum. Supply dimensionless Sentinel-2 MSI Level-2A surface reflectance as decimal fractions. Divide scaled integers by 10,000 once. Apply the image screening, alignment and water masking in Section 2.3 before prediction. Output rows follow input order, starting at 1. Use a new output filename to avoid overwriting existing files.

`Turbidity_Model.json` stores the prediction trees of the residual-adjusted two-stage LightGBM framework fitted to all 825 matchups. The script constructs 16 spectral predictors, applies a random forest gate and combines the two regression estimates on the log scale. The high-branch correction is clipped to +/-0.30. Predictions are returned in NTU. The script is intended for tabular inference.

## Data access and scope

The original monitoring records and satellite matchups are restricted and are excluded from this release. Please contact the corresponding author about access conditions. Reproducing training and validation requires those data. The fitted model supports inference only.

The two workbooks provide processed estimates for further analysis. Missing values represent unavailable estimates. Data sources and processing are described in Table S4 and Supplementary Texts S1-S7.

## Grid data

Join the worksheets in `Grid_Turbidity_Environment.xlsx` by `grid_id`. Each annual estimate is the pooled median of valid pixel-month observations. `Annual_turbidity` covers 2,483 cells during 2017–2025. The 35 cells coded `OUTSIDE_HGZ` have no zone assignment. Exclude them from zonal comparisons. Regional trends use 2,275 cells with at least seven valid years. The fixed-grid sensitivity analysis uses 917 with all nine. Use calendar years for Theil–Sen slopes. The regional median slope is −0.393 NTU/yr. For the multiyear regional map, average valid annual estimates.

`Spatial_2019_2024` uses the median of six annual estimates for the 2,182 cells flagged `M7 = 1`. Elevation is static and impervious cover represents 2022. `Annual_factors` contains the union of the primary and extended samples (2,187 cells). Use `M7 = 1` for 2019–2024 and 2019–2023. Use `Extended = 1` for 2017–2024 (908 cells) and omit precipitation. For Table S22, transform turbidity and discharge using ln(1 + x), remove grid and year effects and standardize the residuals.

## River segments

`Segment_ID` identifies a fixed reach with a target maximum length of 2 km. Annual turbidity is the unweighted mean of at least three monthly estimates. The pooled 90th percentile of 155,169 segment-year estimates is 64.05484155226269 NTU. Count an exceedance only when annual turbidity exceeds the full-precision threshold.

Apply the following rules in order to the 2019–2025 records in `River_Segment_Turbidity.xlsx`. Early years are 2019–2021 and late years are 2023–2025. Include 2022 in the seven-year count and slope.

| Code | Rule | Segments |
| --- | --- | ---: |
| PH | Exceedances in at least four of seven years, consecutive or otherwise | 2,057 |
| ImpH | At least two early, at most one late, none in 2025 and negative slope | 745 |
| EmH | At most one early, at least two late, exceedance in 2025 and positive slope | 18 |
| IntH | Remaining segments with any exceedance | 1,397 |
| NoP90 | No exceedance | 17,950 |

EverH combines the first four classes (4,217 segments). Percentages use segment counts without length or discharge weighting.

## Hydrogeomorphic zones

| Code | Study-specific name |
| --- | --- |
| HGZ1 | Lower Yangtze River System |
| HGZ2 | Taihu–Huangpu Plain River Network |
| HGZ3 | Hangzhou–Jiaxing–Huzhou Plain River Network |
| HGZ4 | Qiantang River Basin |
| HGZ5 | Mountainous and Coastal Rivers of Zhejiang |
| HGZ6 | Huai–Yishusi River Systems and Northern Plains |
