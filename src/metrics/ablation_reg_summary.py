"""Regularization ablation (configs/ablation.yaml): summary of ML1 / ML2 with dropout 0.2 (drop02), weight decay 1e-4 (wd1e4) or both,
against the default P0b configuration (base), 84 members x 10 seeds, VAL metrics only.
  ablation_summary.csv: per model and variant, the equal-glacier mean (mean over the 7 glaciers of the glacier mean over its member-seed
    rows) of RMSE_val_daily and r_val_daily, and the SD over seeds of the per-seed equal-glacier mean.
  ablation_paired_vs_base.csv: paired difference variant - base per member (mean over seeds), equal-glacier mean, and a hierarchical
    bootstrap 90 % interval (5000 draws): draw 7 glaciers with replacement, then the members of each drawn glacier with replacement;
    ONE generator (seed = configs/seeds.yaml bootstrap) for the whole loop, in the order model > variant > metric.
Reads ${out}/ablation_reg/<MODEL>_<variant>/rows/*.csv and the base rows ${out}/ml_student_stop15n/rows/*_<MODEL>_main.csv.
Writes ${out}/ablation_reg/ablation_summary.csv and ablation_paired_vs_base.csv. (The delivered tables were computed with the same steps.)"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p2paths import OUT  # noqa: E402
from p2config import seeds  # noqa: E402

A = Path(OUT) / "ablation_reg"
BASE = Path(OUT) / "ml_student_stop15n" / "rows"
MET = ["RMSE_val_daily", "r_val_daily"]
VARS = ["drop02", "wd1e4", "both"]
NB = 5000


def rows(model, variant):
    fs = sorted(BASE.glob(f"*_{model}_main.csv")) if variant == "base" else sorted((A / f"{model}_{variant}" / "rows").glob("*.csv"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)


summ, pair = [], []
rng = np.random.default_rng(seeds()["bootstrap"])
for model in ("ML1", "ML2"):
    D = {v: rows(model, v) for v in ["base"] + VARS}
    for v in sorted(["base"] + VARS):
        d = D[v]
        r = dict(model=model, variant=v, n_runs=len(d))
        for m in MET:
            r[f"{m}_mean"] = d.groupby("code")[m].mean().mean()
        for m in MET:
            r[f"{m}_sd_seeds"] = d.groupby(["seed", "code"])[m].mean().groupby("seed").mean().std()
        summ.append(r)
    for v in VARS:
        for m in MET:
            x = (D[v].groupby(["code", "member"])[m].mean() - D["base"].groupby(["code", "member"])[m].mean()).reset_index()
            codes = sorted(x.code.unique())
            G = {c: x[x.code == c][m].to_numpy() for c in codes}
            bs = []
            for _ in range(NB):
                cs = rng.choice(codes, len(codes))
                bs.append(np.mean([G[c][rng.integers(0, len(G[c]), len(G[c]))].mean() for c in cs]))
            lo, hi = np.percentile(bs, [5, 95])
            pair.append(dict(model=model, variant=v, metric=m, diff_vs_base_equal_glacier=x.groupby("code")[m].mean().mean(), ci90_low=lo, ci90_high=hi))
pd.DataFrame(summ).to_csv(A / "ablation_summary.csv", index=False)
pd.DataFrame(pair).to_csv(A / "ablation_paired_vs_base.csv", index=False)
print(pd.DataFrame(summ).round(5).to_string(index=False))
print(pd.DataFrame(pair).to_string(index=False))
