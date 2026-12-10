# Code for: Do men and women share the same map of elevated blood pressure? District screening data from South Korea

Analysis code for a district-level (229 si-gun-gu, 2019–2024) Bayesian spatio-temporal study comparing the maps of screening-measured elevated blood pressure (systolic ≥130 or diastolic ≥85 mmHg) in men and women and the association of area characteristics with each.

This repository contains **code only**. No raw data, processed panels, boundary files, adjacency graphs, model outputs or result tables are included. All inputs are public and can be downloaded from the sources below.

## Contents
- `code/00_build_graph.R` – builds the district index (`kit/area_map_229.csv`) and the adjacency graph (`kit/graph_593.graph`) from a public boundary file.
- `code/01_build_outcome.py` – builds outcome counts, denominators and indirectly standardised expected counts (sex × 15 age bands) from the National Health Insurance Service health screening yearbook tables.
- `code/region_map_snippet.py` – maps yearbook rows to the fixed 229-district frame (executed inside `01_build_outcome.py`).
- `code/02_covariates.py` – checks covariate cell status, missingness and variance inflation.
- `code/03_spec_to_kit.py` – builds the analysis panel, the model list and the kit inputs (`panel.csv`, `models.csv`, `config.json`).
- `code/04_descriptive_sex.py` – male/female standardised ratios, Spearman correlation, quintile cross-tabulation, top-20% overlap.
- `code/05_figures.R` – maps and coefficient plot.
- `kit/` – fitting kit: `kit_prepare.py` (freezes inputs), `kit_drive.py` (runs `kit_fit.R` once per model with R-INLA), `kit_check.py`, `kit_summary.py`, shared helpers `kit_common.py` and Knorr-Held constraints `kit_kh.R`.
- `spec/models.csv`, `spec/config.json` – the model list (58 models) and kit configuration used for the published analysis.
- `DICTIONARY.md` – English data dictionary for Korean labels, messages, folder and file names, and the output map.

## Repository layout and analysis stages
| Folder | Stage of the analysis | Files |
|---|---|---|
| `code/` | Input preparation and description: adjacency graph, outcome and expected counts, covariate checks, analysis panel and model list, descriptive comparison of men and women, figures | `00_build_graph.R`, `01_build_outcome.py`, `region_map_snippet.py`, `02_covariates.py`, `03_spec_to_kit.py`, `04_descriptive_sex.py`, `05_figures.R` |
| `kit/` | Model fitting and tabulation: freezing inputs, fitting each model with R-INLA, checking every fit, summary tables | `kit_prepare.py`, `kit_drive.py`, `kit_fit.R`, `kit_kh.R`, `kit_check.py`, `kit_summary.py`, `kit_common.py` |
| `spec/` | Analysis specification read by the kit: model list and configuration (main model, variables, robustness criteria, group denominators) | `models.csv`, `config.json` |

The scripts in `code/` are the analysis scripts used for the paper, adapted to the `data/` layout below (input and output paths, a few column and file names, English comments and notes). `spec/models.csv` is byte-identical to the model list used for the paper; `spec/config.json` differs from the paper's configuration only in the project label field.

## Data sources (public, not redistributed)
- National Health Insurance Service, National Health Screening Statistical Yearbook: district × sex metabolic syndrome risk factor table and national sex × age tables (KOSIS DT_35007_N137, N138, N139).
- Resident population by sex and 5-year age group for the 229 districts (KOSIS, resident registration population).
- District covariates from Statistics Korea, the Korea Community Health Survey and Ministry of Culture, Sports and Tourism public statistics.
- A public si-gun-gu boundary polygon file covering the 229-district frame (for example Statistics Korea SGIS administrative boundaries, dissolved to the 229 districts), with a `sigungu_cd` column.

## Expected input layout
```
data/raw/DT_35007_N138.csv                  district x sex yearbook table (KOSIS long format)
data/raw/DT_35007_N139_national_long.csv    national sex x age table
data/raw/N139_json/<year>.json              KOSIS API responses for N139, 2019-2024
data/raw/DT_35007_N137_official_data.json   national summary table
data/common/district_codes_229.csv          sigungu_cd, key ("province|district"), region group
data/common/population_sex_age_229.csv      t (sigungu_cd), year, sex, 5-year age columns
data/covariates/covariates.csv              district-year covariates (column names as in code/02_covariates.py)
data/covariates/covariate_cell_status.csv   sigungu_cd, year, variable, flag
data/boundary/final.shp                     boundary file (or set ST_SHP)
```
The SHA-256 prefixes asserted in the scripts identify the exact input files used for the paper; remove an assert if you use a newer download.

## Adjacency graph
The adjacency graph is not distributed. `code/00_build_graph.R` rebuilds it: two districts are neighbours if their polygons intersect (`sf::st_intersects`), and each district without a neighbour (the island districts Ongjin, Wando, Jindo, Geoje, Namhae and Ulleung) is linked to the district with the nearest centroid. Node *i* is row *i* of the boundary file sorted by `sigungu_cd`. The result has 229 nodes, 593 edges and two connected components (227 mainland and connected-island districts, and the 2 districts of Jeju Island); the graph used in the paper has SHA-256 `8eaecb43a32c724b6a3e8713572fc89e562f4dcc22200552ce5085497dd5edef`.

## Run order (from the project root)
```sh
export ST_SHP=data/boundary/final.shp
Rscript code/00_build_graph.R                 # kit/area_map_229.csv, kit/graph_593.graph
python3 code/01_build_outcome.py              # data/derived/outcome_denominator_E_2019_2024.csv
python3 code/02_covariates.py                 # data/derived/covariates_2019_2024.csv
python3 code/03_spec_to_kit.py                # panel.csv, models.csv, config.json (+ copies of area map and graph)
python3 -I kit/kit_prepare.py .               # freezes lists and writes 00_SHA256_적합전.txt (pre-fit hash list)

# each fitting stage needs a permission line in 목록/허용.txt (lists/allow.txt)
echo "first $(shasum -a 256 00_SHA256_적합전.txt | cut -d' ' -f1)" >> 목록/허용.txt
python3 -I kit/kit_drive.py . first           # fits the main model only
python3 -I kit/kit_check.py . shape           # shows the number of hyperparameters of the first fit
python3 -I kit/kit_check.py . freeze <n>      # freezes the output structure
echo "all $(shasum -a 256 00_SHA256_적합전.txt | cut -d' ' -f1) $(shasum -a 256 목록/출력구조_고정.json | cut -d' ' -f1)" >> 목록/허용.txt
python3 -I kit/kit_drive.py . all             # fits the remaining 57 models, one R process at a time
python3 -I kit/kit_check.py . complete        # checks every result and writes 기록/완료.json
echo "summary $(shasum -a 256 기록/완료.json | cut -d' ' -f1)" >> 목록/허용.txt
python3 -I kit/kit_summary.py .               # tables in 요약/ (summary/)

python3 code/04_descriptive_sex.py            # data/derived/descriptive/
Rscript code/05_figures.R                     # figures/Figure1_maps.png, figures/Figure2_coefficients.png
```
The full model list takes several hours on one core (INLA is run single-threaded for reproducibility).

## Software
Versions used for the published analysis:
- Python 3.9.6, pandas 2.3.3, NumPy 2.0.2, SciPy 1.13.1
- R 4.6.0, INLA 25.10.19, Matrix 1.7.5, sf 1.1.1, ggplot2 4.0.3, patchwork 1.3.2

Version checks: `python3 --version`, `R --version`, `R -e 'packageVersion("INLA")'`.

Newer INLA may shift DIC/WAIC a few points without changing any IRR.

## How to cite
Kim S. Code for: Do men and women share the same map of elevated blood pressure? District screening data from South Korea (version 1.0.3). Zenodo. https://doi.org/10.5281/zenodo.25000493

The DOI above always resolves to the latest version; version-specific DOIs are listed on the Zenodo record. See also `CITATION.cff`.

## Licence
MIT (see `LICENSE`).
