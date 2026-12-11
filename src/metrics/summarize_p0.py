"""Prueba 0 summary (Gianella 10-dic). From p0/ti_teacher_dSMB.csv, per glacier x teacher x student fit:
n members, % with a parameter on the edge, median and p10-p90 of dSMB_student / dSMB_teacher, median relative error
|d_student - d_teacher| / |d_teacher|.
Rule (original, as written by Gianella): a student passes for a teacher if the error is < 20 % in >= 5 of the 7 glaciers; per glacier the
error = median over the teacher's members of the relative error. Fits: DD and PDD with physical bounds (decide); DD without bounds = sensitivity
only (never used to decide). ADDED AFTER SEEING THE RESULT (marked as such): the same rule using only members whose parameters are inside the
bounds (a glacier with no such member fails).
Writes p0/p0_summary.csv and p0/p0_rule.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
from pathlib import Path
import numpy as np
import pandas as pd

P = Path(GIA + "/model_v8_dev/m2/seb/p0")
T = pd.read_csv(P / "ti_teacher_dSMB.csv")
FITS = {"DD (bounded)": ("dSMB_DD", "DD_edge", "DD_RMSE", "DD_RMSE_val"), "PDD (bounded)": ("dSMB_PDD", "PDD_edge", "PDD_RMSE", "PDD_RMSE_val"),
        "DD (no bounds, sensitivity)": ("dSMB_DD_free", "DDfree_edge", "DDfree_RMSE", "DDfree_RMSE_val")}
rows = []
for (c, t), g in T.groupby(["code", "teacher"]):
    for fit, (col, edge, rtr, rva) in FITS.items():
        r = g[col] / g.dSMB_teacher
        e = (g[col] - g.dSMB_teacher).abs() / g.dSMB_teacher.abs()
        ins = ~g[edge].astype(bool)
        rows.append(dict(code=c, teacher=t, fit=fit, n_members=len(g), pct_edge=100 * g[edge].astype(bool).mean(),
                         ratio_median=r.median(), ratio_p10=r.quantile(0.1), ratio_p90=r.quantile(0.9), relerr_median=e.median(),
                         relerr_p10=e.quantile(0.1), relerr_p90=e.quantile(0.9), pass_20pct=bool(e.median() < 0.2),
                         n_inside_bounds=int(ins.sum()), relerr_median_inside=e[ins].median() if ins.any() else np.nan,
                         pass_20pct_inside=bool(ins.any() and e[ins].median() < 0.2), RMSE_train_median=g[rtr].median(),
                         RMSE_val_median=g[rva].median() if rva in g else np.nan, n_val_years=int(g.n_val_years.max()) if "n_val_years" in g else 0))
Sm = pd.DataFrame(rows)
Sm.to_csv(P / "p0_summary.csv", index=False)
rule = []
for (t, fit), g in Sm.groupby(["teacher", "fit"]):
    n7 = g.code.nunique()
    rule.append(dict(teacher=t, fit=fit, n_glaciers=n7, glaciers_pass=int(g.pass_20pct.sum()), passes=" ".join(g.code[g.pass_20pct]),
                     verdict_original_rule=("sensitivity only (not used to decide)" if "sensitivity" in fit else ("PASS" if g.pass_20pct.sum() >= 5 else "FAIL")),
                     glaciers_pass_inside=int(g.pass_20pct_inside.sum()), passes_inside=" ".join(g.code[g.pass_20pct_inside]),
                     verdict_added_after_seeing=("—" if "sensitivity" in fit else ("PASS" if g.pass_20pct_inside.sum() >= 5 else "FAIL"))))
R = pd.DataFrame(rule)
R.to_csv(P / "p0_rule.csv", index=False)
pd.set_option("display.width", 250)
print(Sm.round(2).to_string(index=False))
print(R.to_string(index=False))
