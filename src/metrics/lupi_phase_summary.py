"""Phase-of-the-teacher test, summary and rule (written beforehand in REPORTE_SEB.md): within-glacier Spearman (dSMB_student vs
dSMB_teacher), 90 % bootstrap CI (5000, seed 20261210), median over SG, AG, ANT, QIC; the failure came from the phase if that median
reaches >= 0.50 (L2_phaseT or annual_main_phaseT). Also % edge, relative error, val RMSE. Writes lupi_phase/lupi_phase_summary.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from p2config import seeds as _seeds  # noqa: E402  (configs/seeds.yaml)
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

P = Path(GIA + "/model_v8_dev/m2/seb/lupi_phase")
import sys
FILES = [f for f in sorted(P.glob("lupi_phase_*.csv")) if not any(k in f.name for k in ("summary", "members", "mechanism"))]
# use the c1-free rerun (same seeds, also stores RMSE_annual_train) when present, else the first run
names = {f.name for f in FILES}
FILES = [f for f in FILES if not (f.name.startswith("lupi_phase_") and not f.name.endswith("_rerun.csv") and "c1fix" not in f.name
                                  and f.name.replace(".csv", "_rerun.csv") in names)]
L = pd.concat([pd.read_csv(f) for f in FILES])
L.to_csv(P / "lupi_phase_members.csv", index=False)
DEC = ["SG", "AG", "ANT", "QIC"]
sp = lambda x, y: np.nan if (np.unique(x).size < 2 or np.unique(y).size < 2) else spearmanr(x, y).correlation
rng = np.random.default_rng(_seeds()["bootstrap"])
rows = []
for (fit, c), g in L.groupby(["fit", "code"]):
    x, y = g.dSMB_student.values, g.dSMB_teacher.values
    r = sp(x, y)
    bs = [sp(x[i], y[i]) for i in (rng.integers(0, len(g), len(g)) for _ in range(5000))] if np.isfinite(r) and len(g) >= 3 else []
    lo, hi = np.nanpercentile(bs, [5, 95]) if bs else (np.nan, np.nan)
    rows.append(dict(fit=fit, code=c, n=len(g), spearman_r=r, ci90_lo=lo, ci90_hi=hi, relerr_median=g.relerr.median(), pct_edge=100 * g.edge.mean(),
                     RMSE_annual_val_median=g.RMSE_annual_val.median(), RMSE_albedo_daily_val_median=g.RMSE_albedo_daily_val.median(), decides=c in DEC))
S = pd.DataFrame(rows)
for fit in S.fit.unique():
    med = S[(S.fit == fit) & S.decides].spearman_r.median()
    S.loc[S.fit == fit, "spearman_median_4"] = med
    S.loc[S.fit == fit, "verdict_phase_rule"] = "failure came from the phase (>= 0.50)" if med >= 0.5 else "phase does not explain (< 0.50)"
S.to_csv(P / "lupi_phase_summary.csv", index=False)
# mechanism rule (written beforehand): c1 physical vs c1 free, same fit
mech = []
for base in ("L2_phaseT", "annual_main_phaseT"):
    a, b = L[L.fit == base], L[L.fit == base + "_c1phys"]
    if not len(b) or "RMSE_annual_train" not in a or a.RMSE_annual_train.isna().all():
        continue
    ea, eb = a.groupby("code").relerr.median().median(), b.groupby("code").relerr.median().median()
    ra, rb = a.groupby("code").RMSE_annual_train.median().median(), b.groupby("code").RMSE_annual_train.median().median()
    va, vb = a.groupby("code").RMSE_annual_val.median().dropna().median(), b.groupby("code").RMSE_annual_val.median().dropna().median()
    sa = S[(S.fit == base) & S.decides].set_index("code").spearman_r
    sb = S[(S.fit == base + "_c1phys") & S.decides].set_index("code").spearman_r
    A, Bc = eb < ea, rb > ra
    mech.append(dict(fit=base, relerr_c1free=ea, relerr_c1phys=eb, RMSE_train_c1free=ra, RMSE_train_c1phys=rb, RMSE_val_c1free=va, RMSE_val_c1phys=vb,
                     pct_edge_c1free=100 * a.edge.mean(), pct_edge_c1phys=100 * b.edge.mean(),
                     spearman_c1free=" ".join(f"{k}:{v:.2f}" for k, v in sa.items()), spearman_c1phys=" ".join(f"{k}:{v:.2f}" for k, v in sb.items()),
                     a_relerr_down=bool(A), b_train_up=bool(Bc), verdict="supported" if (A and Bc) else ("partial" if (A or Bc) else "not supported")))
Mc = pd.DataFrame(mech)
Mc.to_csv(P / "lupi_phase_mechanism_c1.csv", index=False)
print(Mc.round(3).to_string(index=False))
pd.set_option("display.width", 250)
print(S.round(3).to_string(index=False))
