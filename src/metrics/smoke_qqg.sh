#!/bin/bash
# Smoke re-run (make smoke): the whole chain of the final structured test table for Quisoquipina (QQG, its single COSIPY teacher member 123),
# re-run from scratch in a SEPARATE workspace with the data release only (nothing of results/core is staged except two inputs, see below):
#   10 LHS starts x {Oerlemans annual student, LUPI L1 / L2 / L2_annual, teacher-phase fits (c1 free), teacher-phase fits with physical c1}
#   + DD / PDD calibrated on the teacher (ti_teacher.py) + ML1 / ML2 with 2 seeds
#   -> lupi_phase_summary.py -> multistart_compare.py (best of 10) -> dasc_test_structured.py QQG
# then src/metrics/smoke_compare.py: max |difference| of every regenerated table vs the delivered copy in results/core (QQG rows).
# Staged from results/core (they are inputs computed from data NOT in the data release):
#   c1_phys/c1_phys.csv       physical c1 per glacier (src/training/c1_phys.py reads the COSIPY AWS point input files)
#   student/student_criteria.csv   criteria thresholds over ALL glaciers (multistart_compare.py reads it; not used by the best-of-10 choice)
# Env: REPO_ROOT, DATA1, DATA2 (unpacked data releases), SMOKE_WS (workspace, created), NPROC (parallel 1-core tasks, default 8).
set -u
: "${REPO_ROOT:?}" "${DATA1:?}" "${DATA2:?}" "${SMOKE_WS:?}"
NPROC=${NPROC:-8}
cd "$REPO_ROOT"
export gia_root=$SMOKE_WS/gia_root cosipy_v8=$SMOKE_WS/cosipy_v8
export TEACHER_DAILY_DIR=$gia_root/cosipy_daily_fullprec MEMBER_PARAMS_CSV=$DATA1/cosipy/member_parameters_v21.csv
export PYTHONPATH="$REPO_ROOT/src:$REPO_ROOT/src/models:$REPO_ROOT/src/training:$REPO_ROOT/src/metrics" PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONWARNINGS=ignore
L=$SMOKE_WS/logs; mkdir -p "$L"
t0=$(date +%s); echo "smoke QQG start $(date)"
python -u src/make_workspace.py "$DATA1" "$DATA2" "$gia_root" "$cosipy_v8" || exit 1
python -u src/stage_results.py --only "c1_phys/c1_phys.csv" "student/student_criteria.csv" || exit 1
C1=$gia_root/model_v8_dev/m2/seb/c1_phys/c1_phys.csv
S=$(python -c "import p2config; print(' '.join(map(str, p2config.seeds()['structured_starts'])))")
T=$SMOKE_WS/tasks.txt; : > "$T"
for s in $S; do
  if [ "$s" = 20261210 ]; then st=configs/detail/student_oerlemans.yaml; lu=configs/detail/lupi.yaml; else st=configs/detail/multistart/student_oerlemans_s$s.yaml; lu=configs/detail/multistart/lupi_s$s.yaml; fi
  echo "P2_MEMBERS=QQG:123 python -u src/training/student_oerlemans.py $st > $L/st_$s.log 2>&1" >> "$T"
  echo "P2_MEMBERS=QQG:123 python -u src/training/lupi.py $lu > $L/lu_$s.log 2>&1" >> "$T"
  echo "python -u src/training/lupi_phase.py $lu QQG > $L/ph_$s.log 2>&1" >> "$T"
  echo "python -u src/training/lupi_phase.py $lu QQG $C1 > $L/phc1_$s.log 2>&1" >> "$T"
done
echo "P2_MEMBERS=QQG:123 python -u src/training/ti_teacher.py > $L/ti_teacher.log 2>&1" >> "$T"
for net in ML1 ML2; do
  echo "ML_STOP=train15n ML_FULL=1 ML_HIST=1 ML_OUT=$gia_root/test_ml ML_SEEDS=20261210,20261211 python -u src/models/ml_student_v3.py QQG 123 $net main 300 > $L/ml_$net.log 2>&1" >> "$T"
done
xargs -P "$NPROC" -I{} bash -c '{}; echo "exit $? :: {}" | cut -c1-150' < "$T" | tee "$L/tasks_exit.txt"
fail=$(grep -vc "^exit 0 " "$L/tasks_exit.txt")
python -u src/metrics/lupi_phase_summary.py > "$L/lupi_phase_summary.log" 2>&1 || { echo "FAIL lupi_phase_summary"; fail=$((fail+1)); }
python -u src/training/multistart_compare.py > "$L/multistart_compare.log" 2>&1 || { echo "FAIL multistart_compare"; fail=$((fail+1)); }
python -u src/metrics/dasc_test_structured.py QQG > "$L/test_structured.log" 2>&1 || { echo "FAIL dasc_test_structured"; fail=$((fail+1)); }
echo "smoke QQG: $fail failed steps; wall $(( $(date +%s) - t0 )) s"
python -u src/metrics/smoke_compare.py "$SMOKE_WS" || fail=$((fail+1))
exit $fail
