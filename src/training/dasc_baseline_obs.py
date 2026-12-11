"""DASC report, P4: baseline WITHOUT distillation. DD, PDD and the Oerlemans annual student (main space) calibrated on the OBSERVED glacier-wide
annual MB of the train years (annual_splits.csv MB_ref, split train) instead of a teacher member - same bounds, same grids (prueba 0), same
LHS (10 starts x 2000 sets, seeds 20261210-19; best of 10 by the train RMSE). Reported: RMSE vs observed in val (annual_splits val years) and in
test (reference_mb_v8 years with >= 50 % of their days in test and >= 300 forcing days; rule fixed before computing; test opened 16:56:51),
and dSMB(+2 K) (window: v8 start -> last val day, as every student) vs the median and range of the harmonized COSIPY members of the glacier.
ML1 / ML2 have no observed DAILY glacier-wide MB to train on -> not done (declared). Writes dasc/baseline_obs_<CODE>.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from p2config import seeds as _seeds  # noqa: E402  (configs/seeds.yaml)
from p2config import load_yaml  # noqa: E402  (placeholders of configs/ expanded from configs/paths.yaml)
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import yaml
from scipy.stats import qmc

sys.path.insert(0, str(Path(__file__).resolve().parent))
import student_oerlemans_core as so  # noqa: E402

CODE = sys.argv[1]
O = Path(GIA + "/model_v8_dev/m2/seb")
OUT = O / "dasc"
OUT.mkdir(exist_ok=True)
B = Path(GIA + "/benchmark_v8/results")
S = pd.read_csv(B / "annual_splits.csv")
SPL = pd.read_csv(Path(V8DIR) / "data" / "forzante_v8" / "splits_v8.csv", parse_dates=["start", "end"])
REF = pd.read_csv(Path(V8DIR) / "data" / "reference_mb_v8.csv", parse_dates=["start", "end"])
W8 = pd.read_csv(Path(V8DIR) / "results" / "v8_forcing_windows.csv").set_index("code")
H = pd.read_csv(O / "harmonized" / "teacher_dSMB_harmonized.csv")
SC = load_yaml(REPO + "/configs/detail/student_oerlemans.yaml")
AI = pd.read_csv(GIA + "/inputs_albedo_20261202/alpha_ice_obs_v8.csv").set_index("code").alpha_ice_obs
TZ = {"ZON": -4, "AG": -5, "SG": -5, "YAN": -5, "QQG": -5, "QIC": -5, "ANT": -5}
GDD = dict(DDF=np.round(np.arange(2.0, 20.0 + 1e-9, 0.05), 3), pf=np.round(np.arange(0.5, 2.5 + 1e-9, 0.005), 4))
GP = dict(ds=np.arange(2.0, 8.0 + 1e-9, 0.5), di=np.arange(5.0, 20.0 + 1e-9, 1.0), k=np.round(np.arange(0.5, 2.5 + 1e-9, 0.1), 3))
HRU = Path(GIA + "/hru_v1/hru")
ds = xr.open_dataset(HRU / f"{CODE}_hru_forcing.nc")
t = pd.DatetimeIndex(ds.time.values)
day = (t - pd.Timedelta(hours=1)).floor("D")
at = pd.read_csv(HRU / f"{CODE}_hru_attributes.csv").sort_values("hru")
gg = lambda v: pd.DataFrame(ds[v].values).groupby(day)  # noqa: E731
T, R = gg("T2").mean().values - 273.15, gg("RRR").sum().values
days = pd.DatetimeIndex(gg("T2").mean().index)
sw = np.column_stack([pd.Series(so.sw_pot_daily(t, TZ[CODE], float(r.lat), float(r.lon), float(r.slope_mean), float(r.aspect_circmean))).groupby(day).mean().values
                      for _, r in at.iterrows()])
w = at.area_frac.values / at.area_frac.values.sum()
ws = (pd.Timestamp(W8.loc[CODE, "window_start"]) + pd.Timedelta(hours=TZ[CODE])).floor("D")
last = pd.Timestamp(SPL[(SPL.code == CODE) & (SPL.split == "val")].end.max())
inw = (days >= ws) & (days <= last)
trY = S[(S.code == CODE) & (S.split == "train")].set_index("year").MB_ref.dropna()
vaY = S[(S.code == CODE) & (S.split == "val")].set_index("year").MB_ref.dropna()
segs = [(r.start, r.end) for _, r in SPL[(SPL.code == CODE) & (SPL.split == "test")].iterrows()]
teY = []
for _, r in REF[REF.code == CODE].iterrows():
    ov = sum(max(0, (min(r.end, e) - max(r.start, s)).days) for s, e in segs)
    ks = (days >= r.start) & (days < r.end)
    if ov / (r.end - r.start).days >= 0.5 and ks.sum() >= 300:
        teY.append((int(r.year), r.start, r.end, float(r.mb_mwe)))


def yrate(mb, y):
    k = (days >= ws) & (days.year == y)
    return mb[k].sum(0) * 365.25 / k.sum() if k.sum() > 300 else None


def eval_all(mb):
    """mb [days, n]; returns per-set train RMSE, and helpers."""
    tr = np.array([yrate(mb, y) for y in trY.index if yrate(mb, y) is not None])
    yo = np.array([trY[y] for y in trY.index if yrate(mb, y) is not None])
    return np.sqrt(np.mean((tr - yo[:, None]) ** 2, 0)), len(yo)


def scores(mb1, mb2):
    """single set [days]: val / test RMSE vs obs and dSMB."""
    va = [(yrate(mb1[:, None], y)[0], v) for y, v in vaY.items() if yrate(mb1[:, None], y) is not None]
    te = [(mb1[(days >= s) & (days < e)].sum() * 365.25 / ((days >= s) & (days < e)).sum(), v) for _, s, e, v in teY]
    d = dict(n_val_years=len(va), RMSE_val_obs=float(np.sqrt(np.mean([(a - b) ** 2 for a, b in va]))) if va else np.nan,
             n_test_years=len(te), RMSE_test_obs=float(np.sqrt(np.mean([(a - b) ** 2 for a, b in te]))) if te else np.nan,
             bias_test_obs=float(np.mean([a - b for a, b in te])) if te else np.nan,
             dSMB_T2=float((mb2[inw].sum() - mb1[inw].sum()) * 365.25 / inw.sum()))
    return d


rows = []
hc = H[H.code == CODE].dSMB_teacher_harmonized
base = dict(code=CODE, cosipy_dSMB_median=float(hc.median()), cosipy_dSMB_min=float(hc.min()), cosipy_dSMB_max=float(hc.max()), n_train_years=len(trY))
# DD
A0, B0 = ((R * np.clip((2 - T) / 2, 0, 1) / 1000.0) @ w), ((np.maximum(0.0, T) / 1000.0) @ w)
A2, B2 = ((R * np.clip((2 - (T + 2)) / 2, 0, 1) / 1000.0) @ w), ((np.maximum(0.0, T + 2) / 1000.0) @ w)
pfs, ddfs = np.meshgrid(GDD["pf"], GDD["DDF"], indexing="ij")
mbDD = A0[:, None] * pfs.ravel()[None, :] - B0[:, None] * ddfs.ravel()[None, :]
rm, ny = eval_all(mbDD)
j = int(np.argmin(rm))
pf, ddf = pfs.ravel()[j], ddfs.ravel()[j]
rows.append(dict(base, model="DD (obs-calibrated)", train_RMSE=float(rm[j]), params=f"pf {pf}, DDF {ddf}",
                 edge=bool(pf in (GDD['pf'][0], GDD['pf'][-1]) or ddf in (GDD['DDF'][0], GDD['DDF'][-1])), **scores(A0 * pf - B0 * ddf, A2 * pf - B2 * ddf)))


def pdd(Tm, dsv, div, kv):
    dsv, div, kv = np.atleast_1d(dsv)[:, None] / 1000.0, np.atleast_1d(div)[:, None] / 1000.0, np.atleast_1d(kv)[:, None]
    Sn = np.zeros((dsv.shape[0], Tm.shape[1]))
    out = np.zeros((len(days), dsv.shape[0]))
    for i in range(len(days)):
        tt = Tm[i][None, :]
        cold = tt <= 0
        a = np.where(cold, kv * R[i][None, :] / 1000.0, 0.0)
        Sn += a
        pot = np.where(~cold, dsv * tt, 0.0)
        ms = np.minimum(Sn, pot)
        fr = np.where(pot > 0, 1 - ms / np.where(pot > 0, pot, 1), 0.0)
        mi = fr * np.where(~cold, div * tt, 0.0)
        Sn -= ms
        out[i] = (a - ms - mi) @ w
    return out


g1, g2, g3 = np.meshgrid(GP["ds"], GP["di"], GP["k"], indexing="ij")
mbP = pdd(T, g1.ravel(), g2.ravel(), g3.ravel())
rm, _ = eval_all(mbP)
j = int(np.argmin(rm))
p2 = pdd(T + 2, g1.ravel()[j], g2.ravel()[j], g3.ravel()[j])[:, 0]
rows.append(dict(base, model="PDD (obs-calibrated)", train_RMSE=float(rm[j]), params=f"ds {g1.ravel()[j]}, di {g2.ravel()[j]}, k {g3.ravel()[j]}",
                 edge=bool(g1.ravel()[j] in (GP['ds'][0], GP['ds'][-1]) or g2.ravel()[j] in (GP['di'][0], GP['di'][-1]) or g3.ravel()[j] in (GP['k'][0], GP['k'][-1])),
                 **scores(mbP[:, j], p2)))
# Oerlemans main, 10 starts
V = SC["variants"]["main"]
free, fixed = dict(V["free"]), dict(V.get("fixed", {}))
if CODE in AI.index and CODE not in ("YAN", "QIC"):
    fixed["a_ice"] = float(AI[CODE])
else:
    free["a_ice"] = V["a_ice_if_no_obs"]
names = list(free)
so.FIX = SC["phase"]
best = []
for k in range(10):
    U = qmc.LatinHypercube(d=len(names), seed=_seeds()["obs_baseline_starts"][k]).random(int(V["nset"]))
    th = {n: free[n][0] + U[:, i] * (free[n][1] - free[n][0]) for i, n in enumerate(names)}
    for kk, v in fixed.items():
        th[kk] = np.full(int(V["nset"]), float(v))
    mb = so.simulate(days, T, R, sw, w, th)
    rm, _ = eval_all(mb)
    j = int(np.argmin(rm))
    thj = {n: v[j:j + 1] for n, v in th.items()}
    mb2 = so.simulate(days, T + 2.0, R, sw, w, thj)
    edge = any(min(th[n][j] - free[n][0], free[n][1] - th[n][j]) < 0.02 * (free[n][1] - free[n][0]) for n in names)
    best.append(dict(base, model="Oerlemans main (obs-calibrated)", seed=_seeds()["obs_baseline_starts"][k], train_RMSE=float(rm[j]), params=", ".join(f"{n} {th[n][j]:.3g}" for n in names),
                     edge=edge, **scores(mb[:, j], mb2[:, 0])))
Bdf = pd.DataFrame(best)
bi = Bdf.train_RMSE.idxmin()
for _, r in Bdf.iterrows():
    d = r.to_dict()
    d["is_best_of_10"] = bool(_ == bi)
    rows.append(d)
pd.DataFrame(rows).to_csv(OUT / f"baseline_obs_{CODE}.csv", index=False)
print(pd.DataFrame(rows)[["model", "train_RMSE", "RMSE_val_obs", "RMSE_test_obs", "dSMB_T2", "cosipy_dSMB_median"]].round(3).to_string(index=False))
