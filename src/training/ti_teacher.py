"""SEB_PROJECT, prueba 0 (10-dic): can a temperature-index model reproduce the +2 K response of a physical teacher once it is calibrated on the
teacher's own annual glacier-wide MB? For every teacher member:
  teachers  COSIPY: the 84 accepted HRU members (benchmark_v8/results/ec_annual_members_cosipy_v21.csv: annual MB_sim; dSMB = column d of
            cosipy_hru_T2_members_v21.csv). TropSEB: the members of the parametric set of each glacier (tropseb/out/benchmark500/
            equifinality_dSMB_members_main.csv: dSMB_T2_glacierwide; annual MB from tropseb/out/sel500/member_annual.csv).
  forcing   the same T and P per HRU as the teachers (hru_v1/hru/<CODE>_hru_forcing.nc: T2, RRR), local days ((t - 1 h).floor), daily mean T
            and daily P sum; glacier-wide = area-weighted (area_frac); run from the first forcing day, MB counted from the v8 window start to
            the last VAL day (test never used).
  models    formulas of benchmark_v8/build/D1t_hru_ti_div_cells.py (read only, copied):
            degree-day (TI1-ODINN): b = pf P clip((2 - T)/2, 0, 1) / 1000 - DDF max(0, T)      parameters DDF [2, 20] mm w.e. K-1 d-1, pf [0.5, 2.5]
            PDD (TI2-VT): snow store S; T <= 0: acc = k P; melt of snow ds T, then ice di T (fraction of potential not used by snow)
                                                                                         parameters ds [2, 8], di [5, 20] mm w.e. K-1 d-1, k [0.5, 2.5]
            (bounds: Braithwaite 2008 compilation for DDF snow / ice and the v4 user bounds for the precipitation factor, as benchmark 17.2);
            no temperature bias (same T as the teacher). Sensitivity: degree-day without the physical bounds (DDF 0.25-80 mm, pf 0.02-6).
  out of sample: RMSE vs the teacher's annual MB in the VAL years (annual_splits split val; Gianella 10-dic).
  calibration  grid search minimising the RMSE of the annual glacier-wide MB vs the TEACHER's annual MB over the train years (annual_splits,
            calendar years; MB rate = sum x 365.25 / days of the year in the window); edge = best value on the first / last grid value.
  +2 K      D1 perturbation for a TI model = T + 2 (P unchanged); dSMB = rate(+2 K) - rate(control) over the window.
Note: the COSIPY teacher's dSMB (cosipy_hru_T2_members_v21.csv) is over its whole v8 window (spin-up excluded); the TI dSMB here ends at
the last VAL day (no test-period forcing used). TropSEB's dSMB has the same window as here.
Writes model_v8_dev/m2/seb/p0/ti_teacher_dSMB.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from p2config import member_filter  # noqa: E402  (R3 subset; no effect unless P2_MEMBERS is set)
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr

OUT = Path(__import__("os").environ.get("P2_OUT_P0", GIA + "/model_v8_dev/m2/seb/p0"))  # override only for R3
OUT.mkdir(parents=True, exist_ok=True)
B = Path(GIA + "/benchmark_v8/results")
V8 = Path(V8DIR)
HRU = Path(GIA + "/hru_v1/hru")
TS = Path(GIA + "/model_v8_dev/m2/tropseb/out")
TZ = {"ZON": -4, "AG": -5, "SG": -5, "YAN": -5, "QQG": -5, "QIC": -5, "ANT": -5}
CODES = ["ZON", "AG", "SG", "YAN", "QQG", "QIC", "ANT"]
S = pd.read_csv(B / "annual_splits.csv")
SPL = pd.read_csv(V8 / "data" / "forzante_v8" / "splits_v8.csv")
W = pd.read_csv(V8 / "results" / "v8_forcing_windows.csv").set_index("code")
EC = member_filter(pd.read_csv(B / "ec_annual_members_cosipy_v21.csv"))
CT = pd.read_csv(B / "cosipy_hru_T2_members_v21.csv")
EQ = member_filter(pd.read_csv(TS / "benchmark500" / "equifinality_dSMB_members_main.csv"), keep_none=True)
AN = pd.read_csv(TS / "sel500" / "member_annual.csv")
GDD = dict(DDF=np.round(np.arange(2.0, 20.0 + 1e-9, 0.05), 3), pf=np.round(np.arange(0.5, 2.5 + 1e-9, 0.005), 4))
GDF = dict(DDF=np.round(np.arange(0.25, 80.0 + 1e-9, 0.25), 3), pf=np.round(np.arange(0.02, 6.0 + 1e-9, 0.01), 3))   # sensitivity: DD without the physical bounds (>= 0 only)
GP = dict(ds=np.arange(2.0, 8.0 + 1e-9, 0.5), di=np.arange(5.0, 20.0 + 1e-9, 1.0), k=np.round(np.arange(0.5, 2.5 + 1e-9, 0.1), 3))


def daily_forcing(c):
    ds = xr.open_dataset(HRU / f"{c}_hru_forcing.nc")
    t = pd.DatetimeIndex(ds.time.values)
    day = (t - pd.Timedelta(hours=1)).floor("D")
    last = pd.Timestamp(SPL[(SPL.code == c) & (SPL.split == "val")].end.max())
    k = np.asarray(day <= last)
    T = pd.DataFrame(ds["T2"].values[k] - 273.15).groupby(day[k]).mean()
    P = pd.DataFrame(ds["RRR"].values[k]).groupby(day[k]).sum()
    af = ds["area_frac"].values.astype(float)
    ws = (pd.Timestamp(W.loc[c, "window_start"]) + pd.Timedelta(hours=TZ[c])).floor("D")
    return T.index, T.values, P.values, af, ws


def annual_rates(days, mb_gw, years, ws):
    """mb_gw [days, ...] glacier-wide daily MB (m w.e.); returns {year: rate} and the window rate (from ws)."""
    inw = days >= ws
    out = {}
    for y in years:
        k = inw & (days.year == y)
        out[y] = mb_gw[k].sum(0) * 365.25 / k.sum() if k.sum() else np.nan
    return out, mb_gw[inw].sum(0) * 365.25 / inw.sum()


rows = []
for c in CODES:
    days, T, P, af, ws = daily_forcing(c)
    w = af / af.sum()
    yrs = S[(S.code == c) & (S.split == "train")].year.tolist()
    yrs_v = S[(S.code == c) & (S.split == "val")].year.tolist()
    res = {}
    for dT in (0.0, 2.0):
        Td = T + dT
        A = ((P * np.clip((2 - Td) / 2, 0, 1)) / 1000.0) @ w                     # [days] glacier-wide accumulation per unit pf
        Bm = (np.maximum(0.0, Td) / 1000.0) @ w                                    # [days] glacier-wide PDD per unit DDF (mm)
        aA, wA = annual_rates(days, A, yrs + yrs_v, ws)
        aB, wB = annual_rates(days, Bm, yrs + yrs_v, ws)
        # PDD: simulate every grid combination at once
        ds_, di_, k_ = np.meshgrid(GP["ds"], GP["di"], GP["k"], indexing="ij")
        ds_, di_, k_ = ds_.ravel() / 1000.0, di_.ravel() / 1000.0, k_.ravel()
        nc, nh = len(ds_), T.shape[1]
        Sn = np.zeros((nc, nh))
        mbg = np.zeros((len(days), nc))
        for t in range(len(days)):
            tt = Td[t][None, :]
            cold = tt <= 0
            acc = np.where(cold, k_[:, None] * P[t][None, :] / 1000.0, 0.0)
            Sn += acc
            pot = np.where(~cold, ds_[:, None] * tt, 0.0)
            ms = np.minimum(Sn, pot)
            frac = np.where(pot > 0, 1 - ms / np.where(pot > 0, pot, 1), 0.0)
            mi = frac * np.where(~cold, di_[:, None] * tt, 0.0)
            Sn -= ms
            mbg[t] = (acc - ms - mi) @ w
        aP, wP = annual_rates(days, mbg, yrs + yrs_v, ws)
        res[dT] = dict(aA=aA, wA=wA, aB=aB, wB=wB, aP=aP, wP=wP)
    r0, r2 = res[0.0], res[2.0]
    # teachers
    teachers = []
    ec = EC[EC.code == c]
    for m, g in ec.groupby("member"):
        tb = g.set_index("year").MB_sim
        d = CT[(CT.code == c) & (CT.member == m)]
        teachers.append(("COSIPY", int(m), {y: tb.get(y, np.nan) for y in yrs + yrs_v}, float(d.d.iloc[0]) if len(d) else np.nan, "v8 window (COSIPY HRU run)"))
    for _, q in EQ[EQ.code == c].iterrows():
        tb = AN[(AN.code == c) & (AN.member == q.member)].set_index("year").MB_model
        teachers.append(("TropSEB", int(q.member), {y: tb.get(y, np.nan) for y in yrs + yrs_v}, float(q.dSMB_T2_glacierwide), "window start to last val day"))
    for tname, m, tb, dteach, twin in teachers:
        yv = np.array([tb[y] for y in yrs])
        ok = np.isfinite(yv) & np.array([np.isfinite(r0["aA"][y]) for y in yrs])
        if ok.sum() < 2:
            continue
        Ay = np.array([r0["aA"][y] for y in yrs])[ok]
        By = np.array([r0["aB"][y] for y in yrs])[ok]
        pred = GDD["pf"][None, :, None] * Ay[:, None, None] - GDD["DDF"][None, None, :] * By[:, None, None]   # [years, pf, DDF]
        rm = np.sqrt(np.mean((pred - yv[ok][:, None, None]) ** 2, 0))
        ip, idd = np.unravel_index(np.argmin(rm), rm.shape)
        pf, DDF = GDD["pf"][ip], GDD["DDF"][idd]
        dDD = (pf * r2["wA"] - DDF * r2["wB"]) - (pf * r0["wA"] - DDF * r0["wB"])
        predf = GDF["pf"][None, :, None] * Ay[:, None, None] - GDF["DDF"][None, None, :] * By[:, None, None]
        rmf = np.sqrt(np.mean((predf - yv[ok][:, None, None]) ** 2, 0))
        fp, fd = np.unravel_index(np.argmin(rmf), rmf.shape)
        pff, DDFf = GDF["pf"][fp], GDF["DDF"][fd]
        dDDf = (pff * r2["wA"] - DDFf * r2["wB"]) - (pff * r0["wA"] - DDFf * r0["wB"])
        PP = np.array([r0["aP"][y] for y in yrs])[ok]                               # [years, combos]
        rp = np.sqrt(np.mean((PP - yv[ok][:, None]) ** 2, 0))
        j = int(np.argmin(rp))
        js, ji, jk = np.unravel_index(j, (len(GP["ds"]), len(GP["di"]), len(GP["k"])))
        dPDD = float(r2["wP"][j] - r0["wP"][j])
        vv = np.array([tb[y] for y in yrs_v]) if yrs_v else np.array([])
        okv = np.isfinite(vv) & np.array([np.isfinite(r0["aA"].get(y, np.nan)) for y in yrs_v], bool) if len(vv) else np.array([], bool)
        if okv.any():
            Av = np.array([r0["aA"][y] for y in yrs_v])[okv]
            Bv = np.array([r0["aB"][y] for y in yrs_v])[okv]
            Pv = np.array([r0["aP"][y][j] for y in yrs_v])[okv]
            val_DD = float(np.sqrt(np.mean((pf * Av - DDF * Bv - vv[okv]) ** 2)))
            val_DDf = float(np.sqrt(np.mean((pff * Av - DDFf * Bv - vv[okv]) ** 2)))
            val_PDD = float(np.sqrt(np.mean((Pv - vv[okv]) ** 2)))
        else:
            val_DD = val_DDf = val_PDD = np.nan
        edge = lambda i, n: i == 0 or i == n - 1
        rows.append(dict(code=c, teacher=tname, member=m, n_train_years=int(ok.sum()), n_val_years=int(okv.sum()) if len(vv) else 0,
                         DD_RMSE_val=val_DD, PDD_RMSE_val=val_PDD, DDfree_RMSE_val=val_DDf, dSMB_teacher=dteach, teacher_dSMB_window=twin,
                         dSMB_DD=float(dDD), dSMB_PDD=dPDD, DD_DDF_mm=DDF, DD_pf=pf, DD_RMSE=float(rm[ip, idd]),
                         DD_edge=bool(edge(ip, len(GDD["pf"])) or edge(idd, len(GDD["DDF"]))),
                         DD_edge_detail=("pf " if edge(ip, len(GDD["pf"])) else "") + ("DDF" if edge(idd, len(GDD["DDF"])) else ""),
                         dSMB_DD_free=float(dDDf), DDfree_DDF_mm=DDFf, DDfree_pf=pff, DDfree_RMSE=float(rmf[fp, fd]),
                         DDfree_edge=bool(edge(fp, len(GDF["pf"])) or edge(fd, len(GDF["DDF"]))),
                         PDD_ds_mm=GP["ds"][js], PDD_di_mm=GP["di"][ji], PDD_k=GP["k"][jk], PDD_RMSE=float(rp[j]),
                         PDD_edge=bool(edge(js, len(GP["ds"])) or edge(ji, len(GP["di"])) or edge(jk, len(GP["k"]))),
                         PDD_edge_detail=" ".join(n for n, i, L in (("ds", js, GP["ds"]), ("di", ji, GP["di"]), ("k", jk, GP["k"])) if edge(i, len(L))),
                         teacher_MB_train_mean=float(np.mean(yv[ok])), teacher_MB_train_sd=float(np.std(yv[ok]))))
    print(c, len([r for r in rows if r["code"] == c]), "teacher members", flush=True)
R = pd.DataFrame(rows)
R.to_csv(OUT / "ti_teacher_dSMB.csv", index=False)
pd.set_option("display.width", 250)
print(R.groupby(["code", "teacher"])[["dSMB_teacher", "dSMB_DD", "dSMB_PDD", "dSMB_DD_free", "DD_RMSE", "PDD_RMSE", "DDfree_RMSE", "DDfree_pf", "DDfree_DDF_mm"]].median().round(2).to_string())
print(R.groupby(["teacher"])[["DD_edge", "PDD_edge", "DDfree_edge"]].mean().round(2).to_string())
