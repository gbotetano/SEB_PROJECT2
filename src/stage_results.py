"""Stages the delivered result tables of results/core/ into the workspace outputs directory (OUT = ${gia_root}/model_v8_dev/m2/seb), at the
path where the scripts of src/ wrote them (column `source` of results/core/FILES.csv). Files are COPIED (never linked: a script that
rewrites a table must not touch the repository copy). Existing files are left as they are (the data-release links of make_workspace.py
win). Rows whose source is ${cosipy_v8}/... are skipped (they come from the data release).
Usage: python src/stage_results.py [--only <glob on source> ...]
Run after make_workspace.py; `make workspace` does both."""
import fnmatch
import shutil
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p2paths import OUT, REPO  # noqa: E402

RES = Path(REPO) / "results" / "core"
only = sys.argv[sys.argv.index("--only") + 1:] if "--only" in sys.argv else None
F = pd.read_csv(RES / "FILES.csv")
n = skip = 0
for f, s in zip(F.file, F.source):
    if s.startswith("${"):
        continue
    if only and not any(fnmatch.fnmatch(s, g) for g in only):
        continue
    t = Path(OUT) / s
    if t.exists() or t.is_symlink():
        skip += 1
        continue
    t.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(RES / f, t)
    n += 1
print(f"stage_results: {n} files copied into {OUT}, {skip} already present")
