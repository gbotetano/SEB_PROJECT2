# SEB_PROJECT2 (DASC 6354). make help -> every target. Main entry point: make reproduce.
SHELL := /bin/bash
.DEFAULT_GOAL := help
PY ?= python
ENV_NAME ?= dasc6354-project
# data releases (downloaded and unpacked here by make data or by notebooks/01_data.ipynb)
export SEB_DATA ?= $(CURDIR)/data
DATA1 ?= $(SEB_DATA)/data_release_SEB_PROJECT
DATA2 ?= $(SEB_DATA)/data_release_SEB_PROJECT_part2
# workspace: folder tree the scripts of src/ expect (links to the data release + copies of results/core); every regenerated file goes here
WS ?= $(CURDIR)/workspace
NPROC ?= 8
export NPROC
export gia_root := $(WS)/gia_root
export cosipy_v8 := $(WS)/cosipy_v8
export TEACHER_DAILY_DIR := $(WS)/gia_root/cosipy_daily_fullprec
export MEMBER_PARAMS_CSV := $(DATA1)/cosipy/member_parameters_v21.csv
export REPRO_DIR := $(WS)/reproduce
export PYTHONPATH := $(CURDIR)/src:$(CURDIR)/src/models:$(CURDIR)/src/training:$(CURDIR)/src/metrics
export PYTHONUNBUFFERED := 1
export PYTHONWARNINGS := ignore
export MPLBACKEND := Agg
export OMP_NUM_THREADS ?= 1
export MKL_NUM_THREADS ?= 1
NOTEBOOKS := $(sort $(wildcard notebooks/0*.ipynb))
CHECKS := $(shell PYTHONPATH=$(PYTHONPATH) $(PY) src/metrics/reproduce_table.py --list 2> /dev/null | sed 's/table_/check_/g')

.PHONY: help env env_check data workspace checks smoke notebooks report reproduce list clean_workspace \
        train_structured train_networks train_ablation train_ml_multi train_forcingnet

help:            ## this list
	@grep -E '^[a-zA-Z_%-]+:.*## ' $(MAKEFILE_LIST) | sed 's/:.*## /\t/' | expand -t 18

env:             ## conda env $(ENV_NAME) from conda-lock.yml + the pip section of environment.yml (--no-deps); PREFIX=<dir> for a prefix env
	@T=$$([ -n "$(PREFIX)" ] && echo "-p $(PREFIX)" || echo "-n $(ENV_NAME)"); \
	conda create -y $$T --file conda-lock.yml && \
	conda run $$T python -c "import yaml; [print(x) for d in yaml.safe_load(open('environment.yml'))['dependencies'] if isinstance(d, dict) for x in d['pip']]" > .pip-lock.txt && \
	conda run $$T pip install --no-deps -r .pip-lock.txt && rm -f .pip-lock.txt

env_check:       ## versions: OS, CPU, Python, packages, torch, CUDA, cuDNN, GPU
	$(PY) src/metrics/env_report.py

data:            ## download (GitHub releases), md5-check and unpack the data releases into $(SEB_DATA)
	$(PY) -c "import nbtools; print(nbtools.fetch_data().to_string(index=False))"

workspace:       ## (preprocess) link the data releases into $(WS) and stage the per-seed results of results/core
	@[ -d "$(DATA1)" ] && [ -d "$(DATA2)" ] || { echo "data releases not found in $(SEB_DATA): run make data"; exit 1; }
	$(PY) src/make_workspace.py $(DATA1) $(DATA2) $(gia_root) $(cosipy_v8)
	$(PY) src/stage_results.py

list:            ## the check groups and the notebooks
	@echo "checks: $(CHECKS)"; echo "notebooks: $(NOTEBOOKS)"

check_%:         ## regenerate one delivered table group (configs/detail/reproduce.yaml) in the workspace and compare (max |diff|)
	$(PY) src/metrics/reproduce_table.py $*

checks:          ## every check group (needs make workspace)
	@[ -n "$(CHECKS)" ] || { echo "no check group: python src/metrics/reproduce_table.py --list fails"; exit 1; }
	@rc=0; for t in $(CHECKS); do $(MAKE) --no-print-directory $$t || rc=1; done; exit $$rc

smoke:           ## from-scratch re-run of the whole QQG chain (10 starts, LUPI variants, DD / PDD, ML1 / ML2 2 seeds, test table) vs results/core
	REPO_ROOT=$(CURDIR) DATA1=$(DATA1) DATA2=$(DATA2) SMOKE_WS=$(WS)/smoke NPROC=$(NPROC) bash src/metrics/smoke_qqg.sh

notebooks:       ## execute notebooks/01..07 in place (they read results/ only; write results/tables/ and figures/)
	@rc=0; for nb in $(NOTEBOOKS); do t0=$$(date +%s); jupyter nbconvert --to notebook --execute --inplace "$$nb" > /dev/null 2>&1 \
	  && echo "OK   $$nb $$(( $$(date +%s) - t0 )) s" || { echo "FAIL $$nb"; rc=1; }; done; exit $$rc

nb_%:            ## execute one notebook: make nb_04 -> notebooks/04_*.ipynb
	jupyter nbconvert --to notebook --execute --inplace notebooks/$*_*.ipynb

fig_%:           ## one figure: make fig_F04_1 runs the notebook that makes figures/F04_1_*.png (notebook = the two digits after F)
	$(MAKE) --no-print-directory nb_$$(echo $* | sed -E 's/^F?([0-9]{2}).*/\1/')
	@ls figures/$*_*.png 2> /dev/null || true

table_%:         ## one table: make table_T04_1 runs the notebook that writes results/tables/T04_1_*.csv
	$(MAKE) --no-print-directory nb_$$(echo $* | sed -E 's/^T?([0-9]{2}).*/\1/')
	@ls results/tables/$*_*.csv 2> /dev/null || true

report:          ## summary of checks + smoke: $(WS)/reproduce/REPRODUCE_REPORT.csv
	$(PY) src/metrics/reproduce_report.py $(WS)

reproduce:       ## data + workspace + checks + smoke + notebooks + report (CPU only; ~20 min with NPROC=16 after the download)
	@t0=$$(date +%s); rc=0; \
	$(MAKE) --no-print-directory data || exit 1; \
	$(MAKE) --no-print-directory workspace || exit 1; \
	$(MAKE) --no-print-directory checks || rc=1; \
	$(MAKE) --no-print-directory smoke || rc=1; \
	$(MAKE) --no-print-directory notebooks || rc=1; \
	$(MAKE) --no-print-directory report || rc=1; \
	echo "make reproduce: exit $$rc, wall $$(( $$(date +%s) - t0 )) s"; exit $$rc

# ---------------- heavy training (not part of make reproduce; run inside a SLURM allocation, NPROC = cores; outputs go to the workspace)
CODES := ZON AG SG YAN QQG QIC ANT
SEEDS = $$($(PY) -c "import p2config; print(','.join(map(str, p2config.seeds()['$(1)'])))")
MEMBERS = $(PY) -c "import pandas as pd, os; m = pd.read_csv(os.environ['gia_root'] + '/benchmark_v8/results/cosipy_hru_T2_members_v21.csv'); [print(c, k) for c, k in zip(m.code, m.member)]"
RUN = xargs -P $(NPROC) -I{} bash -c '{} > /dev/null 2>&1 && echo "OK {}" || echo "FAIL {}"'

train_structured: ## structured students, LUPI, teacher rain-snow partition (phaseT) and physical c1 variants, 10 LHS starts, all members (~2 CPU nodes x 30 min), then DD / PDD and best of 10
	@for s in $$($(PY) -c "import p2config; print(' '.join(map(str, p2config.seeds()['structured_starts'])))"); do \
	  if [ $$s = 20261210 ]; then st=configs/detail/student_oerlemans.yaml; lu=configs/detail/lupi.yaml; \
	  else st=configs/detail/multistart/student_oerlemans_s$$s.yaml; lu=configs/detail/multistart/lupi_s$$s.yaml; fi; \
	  echo "python -u src/training/student_oerlemans.py $$st"; echo "python -u src/training/lupi.py $$lu"; \
	  for c in $(CODES); do echo "python -u src/training/lupi_phase.py $$lu $$c"; echo "python -u src/training/lupi_phase.py $$lu $$c results/core/c1_phys/c1_phys.csv"; done; \
	done | $(RUN)
	$(PY) src/training/ti_teacher.py && $(PY) src/metrics/lupi_phase_summary.py && $(PY) src/training/multistart_compare.py

train_networks:  ## ML1 / ML2 final configuration (P0b), 84 members x 10 seeds, 1-core tasks (~4 CPU nodes x 7 min); ML_SAVEWEIGHTS=1 saves weights
	@S=$(call SEEDS,ml_reported); $(MEMBERS) | while read c m; do for net in ML1 ML2; do \
	  echo "ML_STOP=train15n ML_FULL=1 ML_HIST=1 ML_SEEDS=$$S python -u src/models/ml_student_v3.py $$c $$m $$net main 300"; done; done | $(RUN)

train_ablation:  ## regularization ablation (configs/ablation.yaml): 3 variants x ML1 / ML2 x 84 members x 10 seeds, then the summary
	@S=$(call SEEDS,ml_reported); O=$(gia_root)/model_v8_dev/m2/seb/ablation_reg; $(MEMBERS) | while read c m; do for net in ML1 ML2; do \
	  echo "ML_STOP=train15n ML_DROPOUT=0.2 ML_OUT=$$O/$${net}_drop02 ML_SEEDS=$$S python -u src/models/ml_student_v3.py $$c $$m $$net main 300"; \
	  echo "ML_STOP=train15n ML_WD=0.0001 ML_OUT=$$O/$${net}_wd1e4 ML_SEEDS=$$S python -u src/models/ml_student_v3.py $$c $$m $$net main 300"; \
	  echo "ML_STOP=train15n ML_DROPOUT=0.2 ML_WD=0.0001 ML_OUT=$$O/$${net}_both ML_SEEDS=$$S python -u src/models/ml_student_v3.py $$c $$m $$net main 300"; \
	done; done | $(RUN)
	$(PY) src/metrics/ablation_reg_summary.py

train_ml_multi:  ## multi-glacier LSTM, leave one glacier out, 10 seeds (1 GPU H100, ~21 min): run on a GPU node
	ML_OUT=$(gia_root)/model_v8_dev/m2/seb/ml_multi_e200_test $(PY) -u src/models/ml_multi_test.py $(call SEEDS,ml_multi) 200

train_forcingnet: ## ForcingNet per AWS glacier, 10 seeds, with weights (1 GPU H100, ~7 min): run on a GPU node
	for c in ZON AG SG QQG ANT QIC; do FN_OUT=$(gia_root)/model_v8_dev/m2/seb/forcingnet_v8c_weights $(PY) -u src/models/forcingnet_v8c.py $$c $(call SEEDS,forcingnet); done

clean_workspace: ## delete the workspace (links and regenerated files only; never data/ or results/)
	rm -rf $(WS)
