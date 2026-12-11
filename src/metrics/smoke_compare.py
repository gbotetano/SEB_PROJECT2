"""Smoke re-run (src/metrics/smoke_qqg.sh): every table regenerated from scratch for QQG member 123 vs the delivered copy in results/core
(rows of QQG / member 123 only; for ML1 / ML2 the 2 re-run seeds). Max |difference| over every shared numeric column (measured run
times excluded), NaN and text mismatches. Writes <SMOKE_WS>/smoke_compare.csv; exit code 1 if any numeric difference is not 0 or a table is
missing. Usage: python src/metrics/smoke_compare.py <SMOKE_WS>"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_tables import TIME, compare  # noqa: E402
from p2paths import REPO  # noqa: E402
from p2config import seeds  # noqa: E402

W = Path(sys.argv[1])
G = W / "gia_root" / "model_v8_dev" / "m2" / "seb"
RES = Path(REPO) / "results" / "core"
PS = RES / "per_seed" / "structured"
S = seeds()["structured_starts"]


def sub(d):
    d = d[d.code == "QQG"] if "code" in d else d
    d = d[d.teacher == "COSIPY"] if "teacher" in d else d       # the smoke re-run has the COSIPY teacher only (P2_MEMBERS)
    return d[d.member == 123] if "member" in d else d


def cmp_rows(name, new, old, keys):
    r = dict(table=name, regenerated=str(new), delivered=str(old))
    if not Path(new).exists():
        return dict(r, status="MISSING (not regenerated)")
    a, b = sub(pd.read_csv(new)), sub(pd.read_csv(old))
    if "seed" in keys:
        b = b[b.seed.isin(a.seed.unique())]
    m = a.merge(b, on=keys, suffixes=("_new", "_del"))
    cols = [c[:-4] for c in m.columns if c.endswith("_new") and c[:-4] + "_del" in m and not any(t in c.lower() for t in TIME)]
    num = [c for c in cols if pd.api.types.is_numeric_dtype(m[c + "_new"]) and pd.api.types.is_numeric_dtype(m[c + "_del"])]
    d = 0.0
    for c in num:
        x, y = m[c + "_new"].astype(float).to_numpy(), m[c + "_del"].astype(float).to_numpy()
        k = ~np.isnan(x) & ~np.isnan(y)
        if k.any():
            d = max(d, float(np.max(np.abs(x[k] - y[k]))))
    nanm = sum(int((m[c + "_new"].isna() != m[c + "_del"].isna()).sum()) for c in num)
    txt = [c for c in cols if c not in num and (m[c + "_new"].astype(str) != m[c + "_del"].astype(str)).any()]
    ok = len(m) == len(b) == len(a) and d == 0 and nanm == 0
    return dict(r, status="equal values" if ok else "values differ", rows_regenerated=len(a), rows_delivered=len(b), rows_matched=len(m),
                numeric_cols=len(num), max_abs_diff=d, nan_mismatch=nanm, text_cols_differing=" ".join(txt))


R = []
for s in S:
    nd = G if s == S[0] else G / "multistart" / f"s{s}"
    dd = PS / f"s{s}"
    R.append(dict(start=s, **cmp_rows("student_oerlemans", nd / "student/student_oerlemans_dSMB.csv", dd / "student/student_oerlemans_dSMB.csv",
                                      ["variant", "code", "teacher", "member"])))
    R.append(dict(start=s, **cmp_rows("lupi", nd / "lupi/lupi_members.csv", dd / "lupi/lupi_members.csv", ["fit", "code", "teacher", "member"])))
    old = dd / "lupi_phase" / ("lupi_phase_QQG_rerun.csv" if s == S[0] else "lupi_phase_QQG.csv")   # start 1: the rerun is the delivered input
    R.append(dict(start=s, **cmp_rows("lupi_phase (c1 free)", nd / "lupi_phase/lupi_phase_QQG.csv", old, ["fit", "code", "teacher", "member"])))
    R.append(dict(start=s, **cmp_rows("lupi_phase (c1 physical)", nd / "lupi_phase/lupi_phase_c1fix_QQG.csv", dd / "lupi_phase/lupi_phase_c1fix_QQG.csv",
                                      ["fit", "code", "teacher", "member"])))
R.append(dict(start="all", **cmp_rows("lupi_phase_members", G / "lupi_phase/lupi_phase_members.csv", PS / "s20261210/lupi_phase/lupi_phase_members.csv",
                                      ["fit", "code", "teacher", "member"])))
R.append(dict(start="all", **cmp_rows("multistart_members_best", G / "multistart/multistart_members_best.csv", RES / "tables/multistart_members_best.csv",
                                      ["family", "best", "code", "teacher", "member"])))
R.append(dict(start="all", **cmp_rows("ti_teacher_dSMB (DD / PDD)", G / "p0/ti_teacher_dSMB.csv", RES / "tables/ti_teacher_dSMB.csv", ["code", "teacher", "member"])))
for net in ("ML1", "ML2"):
    R.append(dict(start="seeds 20261210-11", **cmp_rows(f"{net} rows (P0b, val + test)", W / "gia_root/test_ml/rows" / f"QQG_m0123_{net}_main.csv",
                                                       RES / "per_seed/ml_p0b/rows" / f"QQG_m0123_{net}_main.csv", ["code", "member", "model", "variant", "seed"])))
for t in ("test_structured_QQG.csv", "test_obs_teacher_QQG.csv", "series_struct_QQG.csv"):
    R.append(dict(start="all", table=f"dasc/{t} (whole file)", **compare(G / "dasc" / t, RES / "tables" / t)))
out = pd.DataFrame(R)
out.to_csv(W / "smoke_compare.csv", index=False)
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 40)
print(out[[c for c in ("start", "table", "status", "rows_matched", "max_abs_diff", "nan_mismatch", "text_cols_differing", "text_mismatch") if c in out]].to_string(index=False))
bad = out[~out.status.isin(["equal values", "identical (md5)"])]
print(f"smoke compare: {len(out)} tables, {len(bad)} not equal; max |diff| = {out.max_abs_diff.max()}")
sys.exit(1 if len(bad) else 0)
