"""Compares regenerated CSV tables with the delivered copies of results/core/: md5, then (if the bytes differ) the largest absolute
difference over the numeric columns, the number of NaN mismatches and of differing text cells. Rows are compared in file order; if the
row order differs, both tables are sorted by their text / integer columns and compared again.
Columns whose name contains a timing word (sec, time, minutes, wall, seconds, date_run) are measured run times: reported separately
(they are never expected to be equal) and excluded from max_abs_diff.
CLI: python src/metrics/compare_tables.py <regenerated.csv> <delivered.csv>"""
import hashlib
import sys
from pathlib import Path
import numpy as np
import pandas as pd

TIME = ("sec", "time", "minutes", "wall", "seconds", "date_run", "host", "slurm_job")


def _md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def _cmp_frames(a, b):
    num, txt, timing = [], [], []
    for c in a.columns:
        if c not in b.columns:
            continue
        if any(t in c.lower() for t in TIME):
            timing.append(c)
        elif pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            num.append(c)
        else:
            txt.append(c)
    d, nanmis, tmis, worst = 0.0, 0, 0, ""
    for c in num:
        x, y = a[c].astype(float).to_numpy(), b[c].astype(float).to_numpy()
        nanmis += int((np.isnan(x) != np.isnan(y)).sum())
        k = ~np.isnan(x) & ~np.isnan(y)
        if k.any():
            v = float(np.max(np.abs(x[k] - y[k])))
            if v > d:
                d, worst = v, c
    for c in txt:
        both_null = a[c].isna().to_numpy() & b[c].isna().to_numpy()
        tmis += int(((a[c].astype(str).to_numpy() != b[c].astype(str).to_numpy()) & ~both_null).sum())
    return dict(max_abs_diff=d, worst_column=worst, nan_mismatch=nanmis, text_mismatch=tmis, numeric_cols=len(num), timing_cols=" ".join(timing))


def compare(new, old):
    """One row (dict) for the pair regenerated / delivered."""
    r = dict(regenerated=str(new), delivered=str(old))
    if not Path(new).exists():
        return dict(r, status="MISSING (not regenerated)")
    if _md5(new) == _md5(old):
        return dict(r, status="identical (md5)", max_abs_diff=0.0, nan_mismatch=0, text_mismatch=0)
    if not str(old).endswith(".csv"):
        return dict(r, status="bytes differ (not a CSV)")
    a, b = pd.read_csv(new, low_memory=False), pd.read_csv(old, low_memory=False)
    r.update(rows_regenerated=len(a), rows_delivered=len(b))
    if len(a) != len(b):
        return dict(r, status="row count differs")
    a, b = a.reset_index(drop=True), b.reset_index(drop=True)
    m = _cmp_frames(a, b)
    if m["text_mismatch"] or m["nan_mismatch"]:
        keys = [c for c in b.columns if c in a.columns and not pd.api.types.is_float_dtype(b[c])]
        if keys:
            m2 = _cmp_frames(a.sort_values(keys, kind="stable").reset_index(drop=True), b.sort_values(keys, kind="stable").reset_index(drop=True))
            if m2["text_mismatch"] + m2["nan_mismatch"] < m["text_mismatch"] + m["nan_mismatch"]:
                m = dict(m2, note="rows sorted by key columns")
    lost = sorted(set(b.columns) - set(a.columns))          # delivered columns the regenerated table lacks
    added = sorted(set(a.columns) - set(b.columns))         # columns added by a later version of the script
    ok = m["max_abs_diff"] == 0 and not m["nan_mismatch"] and not m["text_mismatch"] and not lost
    st = ("equal values" + (" (+ columns added later: shared columns equal)" if added else "")) if ok else "values differ"
    return dict(r, status=st, columns_missing=" ".join(lost), columns_added=" ".join(added), **m)


if __name__ == "__main__":
    print(pd.Series(compare(sys.argv[1], sys.argv[2])).to_string())
