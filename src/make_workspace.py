"""Builds the workspace the scripts expect from the two unpacked data releases (symbolic links, nothing copied).
Usage: python make_workspace.py <data_release_SEB_PROJECT> <data_release_SEB_PROJECT_part2> <gia_root> <cosipy_v8>
Every release file whose release_manifest.csv 'source' is a plain ${gia_root}/... or ${cosipy_v8}/... path is linked there;
part2/cosipy_daily_fullprec is linked as ${gia_root}/cosipy_daily_fullprec. Then:
  export gia_root=<gia_root> cosipy_v8=<cosipy_v8> TEACHER_DAILY_DIR=<gia_root>/cosipy_daily_fullprec \
         MEMBER_PARAMS_CSV=<data_release_SEB_PROJECT>/cosipy/member_parameters_v21.csv"""
import os
import re
import sys
from pathlib import Path
import pandas as pd

R1, R2, G, V = (Path(x).resolve() for x in sys.argv[1:5])
n = 0
for R in (R1, R2):
    for _, r in pd.read_csv(R / "release_manifest.csv").iterrows():
        m = re.fullmatch(r"\$\{(gia_root|cosipy_v8)\}/(\S+)", str(r.source).strip())
        if not m:
            continue
        t = (G if m.group(1) == "gia_root" else V) / m.group(2)
        t.parent.mkdir(parents=True, exist_ok=True)
        if not t.exists():
            t.symlink_to(R / r.file)
            n += 1
t = G / "cosipy_daily_fullprec"
if not t.exists():
    t.symlink_to(R2 / "cosipy_daily_fullprec")
print(n, "files linked; gia_root =", G, "cosipy_v8 =", V)
