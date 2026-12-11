# SEB_PROJECT2 — teaching cheap glacier models with a physical teacher (DASC 6354)

## The story
1. **COSIPY** (release 2.0.3) is a complete surface energy and mass balance model, but costly: 84 accepted GLUE members on 7 tropical
   Andean glaciers need thousands of core-hours (`notebooks/07`).
2. Calibrated on mass balance, COSIPY **compensates**: albedo, surface temperature and the energy partition fail against the station
   observations in the tropics, and the right balance comes from wrong processes (`notebooks/02`).
3. **TropSEB** changes those processes one by one; the process ablation shows what each change brings (`notebooks/03`).
4. Processes and balance are **validated against observations** (WGMS annual balance, AWS albedo and surface temperature) (`notebooks/02`, `03`).
5. The physical models become **teachers of cheap students**: structured energy-balance students, degree-day / PDD, MBM, neural networks
   and black boxes, all seeing only T and P (`notebooks/04`).
6. **KD with outputs** (the student mimics the teacher's balance, albedo, snow cover) vs the **student with climate** (KD + a forcing
   network that rebuilds the station climate from T and P) — does the student invent the climate? (`notebooks/05`)
7. **Does the climate student hold** at +2, +3, +4 °C and P ±20 %? (`notebooks/06`)
8. Black boxes and the benchmark models of the earlier study are reported as a **response relative to COSIPY** in their own window (`notebooks/04`).
9. **Limitations:** one teacher per member, short observed records, YAN data used with permission, test opened once (no refit after).

## Glossary
- **phase mass shift**: the mass of precipitation that changes from snow to rain at +2 K (m w.e. a⁻¹ and share of ΔSMB(+2 K));
  `results/supplement/dSMB_partition_snow_vs_melt.csv`, table T04_13.
- **total phase effect in the student**: the student's response when +2 K is applied only in its snow fraction; it includes the albedo
  feedback, so it is larger than the phase mass shift; `results/blackbox_models/summary_c_decomposition.csv` (rows "phase only"), table T04_14.
- **phaseT**: structured-student variants that use the rain-snow partition of each teacher member (a fit setting, not an effect).
- **selected member**: the COSIPY member per glacier of `configs/selected_members.yaml` (used wherever a single member appears).
- **response relative to COSIPY**: ΔSMB(+2 K) of a model divided by that of COSIPY in the same window (study-1 window for the earlier benchmark models); not an error.

## Layout
```
README.md  environment.yml  conda-lock.yml  Makefile
configs/    teacher.yaml students.yaml kd.yaml kd_forcing.yaml scenarios.yaml ablation.yaml (+ paths, seeds, determinism; detail/ = script settings)
src/        nbtools.py and the path / config helpers; models/ (student cores, networks); training/ (fitting the students); metrics/ (evaluation, checks)
notebooks/  01_data 02_cosipy_compensation 03_tropseb 04_students_no_climate 05_students_climate 06_scenarios 07_cost_compression
results/    core/ (delivered per-seed results and summaries of the students, with FILES.csv + MD5SUMS.txt), one folder per experiment, tables/ (one CSV per manuscript table),
            exploratory/ (classic KD 3b / 3c: exploratory, not part of the manuscript)
figures/    final PNGs (written by the notebooks)
reports/    the manuscript figures (PNG) and the author's figure scripts; the manuscript itself is not included (in preparation)
```
No fixed paths in `src/`: machine paths come from the environment (`configs/paths.yaml` reads `gia_root`, `cosipy_v8`; the Makefile sets them).

## Which notebook makes each figure and table
Provisional names `F<notebook>_<k>` / `T<notebook>_<k>` until the manuscript numbering is fixed; `make fig_F04_1`, `make table_T04_1`.

| notebook | figures | tables |
|---|---|---|
| 01_data | F01_1 splits, F01_2 example window | T01_1 glaciers and splits, T01_2 forcing statistics, T01_3 measured fraction, T01_4 teacher daily SMB, T01_5 leakage checks |
| 02_cosipy_compensation | F02_1 compensation | T02_1 GLUE members, T02_2 annual MB vs WGMS, T02_3 albedo vs AWS (AWS HRU, 11–14 h), T02_3b glacier-scale albedo (not comparable with the AWS), T02_4 point processes SG, T02_5 energy partition SG, T02_6 compensation, T02_7 wrong surface state (observed snow vs model ice) |
| 03_tropseb | F03_1 process ablation | T03_1 process ablation, T03_2 accepted members, T03_1b ablation per glacier, T03_3 point TropSEB vs COSIPY, T03_4 variants, T03_5 TropSEB vs COSIPY per glacier, T03_6 leave-one-year-out |
| 04_students_no_climate | F04_1 warming-response ratio, F04_2 permutation importance | T04_1 warming response, T04_2 test vs teacher, T04_3 over starts, T04_4 networks, T04_5 regularization ablation, T04_6 MBM, T04_7 no-teacher baseline, T04_8 KD vs no KD, T04_9 permutation importance, T04_10–11 integrated gradients (AG, QQG, SG), T04_12 benchmark (study-1 window), T04_13 phase mass shift, T04_14 total phase effect in the student, T04_15 students of the TropSEB teacher |
| 05_students_climate | (pending) | T05_1 KD weight, T05_2 climate student per glacier, T05_3 does it invent the climate, T05_4 forcing bias, T05_5 balance gradient, T05_6 forcing attribution, T05_7–8 COSIPY driven by ForcingNet, T05_10 seed spread; classic KD (3b / 3c) only in an exploratory section, not in the manuscript |
| 06_scenarios | F06_1 scenarios | T06_0 robustness summary (and per glacier), T06_1 structured, T06_2 networks, T06_3 student with climate |
| 07_cost_compression | F07_1 cost vs COSIPY | T07_1 cost, T07_2 latency, T07_3 network size, T07_4 efficiency |

Every cell that produces a manuscript number prints it with the table or figure name (`[T04_1_warming_response] ...`).

## Reproduce from GitHub
Linux x86-64, conda (tested with conda 24.1.2), about 10 GB free disk; CPU only (no GPU needed for `make reproduce`).
```bash
git clone https://github.com/gbotetano/SEB_PROJECT2.git
cd SEB_PROJECT2
# environment: exact conda build from the explicit lock, then the pip-only packages of environment.yml without dependency resolution
conda create -y -n dasc6354-project --file conda-lock.yml
conda activate dasc6354-project
python -c "import yaml; [print(x) for d in yaml.safe_load(open('environment.yml'))['dependencies'] if isinstance(d, dict) for x in d['pip']]" > pip-lock.txt
pip install --no-deps -r pip-lock.txt            # torch 2.15.0+cu132 and the CUDA wheels; --no-deps is required
#   (the three lines above = make env)
make env_check                                     # prints OS, CPU, Python, packages, torch, CUDA, cuDNN, GPU
make data                                          # downloads the 4 release zips into data/, verifies md5, unpacks
make reproduce NPROC=16                            # data + workspace + checks + smoke + notebooks + report
make notebooks                                     # (again, alone) the 7 notebooks, end to end
```
Release assets (`https://github.com/gbotetano/SEB_PROJECT2/releases/download/v2.0/<file>`; md5 in `MD5SUMS_assets.txt` of the release):

| asset | content | md5 |
|---|---|---|
| `data_release_SEB_PROJECT.zip` (1.22 GB) | reconstructed forcing, splits, observations, COSIPY / TropSEB / DD-PDD outputs (same file as gbotetano/SEB_PROJECT v1.0, documented fallback URL in `src/nbtools.py`) | 4b7b853eec8b958f5233519e11733e7a |
| `data_release_SEB_PROJECT_part2.zip` (212 MB) | HRU forcing, COSIPY daily member outputs at full precision, annual splits, alpha_ice | 1e6bfa3ca6a39652d4e44fe7b7e58e48 |
| `weights_SEB_PROJECT2.zip` (25 MB) | saved weights: ML1 / ML2 (1680), multi-glacier LSTM (70), ForcingNet (60) | in `MD5SUMS_assets.txt` |
| `results_large_SEB_PROJECT2.zip` | point and hourly model series (CSV.gz, daily series) | in `MD5SUMS_assets.txt` |

What `make reproduce` does:
- `make workspace`: links the data into `workspace/` and stages `results/core/`.
- `make checks`: regenerates every delivered table that can be rebuilt from the data release and the per-seed results (`configs/detail/reproduce.yaml`) and compares it (max |difference|).
- `make smoke`: re-runs from scratch the whole chain of the final structured test table for QQG (10 LHS starts, LUPI variants, DD / PDD, ML1 / ML2 with 2 seeds, best of 10, test metrics) and compares every table.
- `make notebooks`: runs the 7 notebooks (minutes, CPU; they read only `results/`).
- Heavy training is not part of `make reproduce`: `make train_structured`, `train_networks`, `train_ablation` (CPU nodes), `train_ml_multi`, `train_forcingnet` (GPU).

## Software and hardware
| item | version |
|---|---|
| OS | Red Hat Enterprise Linux 9.8 (kernel 5.14.0) |
| Python | 3.11.18 |
| PyTorch | 2.15.0+cu132 |
| CUDA (torch.version.cuda) | 13.2 |
| cuDNN (torch.backends.cudnn.version()) | 92600 (9.26) |
| GPU (training runs) | NVIDIA H100 NVL, 95830 MiB (from the run logs); driver not queried (the clean test uses no GPU; torch.cuda.is_available() = False on the CPU node) |
| CPU | AMD EPYC 9334 32-Core (1 core per CPU run) |
| numpy / pandas / scipy / xarray | 2.4.6 / 3.1.1 / 1.17.1 / 2026.9.0 |

Determinism: `configs/determinism.yaml`; seeds: `configs/seeds.yaml` (20261210–20261219).

| stage | hardware | time (delivered runs) |
|---|---|---|
| COSIPY teacher (not re-run) | CPU 1 core | 63–189 core-s per glacier-year per member |
| structured students, 10 starts | 2 CPU nodes × 64 cores | ~30 min |
| DD / PDD on the teacher | CPU 1 core | 80 s |
| ML1 / ML2, 84 members × 10 seeds | 4 CPU nodes × 64 cores | ~7 min (ML1 15.5 s, ML2 0.17 s per run) |
| regularization ablation | 6 CPU-node jobs | 7–8 min each |
| multi-glacier LSTM, 70 runs | 1 GPU H100 | 21 min |
| ForcingNet, 60 runs | 1 GPU H100 | 7 min |
| environment (conda create from the lock + pip --no-deps) | 1 CPU node | 265 s |
| make reproduce (checks + smoke + notebooks) | 1 CPU node (AMD EPYC 9334), 16 cores | 959 s after the download (smoke 430 s, notebooks 2-5 s each) |

## Data and licences
From `results/course_req/g/data_sources_licences.csv`:
- WGMS AMCE (version 2026-02-10, DOI 10.5904/wgms-amce-2026-02-10) and WGMS FoG: open access under the requirement of correct citation.
- ERA5-Land hourly (Copernicus C3S / ECMWF): CC-BY-4.0. Copernicus DEM GLO-30: free licence. RGI 7.0 and 6.0 (NSIDC-0770): free and open, with citation.
- ACINN stations Artesonraju and Shallap (Univ. Innsbruck): CC BY 4.0. Fyffe et al. (2021) EIDC: Open Government Licence. Perry et al. (2026), Quelccaya (Zenodo): CC BY 4.0.
- COSIPY release 2.0.3: GNU GPL v3 (not included here; cite it).
- Not found in files (to be completed): INAIGEM outline, GLACIOCLIM Zongo stations, Yanaucsha stations (used with permission), WRF gap filling of some provider series, Hugonnet et al. (2021).

## Status (final assembly)
Result folders in `results/` (files in the repository; model series in `results_large_SEB_PROJECT2.zip`): `blackbox_models` (165), `cosipy_fn` (16), `costs_models` (3), `course_req` (58), `hcs_attribution` (4), `hourly_climate_student` (28), `loyo` (78), `mbm_student` (6), `newbest` (473), `obs_accuracy` (56), `processes_point` (11), `robustness_scen` (172), `students_tropseb` (80), `supplement` (11), `tropseb_process_ablation` (8); plus `results/core/` (delivered per-seed results of the students) and `results/tables/` (written by the notebooks).

Classic KD (3b / 3c): exploratory, not part of the manuscript; copied to `results/exploratory/kd_classic/`.

Manuscript: not included (in preparation); `reports/` holds its figures and the author's figure scripts (`reports/README.md`).

Clean-environment test (local `git clone`, new env from `conda-lock.yml` + `environment.yml`, release assets md5-checked, 1 CPU node): `make reproduce` exit 0 in 959 s (tested commit 48545c3; this commit adds only this status line; env build 87 s with the conda package cache, 265 s without; 16 cores, AMD EPYC 9334, crest node, no GPU); 28 parts; failed: 0; max |diff| (parts expected equal or rounding) = 3.3306690738754696e-16; smoke QQG: 48 tables, 0 not equal; max |diff| = 0.0; notebooks run end to end: 7 of 7.
