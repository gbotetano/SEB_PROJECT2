"""Teacher (COSIPY member) daily targets from the data release instead of the hourly NetCDF runs.
If the environment variable TEACHER_DAILY_DIR is set, the scripts read <TEACHER_DAILY_DIR>/<CODE>_m<MEMBER>_daily.csv
(data_release_SEB_PROJECT_part2: cosipy_daily_fullprec/, full float precision) instead of hru_ext_v1/runs_t2*/.../*.nc.
The CSV columns are the same daily aggregates the scripts compute from the hourly runs (SMB = sum of the area-weighted hourly MB over the local day
(t - 1 h).floor; albedo_noon = mean over the hours ending 11-14; snow_cover = daily mean area fraction with SNOWHEIGHT > 0.01 m)."""
import os
from pathlib import Path
import pandas as pd


def enabled():
    return bool(os.environ.get("TEACHER_DAILY_DIR"))


def load(code, member):
    f = Path(os.path.expandvars(os.environ["TEACHER_DAILY_DIR"])) / f"{code}_m{int(member):04d}_daily.csv"
    D = pd.read_csv(f, parse_dates=["date_local"]).set_index("date_local")
    D.index.name = None
    return D, str(f)
