"""Physical c1 (Gianella 10-dic, mechanism test): sensitivity of (incoming longwave at constant relative humidity + bulk sensible heat flux) to
air temperature, W m-2 K-1, per glacier, from physical constants and the CONTROL forcing of the TRAIN days only (never the teacher's +2 K runs).
  dLW/dT: LW(T) = F eps_cs(e(T), T) sigma T^4 with the hourly cloud factor F = LW_obs / (eps_cs(e, T) sigma T^4) kept and e = RH e_w(T) / 100
          (RH kept; e_w Sonntag; eps_cs = 0.23 + 0.433 (100 e / T)^(1/8), the clear-sky emissivity of the benchmark D1 perturbation);
          dLW/dT = mean over train hours of LW(T + 1) - LW(T).
  dH/dT:  H = rho_a c_p C_H U (T - T_s) with T_s = 0 degC fixed (melting surface) -> dH/dT = rho_a c_p C_H U;
          rho_a = p / (R_d T) with the train-mean pressure and temperature, c_p = 1005 J kg-1 K-1, R_d = 287.05 J kg-1 K-1,
          neutral bulk coefficient C_H = kappa^2 / ln(z / z0)^2 with kappa = 0.41, z = 2 m, z0 = 1.7 mm (COSIPY 2.0.3 factory roughness_ice,
          same value for heat; no stability correction), U = train-mean wind of the AWS (climatological constant).
  c1_phys = dLW/dT + dH/dT.
Forcing: the AWS point input (${cosipy_v8}/inputs/<CODE>_point.nc, UTC; local day = (t + TZ - 1 h).floor) for ZON, AG, SG, QQG, QIC, ANT;
YAN has no point input -> area-weighted mean of its HRU forcing (hru_v1). Writes seb/c1_phys/c1_phys.csv."""
from p2paths import GIA, V8DIR, REPO  # noqa: F401  (configs/paths.yaml)
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr

OUT = Path(GIA + "/model_v8_dev/m2/seb/c1_phys")
OUT.mkdir(parents=True, exist_ok=True)
V8 = Path(V8DIR)
HRU = Path(GIA + "/hru_v1/hru")
SPL = pd.read_csv(V8 / "data" / "forzante_v8" / "splits_v8.csv")
TZ = {"ZON": -4, "AG": -5, "SG": -5, "YAN": -5, "QQG": -5, "QIC": -5, "ANT": -5}
SIG, KAP, Z, Z0, CP, RD = 5.67e-8, 0.41, 2.0, 0.0017, 1005.0, 287.05


def ew(T):
    return np.where(T >= 273.16, 6.112 * np.exp(17.67 * (T - 273.16) / (T - 29.66)), 6.112 * np.exp(22.46 * (T - 273.16) / (T - 0.55)))


def eps(e, T):
    return 0.23 + 0.433 * (100.0 * e / T) ** 0.125


rows = []
for c in ["ZON", "AG", "SG", "YAN", "QQG", "QIC", "ANT"]:
    if c == "YAN":
        ds = xr.open_dataset(HRU / f"{c}_hru_forcing.nc")
        at = pd.read_csv(HRU / f"{c}_hru_attributes.csv").sort_values("hru")
        w = at.area_frac.values / at.area_frac.values.sum()
        t = pd.DatetimeIndex(ds.time.values)
        day = (t - pd.Timedelta(hours=1)).floor("D")
        g = lambda v: ds[v].values @ w
        src = "hru_v1 area-weighted mean (no AWS point input)"
    else:
        ds = xr.open_dataset(V8 / "inputs" / f"{c}_point.nc").squeeze()
        t = pd.DatetimeIndex(ds.time.values)
        day = (t + pd.Timedelta(hours=TZ[c]) - pd.Timedelta(hours=1)).floor("D")
        g = lambda v: np.asarray(ds[v].values).ravel()
        src = "AWS point input"
    tr = np.zeros(len(t), bool)
    for _, r in SPL[(SPL.code == c) & (SPL.split == "train")].iterrows():
        tr |= np.asarray((day >= pd.Timestamp(r.start)) & (day <= pd.Timestamp(r.end)))
    T, RH, LW, U, P = (g(v)[tr] for v in ("T2", "RH2", "LWin", "U2", "PRES"))
    ok = np.isfinite(T) & np.isfinite(RH) & np.isfinite(LW)
    T, RH, LW = T[ok], RH[ok], LW[ok]
    F = LW / (eps(RH * ew(T) / 100, T) * SIG * T ** 4)
    lw1 = F * eps(RH * ew(T + 1) / 100, T + 1) * SIG * (T + 1) ** 4
    dLW = float(np.mean(lw1 - LW))
    rho = float(np.nanmean(P)) * 100.0 / (RD * float(np.mean(T)))
    CH = KAP ** 2 / np.log(Z / Z0) ** 2
    Um = float(np.nanmean(U))
    dH = rho * CP * CH * Um
    rows.append(dict(code=c, source=src, n_train_hours=int(ok.sum()), T_mean_C=float(np.mean(T)) - 273.15, P_mean_hPa=float(np.nanmean(P)), U_mean=Um,
                     rho_air=rho, C_H=CH, cloud_factor_mean=float(np.mean(F)), dLW_dT=dLW, dH_dT=dH, c1_phys=dLW + dH))
R = pd.DataFrame(rows)
R.to_csv(OUT / "c1_phys.csv", index=False)
print(R.round(4).to_string(index=False))
