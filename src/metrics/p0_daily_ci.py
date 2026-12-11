"""P0-diario, decision table (Gianella 10-dic): per glacier x snow-height threshold, n members, Spearman r between the member's daily
snow-cover slope and its dSMB(+2 K), 90 % percentile bootstrap CI (5000 resamples of members, seed 20261210). Rule (as given): PASS for a
glacier only if |r| >= 0.6 with >= 10 members, the same sign at the three thresholds; ZON and YAN (7) descriptive; QQG (1) out.
Reads p0/p0_daily_members.csv; writes p0/p0_daily_ci.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from p2config import seeds as _seeds  # noqa: E402  (configs/seeds.yaml)
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

P = Path(GIA + "/model_v8_dev/m2/seb/p0")
M = pd.read_csv(P / "p0_daily_members.csv")
rng = np.random.default_rng(_seeds()["bootstrap"])
rows = []
for c, g in M.dropna(subset=["slope_snow0.005_per_K"]).groupby("code"):
    if len(g) < 2:
        continue
    for h0 in ("0.005", "0.01", "0.02"):
        x, y = g[f"slope_snow{h0}_per_K"].values, g.dSMB_T2.values
        r = spearmanr(x, y).correlation
        bs = []
        for _ in range(5000):
            i = rng.integers(0, len(g), len(g))
            if len(np.unique(i)) > 2:
                bs.append(spearmanr(x[i], y[i]).correlation)
        lo, hi = np.nanpercentile(bs, [5, 95])
        rows.append(dict(code=c, threshold_m=float(h0), n_members=len(g), spearman_r=r, ci90_lo=lo, ci90_hi=hi,
                         use="decision" if len(g) >= 10 else "descriptive (< 10 members)"))
D = pd.DataFrame(rows)
for c, g in D.groupby("code"):
    stable = len(set(np.sign(g.spearman_r))) == 1
    ok = (g.n_members.iloc[0] >= 10) and stable and (g.spearman_r.abs() >= 0.6).all()
    D.loc[D.code == c, "sign_stable"] = stable
    D.loc[D.code == c, "verdict"] = ("PASS" if ok else "FAIL") if g.n_members.iloc[0] >= 10 else "descriptive"
D.to_csv(P / "p0_daily_ci.csv", index=False)
pd.set_option("display.width", 200)
print(D.round(2).to_string(index=False))
