"""Phase-of-the-teacher test (Gianella 10-dic; rule written beforehand in REPORTE_SEB.md): L2 (daily loss, albedo free) and the annual
principal student (space main, annual loss) re-fitted with the rain / snow partition of EACH COSIPY teacher member:
snow fraction = 0.5 (1 - tanh(((T2 - 273.16) - center) spread)) (cosipy_core.py l. 253, release-2.0.3), center / spread from the member's
constants.toml, i.e. logistic with T50 = center + 0.01 degC and scale = 1 / (2 spread). Everything else as lupi.py (same LHS sets, seed
20261210, same teacher data, same loss). One glacier per call (parallel jobs).
Optional third argument: a c1_phys.csv -> c1 is FIXED to the glacier's physical value (mechanism test; c1 removed from the free set,
same LHS seed and number of sets); outputs lupi_phase/lupi_phase_c1fix_<CODE>.csv and fits named *_c1phys.
Usage: python lupi_phase.py configs/detail/lupi.yaml CODE [c1_phys.csv]  -> lupi_phase/lupi_phase_<CODE>.csv"""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
from p2config import load_yaml  # noqa: E402  (placeholders of configs/ expanded from configs/paths.yaml)
import os
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import yaml
from scipy.stats import qmc

sys.path.insert(0, str(Path(__file__).resolve().parent))
import student_oerlemans_core as so      # noqa: E402

C = load_yaml(sys.argv[1])
CODE = sys.argv[2]
SC = load_yaml(C["student_config"])
OUT = Path(C["out_dir"]).parent / "lupi_phase"
OUT.mkdir(parents=True, exist_ok=True)
B = Path(GIA + "/benchmark_v8/results")
V8 = Path(V8DIR)
HX = Path(GIA + "/hru_ext_v1")
HRU = Path(GIA + "/hru_v1/hru")
CT = pd.read_csv(B / "cosipy_hru_T2_members_v21.csv")
EC = pd.read_csv(B / "ec_annual_members_cosipy_v21.csv")
S = pd.read_csv(B / "annual_splits.csv")
SPL = pd.read_csv(V8 / "data" / "forzante_v8" / "splits_v8.csv")
AI = pd.read_csv(GIA + "/inputs_albedo_20261202/alpha_ice_obs_v8.csv").set_index("code").alpha_ice_obs
FITS = {"L2_phaseT": ("albedo_free", "daily"), "annual_main_phaseT": ("main", "annual")}
C1FIX = None
if len(sys.argv) > 3:
    C1FIX = float(pd.read_csv(sys.argv[3]).set_index("code").c1_phys[CODE])
    FITS = {k + "_c1phys": v for k, v in FITS.items()}


def run_dir(c, m):
    for r in ("runs_t2", "runs_t2_v21"):
        d = HX / r / c / f"m{m:04d}_control"
        if d.exists():
            return d
    raise FileNotFoundError(f"{c} m{m}")


def member_phase(c, m):
    if __import__("teacher_csv").enabled():   # data release: cosipy/member_parameters_v21.csv (numeric keys of constants.toml)
        P = pd.read_csv(os.path.expandvars(os.environ["MEMBER_PARAMS_CSV"])).set_index(["code", "member"]).loc[(c, int(m))]
        return float(P.center_snow_transfer_function), float(P.spread_snow_transfer_function), float(P.mult_factor_RRR)
    txt = (run_dir(c, m) / "constants.toml").read_text()
    g = lambda k: float(re.search(rf"^{k}\s*=\s*([-0-9.eE]+)", txt, re.M).group(1))
    return g("center_snow_transfer_function"), g("spread_snow_transfer_function"), g("mult_factor_RRR")


def teacher_daily(c, m):
    if __import__("teacher_csv").enabled():   # data release: daily CSV (same aggregates as below)
        D, _ = __import__("teacher_csv").load(c, m)
        last = pd.Timestamp(SPL[(SPL.code == c) & (SPL.split == "val")].end.max())
        D = D[D.index <= last]
        return D.SMB_control, D.albedo_noon_control.reindex(D.index), D.snow_cover_control.reindex(D.index)
    f = sorted((run_dir(c, m) / "data" / "output").glob("*.nc"))
    ds = xr.open_dataset(f[0])
    at = pd.read_csv(HRU / f"{c}_hru_attributes.csv").sort_values("hru")
    w = at.area_frac.values / at.area_frac.values.sum()
    t = pd.DatetimeIndex(ds.time.values)
    day = (t - pd.Timedelta(hours=1)).floor("D")
    last = pd.Timestamp(SPL[(SPL.code == c) & (SPL.split == "val")].end.max())
    k = np.asarray(day <= last)
    hr = np.asarray((t - pd.Timedelta(hours=1)).hour + 1)
    mb = pd.Series(ds.MB.values.reshape(len(t), -1)[k] @ w).groupby(day[k]).sum()
    noon = k & np.isin(hr, [11, 12, 13, 14])
    alb = pd.Series(ds.ALBEDO.values.reshape(len(t), -1)[noon] @ w).groupby(day[noon]).mean()
    cov = pd.Series((ds.SNOWHEIGHT.values.reshape(len(t), -1)[k] > 0.01).astype(float) @ w).groupby(day[k]).mean()
    return mb, alb.reindex(mb.index), cov.reindex(mb.index)


days, T, R, sw, w, ws = so.forcing(CODE)
lab = pd.Series("other", index=days)
for _, r in SPL[(SPL.code == CODE) & SPL.split.isin(["train", "val"])].iterrows():
    lab[(days >= pd.Timestamp(r.start)) & (days <= pd.Timestamp(r.end))] = r.split
lab = lab.values
inw = days >= ws
yrs_t = S[(S.code == CODE) & (S.split == "train")].year.tolist()
yrs_v = S[(S.code == CODE) & (S.split == "val")].year.tolist()
spaces = {}
for fit, (space, loss) in FITS.items():
    V = SC["variants"][space]
    free, fixed = dict(V["free"]), dict(V.get("fixed", {}))
    if "a_ice" not in free:
        if CODE in AI.index and CODE not in ("YAN", "QIC"):
            fixed["a_ice"] = float(AI[CODE])
        else:
            free["a_ice"] = V["a_ice_if_no_obs"]
    if C1FIX is not None:
        free.pop("c1")
        fixed["c1"] = C1FIX
    names = list(free)
    U = qmc.LatinHypercube(d=len(names), seed=int(SC["seed"])).random(int(V["nset"]))
    th = {n: free[n][0] + U[:, i] * (free[n][1] - free[n][0]) for i, n in enumerate(names)}
    for kk, v in fixed.items():
        th[kk] = np.full(int(V["nset"]), float(v))
    spaces[fit] = (th, names, free, loss)
rows = []
for m, g in EC[EC.code == CODE].groupby("member"):
    m = int(m)
    cen, spr, mrr = member_phase(CODE, m)
    so.FIX = {"T50_T2": cen + 0.01, "T50_T2_scale": 1.0 / (2.0 * spr)}
    tb = g.set_index("year").MB_sim
    tm, ta, tc = (x.reindex(days) for x in teacher_daily(CODE, m))
    ktr, kva = (lab == "train") & inw, (lab == "val") & inw
    for fit, (th, names, free, loss) in spaces.items():
        mb0, al0, cv0 = so.simulate_full(days, T, R, sw, w, th, C["student_cover_swe"])
        mb2 = so.simulate(days, T + 2.0, R, sw, w, th)
        ann = lambda mb, y: mb[inw & (days.year == y)].sum(0) * 365.25 / (inw & (days.year == y)).sum()
        A0 = {y: ann(mb0, y) for y in yrs_t + yrs_v if (inw & (days.year == y)).sum()}
        rate0, rate2 = mb0[inw].sum(0) * 365.25 / inw.sum(), mb2[inw].sum(0) * 365.25 / inw.sum()
        yt = [y for y in yrs_t if y in A0 and np.isfinite(tb.get(y, np.nan))]
        yv = [y for y in yrs_v if y in A0 and np.isfinite(tb.get(y, np.nan))]
        r_ann = np.sqrt(np.mean(np.array([A0[y] - tb[y] for y in yt]) ** 2, 0))
        J = r_ann / np.std([tb[y] for y in yt])
        if loss == "daily":
            for sim, tea in ((mb0, tm), (al0, ta), (cv0, tc)):
                kk = ktr & np.isfinite(tea.values)
                J = J + np.sqrt(np.mean((sim[kk] - tea.values[kk][:, None]) ** 2, 0)) / np.std(tea.values[kk])
        j = int(np.nanargmin(J))
        edge = [n for n in names if min(th[n][j] - free[n][0], free[n][1] - th[n][j]) < 0.02 * (free[n][1] - free[n][0])]
        va = kva & np.isfinite(ta.values)
        d = CT[(CT.code == CODE) & (CT.member == m)]
        rows.append(dict(fit=fit, code=CODE, teacher="COSIPY", member=m, RMSE_annual_train=float(r_ann[j]), c1_fixed=C1FIX if C1FIX is not None else np.nan, cosipy_center=cen, cosipy_spread=spr, cosipy_mult_RRR=mrr,
                         student_T50=cen + 0.01, student_scale=1 / (2 * spr), dSMB_teacher=float(d.d.iloc[0]), dSMB_student=float(rate2[j] - rate0[j]),
                         J=float(J[j]), RMSE_annual_val=float(np.sqrt(np.mean([(A0[y][j] - tb[y]) ** 2 for y in yv]))) if yv else np.nan,
                         RMSE_albedo_daily_val=float(np.sqrt(np.mean((al0[va, j] - ta.values[va]) ** 2))) if va.any() else np.nan,
                         edge=bool(edge), edge_detail=" ".join(edge), **{f"p_{n}": float(th[n][j]) for n in th}))
    print(CODE, m, "done", flush=True)
Rr = pd.DataFrame(rows)
Rr["relerr"] = (Rr.dSMB_student - Rr.dSMB_teacher).abs() / Rr.dSMB_teacher.abs()
import os
SUF = os.environ.get("OUT_SUFFIX", "")          # e.g. "_rerun": write next to the first run without overwriting it
Rr.to_csv(OUT / ((f"lupi_phase_c1fix_{CODE}" if C1FIX is not None else f"lupi_phase_{CODE}") + SUF + ".csv"), index=False)
print(Rr.groupby("fit")[["relerr", "dSMB_student", "dSMB_teacher"]].median().round(3).to_string())
