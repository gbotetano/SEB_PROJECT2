"""Summary of make reproduce: one row per table group (configs/detail/reproduce.yaml, files <WS>/reproduce/table_<name>.csv) and one row for the
smoke re-run (<WS>/smoke/smoke_compare.csv): files compared, equal, differing, missing, max |difference| over the numeric columns, and the
expected outcome declared in configs/detail/reproduce.yaml (equal | rounding: |diff| <= 1e-12 | provenance: informative) and the verdict.
Writes <WS>/reproduce/REPRODUCE_REPORT.csv and <WS>/reproduce/REPRODUCE_DETAIL.csv. Usage: python src/metrics/reproduce_report.py <WS>"""
import sys
from pathlib import Path
import pandas as pd

W = Path(sys.argv[1])
RD = W / "reproduce"
EQ = ["identical (md5)", "equal values", "equal values (+ columns added later: shared columns equal)"]
rows, det = [], []
for f in sorted(RD.glob("table_*.csv")):
    d = pd.read_csv(f)
    det.append(d)
    mx = pd.to_numeric(d["max_abs_diff"], errors="coerce") if "max_abs_diff" in d else pd.Series(dtype=float)
    rows.append(dict(part=f.stem, files=len(d), equal=int(d.status.isin(EQ).sum()), differ=int((~d.status.isin(EQ) & ~d.status.str.startswith("MISSING")).sum()),
                     missing=int(d.status.str.startswith("MISSING").sum()), max_abs_diff=mx.max() if mx.notna().any() else 0.0,
                     expected=d.expected.iloc[0], seconds=d.seconds_group.iloc[0]))
s = W / "smoke" / "smoke_compare.csv"
if s.exists():
    d = pd.read_csv(s)
    det.append(d.assign(group="smoke_qqg"))
    rows.append(dict(part="smoke_qqg (from-scratch re-run, QQG member 123)", files=len(d), equal=int(d.status.isin(EQ).sum()),
                     differ=int((~d.status.isin(EQ) & ~d.status.str.startswith("MISSING")).sum()), missing=int(d.status.str.startswith("MISSING").sum()),
                     max_abs_diff=pd.to_numeric(d.max_abs_diff, errors="coerce").max() if "max_abs_diff" in d else None, expected="equal", seconds=None))
R = pd.DataFrame(rows)
RD.mkdir(parents=True, exist_ok=True)
R.to_csv(RD / "REPRODUCE_REPORT.csv", index=False)
if det:
    pd.concat(det, ignore_index=True).to_csv(RD / "REPRODUCE_DETAIL.csv", index=False)
pd.set_option("display.width", 200)
if R.empty:
    raise SystemExit("no comparison found in " + str(RD))
def verdict(r):
    if r.expected == "provenance":
        return "info (git provenance of the original repository)"
    if r.missing:
        return "FAIL (missing)"
    if r.expected == "rounding":
        return "pass (|diff| <= 1e-12)" if (r.max_abs_diff or 0) <= 1e-12 else "FAIL"
    return "pass (equal)" if r.differ == 0 else "FAIL"


R["verdict"] = [verdict(r) for r in R.itertuples()]
R.to_csv(RD / "REPRODUCE_REPORT.csv", index=False)
print(R[["part", "files", "equal", "differ", "missing", "max_abs_diff", "expected", "verdict"]].to_string(index=False))
bad = R[R.verdict.str.startswith("FAIL")]
chk = R[R.expected != "provenance"]
print(f"\n{len(R)} parts; failed: {len(bad)}; max |diff| over the parts expected equal or rounding = {pd.to_numeric(chk.max_abs_diff, errors='coerce').max()}")
sys.exit(1 if len(bad) else 0)
