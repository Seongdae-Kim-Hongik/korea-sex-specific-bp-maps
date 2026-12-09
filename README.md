# Sex-specific district maps of screening-measured elevated blood pressure, South Korea 2019–2024

Analysis code for a district-level (229 si-gun-gu, 2019–2024) Bayesian spatio-temporal study comparing the maps of screening-measured elevated blood pressure (systolic ≥130 or diastolic ≥85 mmHg) in men and women and the association of area characteristics with each.

This repository contains **code only**. No raw data, processed panels, model outputs or result tables are included.

## Contents
- `code/01_build_outcome.py` – builds outcome counts, denominators and indirectly standardised expected counts (sex × 15 age bands) from the National Health Insurance Service health screening yearbook tables.
- `code/region_map_snippet.py` – maps yearbook rows to the fixed 229-district frame.
- `code/02_covariates.py` – checks covariate cell status, missingness and variance inflation.
- `code/03_spec_to_kit.py` – builds the analysis panel, the model list (`spec/models.csv`) and the kit configuration (`spec/config.json`).
- `code/04_descriptive_sex.py` – male/female standardised ratios, Spearman correlation, quintile cross-tabulation, top-20% overlap.
- `code/05_figures.R` – maps and coefficient plot.
- `kit/` – fitting kit: `kit_prepare.py`, `kit_drive.py` (runs `kit_fit.R` once per model with R-INLA), `kit_check.py`, `kit_summary.py`; `graph_593.graph` is the district adjacency graph.

## Data sources (public, not redistributed)
- National Health Insurance Service, National Health Screening Statistical Yearbook, district × sex metabolic syndrome risk factor tables and national sex × age tables (KOSIS DT_35007 series).
- Resident population by sex and age (KOSIS).
- District covariates from Statistics Korea, Korea Community Health Survey and Ministry of Culture, Sports and Tourism public statistics.

Place the downloaded files under `data/` following the paths in the scripts.

## Software
Python 3 (pandas, scipy); R 4.x with INLA, sf, ggplot2, patchwork.

## Licence
MIT
