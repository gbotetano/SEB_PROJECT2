# reports/

**Manuscript not included (in preparation).** The main text and the supplement are not part of this repository.

This folder holds the author's figures and figure scripts of the manuscript, copied from the author's report package; nothing here is executed by
the Makefile. The notebooks write their own figures and tables (`figures/`, `results/tables/`, names `F<notebook>_<k>` / `T<notebook>_<k>`).

| folder | content |
|---|---|
| `figures/` | 18 PNG figures of the manuscript and its supplement (`fig_robustness.png`: corrected version of 2026-12-11) |
| `scripts/` | 28 figure scripts of the author (draw the figures from result CSVs; not run here; `fig_new4.py`: corrected version of 2026-12-11, LUPI L1 = "Simplified EB + KD", LUPI L2_annual = "Nine parameters, no KD") |

## Absolute paths replaced (the only change made to the author's files)
In the author's scripts, every absolute path of the author's machine (`/home/claude`) was replaced by the same path under `${gia_root}` (Python: `__import__("os").path.expandvars('${gia_root}/...')`); nothing else was changed. 58 paths in 27 files:

- `reports/scripts/f1_map_p2.py`: 1
- `reports/scripts/fig1.py`: 2
- `reports/scripts/fig2.py`: 2
- `reports/scripts/fig_concept.py`: 1
- `reports/scripts/fig_concept_teacher.py`: 1
- `reports/scripts/fig_conceptual_model.py`: 1
- `reports/scripts/fig_conceptual_v4.py`: 4
- `reports/scripts/fig_coverage.py`: 2
- `reports/scripts/fig_curves.py`: 2
- `reports/scripts/fig_daily.py`: 2
- `reports/scripts/fig_design.py`: 1
- `reports/scripts/fig_diag.py`: 2
- `reports/scripts/fig_diag_a.py`: 2
- `reports/scripts/fig_efficiency.py`: 3
- `reports/scripts/fig_glue.py`: 3
- `reports/scripts/fig_h.py`: 3
- `reports/scripts/fig_maps.py`: 2
- `reports/scripts/fig_members.py`: 2
- `reports/scripts/fig_new4.py`: 3
- `reports/scripts/fig_score.py`: 2
- `reports/scripts/fig_series.py`: 2
- `reports/scripts/fig_teacher.py`: 2
- `reports/scripts/fig_train.py`: 2
- `reports/scripts/fig_transfer_tropseb.py`: 5
- `reports/scripts/fig_tropseb_changes.py`: 2
- `reports/scripts/fig_tropseb_concept.py`: 2
- `reports/scripts/fig_why.py`: 2

Every replacement (original path -> new path):

| file | original | new |
|---|---|---|
| `reports/scripts/f1_map_p2.py` | `/home/claude/p2fig/out/p1_fig1_map_p2colors.png` | `${gia_root}/p2fig/out/p1_fig1_map_p2colors.png` |
| `reports/scripts/fig1.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig1.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig2.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig2.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_concept.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_concept_teacher.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_conceptual_model.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_conceptual_v4.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_conceptual_v4.py` | `/home/claude/dz/dasc/` | `${gia_root}/dz/dasc/` |
| `reports/scripts/fig_conceptual_v4.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_conceptual_v4.py` | `/home/claude/p1map/study 1_csv/benchmark_v8/results/export_v1/map_glaciers.csv` | `${gia_root}/p1map/study 1_csv/benchmark_v8/results/export_v1/map_glaciers.csv` |
| `reports/scripts/fig_coverage.py` | `/home/claude/ctxz/cosipy_hpc_v8/data/forzante_v8/splits_v8.csv` | `${gia_root}/ctxz/cosipy_hpc_v8/data/forzante_v8/splits_v8.csv` |
| `reports/scripts/fig_coverage.py` | `/home/claude/pm/albedo_phase/albedo_phase_days.csv` | `${gia_root}/pm/albedo_phase/albedo_phase_days.csv` |
| `reports/scripts/fig_curves.py` | `/home/claude/dz/` | `${gia_root}/dz/` |
| `reports/scripts/fig_curves.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_daily.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_daily.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_design.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_diag.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_diag.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_diag_a.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_diag_a.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_efficiency.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_efficiency.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_efficiency.py` | `/home/claude/fcsv/report2_final_csv_20261211_0438/supp_tropseb_vs_cosipy_by_glacier.csv` | `${gia_root}/fcsv/report2_final_csv_20261211_0438/supp_tropseb_vs_cosipy_by_glacier.csv` |
| `reports/scripts/fig_glue.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_glue.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_glue.py` | `/home/claude/dz/corrected_csv/teacher_dSMB_harmonized.csv` | `${gia_root}/dz/corrected_csv/teacher_dSMB_harmonized.csv` |
| `reports/scripts/fig_h.py` | `/home/claude/dz/` | `${gia_root}/dz/` |
| `reports/scripts/fig_h.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_h.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_maps.py` | `/home/claude/dz/dasc/` | `${gia_root}/dz/dasc/` |
| `reports/scripts/fig_maps.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_members.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_members.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_new4.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_new4.py` | `/home/claude/fcsv/[word]2_final_csv_20261211_0317/` (folder name with the word not allowed in this repository) | `${gia_root}/fcsv/report2_final_csv_20261211_0317/` (same folder name as in the other scripts) |
| `reports/scripts/fig_new4.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_score.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_score.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_series.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_series.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_teacher.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_teacher.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_train.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_train.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_transfer_tropseb.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_transfer_tropseb.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_transfer_tropseb.py` | `/home/claude/ctxz/model_v8_dev/m2/tropseb/out/benchmark500/equifinality_dSMB_members_main.csv` | `${gia_root}/ctxz/model_v8_dev/m2/tropseb/out/benchmark500/equifinality_dSMB_members_main.csv` |
| `reports/scripts/fig_transfer_tropseb.py` | `/home/claude/dz/dasc/P4_baseline_obs.csv` | `${gia_root}/dz/dasc/P4_baseline_obs.csv` |
| `reports/scripts/fig_transfer_tropseb.py` | `/home/claude/dz/ml_tropseb_teacher/rows/*.csv` | `${gia_root}/dz/ml_tropseb_teacher/rows/*.csv` |
| `reports/scripts/fig_tropseb_changes.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_tropseb_changes.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_tropseb_concept.py` | `/home/claude/p2fig` | `${gia_root}/p2fig` |
| `reports/scripts/fig_tropseb_concept.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
| `reports/scripts/fig_why.py` | `/home/claude/pm/` | `${gia_root}/pm/` |
| `reports/scripts/fig_why.py` | `/home/claude/p2fig/out/` | `${gia_root}/p2fig/out/` |
