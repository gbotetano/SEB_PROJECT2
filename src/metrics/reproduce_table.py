"""Regenerates one table group of configs/detail/reproduce.yaml in the workspace and compares it with the delivered copy in results/core/.
Steps: (1) the outputs of the group (globs on the `source` column of results/core/FILES.csv, i.e. paths inside the outputs directory
${gia_root}/model_v8_dev/m2/seb) are deleted from the workspace, so a stale staged copy can never pass as regenerated; (2) the commands of
the group run from the repository root; (3) every output is compared with its delivered copy (src/metrics/compare_tables.py).
Writes <REPRO_DIR>/table_<name>.csv (default REPRO_DIR = ${gia_root}/../reproduce). Exit 1 if a command fails or an output is missing;
numeric differences are reported, not fatal (the final verdict is in make reproduce's report).
Usage: python src/metrics/reproduce_table.py <name> | --list"""
import fnmatch
import os
import subprocess
import sys
import time
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_tables import compare  # noqa: E402
from p2paths import GIA, OUT, REPO  # noqa: E402
from p2config import load_yaml  # noqa: E402

REG = load_yaml(Path(REPO) / "configs" / "detail" / "reproduce.yaml")["tables"]
if sys.argv[1] == "--list":
    print(" ".join(f"table_{k}" for k in REG))
    sys.exit(0)
name = sys.argv[1]
if name not in REG:
    raise SystemExit(f"unknown table group {name}; known: {' '.join(REG)}")
E = REG[name]
RD = Path(os.environ.get("REPRO_DIR", str(Path(GIA).parent / "reproduce")))
RD.mkdir(parents=True, exist_ok=True)
F = pd.read_csv(Path(REPO) / "results" / "core" / "FILES.csv")
pairs = [(s, f) for s, f in zip(F.source, F.file) if any(fnmatch.fnmatch(s, g) for g in E.get("outputs", []))]
extra = [(s, f) for s, f in E.get("extra", [])]          # outputs compared with a file outside results/core (e.g. results/core/retrain)
if not pairs and not extra:
    raise SystemExit(f"{name}: no delivered file matches {E['outputs']}")
for s, _ in pairs + extra:
    p = Path(OUT) / s
    if p.is_file() and not p.is_symlink():
        p.unlink()
t0 = time.time()
rc = 0
for c in E["run"]:
    print(f"[{name}] $ {c}", flush=True)
    r = subprocess.run(c, shell=True, cwd=REPO)
    if r.returncode:
        print(f"[{name}] FAILED (exit {r.returncode}): {c}", flush=True)
        rc = 1
        break
sec = time.time() - t0
rows = [dict(group=name, source=s, **compare(Path(OUT) / s, Path(REPO) / "results" / "core" / f)) for s, f in pairs] + \
       [dict(group=name, source=s, **compare(Path(OUT) / s, Path(REPO) / f)) for s, f in extra]
D = pd.DataFrame(rows)
D["seconds_group"] = round(sec, 1)
D["expected"] = E.get("expected", "equal")
D["note"] = E.get("note", "")
D.to_csv(RD / f"table_{name}.csv", index=False)
n_eq = int(D.status.isin(["identical (md5)", "equal values", "equal values (+ columns added later: shared columns equal)"]).sum())
miss = int(D.status.str.startswith("MISSING").sum())
mx = pd.to_numeric(D.get("max_abs_diff"), errors="coerce").max()
print(f"[{name}] {len(D)} files: {n_eq} equal, {len(D) - n_eq - miss} differ, {miss} missing; max |diff| = {mx}; {sec:.0f} s", flush=True)
if len(D) - n_eq:
    print(D[~D.status.isin(["identical (md5)", "equal values", "equal values (+ columns added later: shared columns equal)"])][[c for c in ("source", "status", "max_abs_diff", "worst_column", "nan_mismatch",
                                                                           "text_mismatch", "timing_cols") if c in D]].to_string(index=False))
sys.exit(1 if rc or miss else 0)
