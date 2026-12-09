# Data dictionary and output map (English)

The source tables are Korean (KOSIS), so some string literals in the code are Korean data labels that must match the downloaded files. The fitting kit also writes Korean folder names, file names and messages. This file gives the English meaning of each.

## Korean data labels used as literals
| Korean | English | Where |
|---|---|---|
| 남자 / 여자 / 합계 | men / women / total (sex) | `01_build_outcome.py` |
| 계, 전국 | total, national | `01_build_outcome.py`, `region_map_snippet.py` |
| 인원 / 비율 | count / rate (%) | `01_build_outcome.py` |
| 수검자수 | number screened (C001, denominator) | `01_build_outcome.py` |
| 높은혈압 | elevated blood pressure (C002, numerator) | `01_build_outcome.py` |
| 19세이하 / 85세이상 / 세 / ~ | aged ≤19 / aged ≥85 / years / age range | `01_build_outcome.py` |
| 일반구 | non-autonomous ward of a large city (summed to its city) | `01_build_outcome.py`, `region_map_snippet.py` |
| 시군구 | district (si-gun-gu) | `01_build_outcome.py`, `region_map_snippet.py` |
| 청원 / 시도 모름 | Cheongwon-gun (merged into Cheongju) / province unknown | `region_map_snippet.py` |
| 서울시, 경기도 … (SH, CITY, OLD) | province and city names used to match yearbook rows; OLD maps former district names to current ones | `region_map_snippet.py` |
| 창원, 청주, 세종, 제주시, 서귀포, 부천, 군위 | Changwon, Cheongju, Sejong, Jeju-si, Seogwipo, Bucheon, Gunwi (spot checks for boundary changes) | `01_build_outcome.py`, `03_spec_to_kit.py` |
| 관측 … / 보간 … | covariate cell flag: observed / interpolated | `02_covariates.py`, `03_spec_to_kit.py` |

## Model roles (column `role` in `spec/models.csv`)
| Korean | English |
|---|---|
| 주모형 | main model |
| 비교용 우도 | comparison likelihood (Poisson, binomial, beta-binomial; failure is recorded and the run continues) |
| 구조 | alternative spatio-temporal structure |
| 민감도 | sensitivity analysis |
| 대안 | alternative specification |
| 음성대조 | negative-control exposure |

## Kit folders and files (written in the project root)
| Korean | English | Content |
|---|---|---|
| `00_SHA256_적합전.txt` | pre-fit SHA-256 list | hashes of all frozen inputs |
| `목록/` | lists | frozen lists |
| `목록/고정_모형.csv` | frozen model list | |
| `목록/고정_서명.csv` | frozen input signatures | rows and terms per model |
| `목록/고정_분모.csv` | frozen group denominators | |
| `목록/출력구조_고정.json` | frozen output structure | from the first fit |
| `목록/허용.txt` | permission lines | `first <hash>`, `all <hash> <hash>`, `summary <hash>` |
| `결과/<model id>/` | results | `status.json`, `시작.json` (start record), `model.rds`, `fixed.csv`, `fit.csv`, `shape.json`, `cpo.csv`, `inla_stdout.txt`, `warnings.txt` |
| `기록/` | logs | `log_first.txt`, `log_all.txt`, `완료.json` (completion record), `잠금_<stage>/종료코드` (lock folder / exit code) |
| `요약/` | summary | see output map |

## Output map
| File | Content |
|---|---|
| `data/derived/national_totals_check.csv` | district sums vs national and province totals |
| `data/derived/outcome_denominator_E_2019_2024.csv` | counts, screened denominators and expected counts (E_std, E_m, E_f, E_age, E_std_15_19, E_crude) per district-year |
| `data/derived/abrupt_change_flags.csv` | district-years with abrupt rate or count changes |
| `data/derived/covariate_cell_status_summary.csv`, `covariates_2019_2024.csv` | covariate checks and panel |
| `data/derived/panel_2019_2024.csv`, `model_list.csv`, `group_denominators.csv`, `max_vif_by_model.csv` | analysis panel and model specification |
| `panel.csv`, `models.csv`, `config.json` | kit inputs |
| `요약/주모형.csv` | main-model coefficients (log scale and IRR, 95% credible interval) |
| `요약/모형별_계수.csv` | coefficients of every model |
| `요약/강건성_개수.csv` | robustness counts per variable and model group (해당 없음 = not applicable) |
| `요약/적합도_전체.csv` | WAIC, effective parameters and fit status of every model (성공 = success, 적합 실패 = fit failed) |
| `요약/비교용우도.csv` | main model vs comparison likelihoods |
| `요약/예측점검_CPO_PIT.csv` | CPO and PIT checks |
| `data/derived/descriptive/` | district SIR (2019–2024 pooled), quintile cross-table, national rate by year, summary text |
| `figures/` | Figure 1 (maps), Figure 2 (scatter and coefficients), map values |

## Kit exit codes
| Code | Meaning |
|---|---|
| 0 | finished normally |
| 20 | comparison-likelihood model failed (recorded, run continues) |
| 90 | stage already run (lock folder exists) |
| 91 | input, row, hash, thread or mode-record problem |
| 92 | model failure |
| 93 | configuration error |
| 94 | results folder not in the expected state |
| 95 | hash mismatch |
| 96 | R process count, load or disk check |
| 97 | check failed |
| 98 | permission line missing |
| 99 | R ended abnormally |

Kit messages are printed in Korean; each names the check that failed (for example 해시가 다름 = hash differs, 허용 기록이 없음 = permission line missing, 결과 없음 = result missing).
