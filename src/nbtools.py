"""Helpers of the notebooks (notebooks/*.ipynb): locate the repository, read results/, save manuscript tables and figures, print every
manuscript number with the name of its table / figure, and list what is still missing. No computation of any experiment lives here.
Paths: results/ and figures/ of the repository; the data releases in $SEB_DATA (default <repo>/data)."""
import hashlib
import os
import subprocess
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "results"
TAB = RES / "tables"
FIG = REPO / "figures"
DATA = Path(os.environ.get("SEB_DATA", str(REPO / "data")))
PENDING = []
RELEASES = {   # asset name: (URL, md5)
    "data_release_SEB_PROJECT.zip": ("https://github.com/gbotetano/SEB_PROJECT2/releases/download/v2.0/data_release_SEB_PROJECT.zip",
                                     "4b7b853eec8b958f5233519e11733e7a"),
    "data_release_SEB_PROJECT_part2.zip": ("https://github.com/gbotetano/SEB_PROJECT2/releases/download/v2.0/data_release_SEB_PROJECT_part2.zip",
                                           "1e6bfa3ca6a39652d4e44fe7b7e58e48"),
    "weights_SEB_PROJECT2.zip": ("https://github.com/gbotetano/SEB_PROJECT2/releases/download/v2.0/weights_SEB_PROJECT2.zip",
                                 "aef5c7830a45c1c56037a944a6b13d15"),
    "results_large_SEB_PROJECT2.zip": ("https://github.com/gbotetano/SEB_PROJECT2/releases/download/v2.0/results_large_SEB_PROJECT2.zip",
                                       "f9bb0b8899e12cbd770a85e27c84f25e"),
}
# documented fallback for the part-1 data (same file, same md5): the earlier release
FALLBACK = {"data_release_SEB_PROJECT.zip": "https://github.com/gbotetano/SEB_PROJECT/releases/download/v1.0/data_release_SEB_PROJECT.zip"}
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)


def load(rel, **kw):
    """A CSV of results/ (path relative to results/); None (and noted as pending) if it does not exist yet."""
    p = RES / rel
    if not p.exists():
        PENDING.append(rel)
        print(f"PENDING: results/{rel} not found")
        return None
    return pd.read_csv(p, **kw)


def table(name, df, caption=""):
    """Saves a manuscript table as results/tables/<name>.csv and prints it with its name."""
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / f"{name}.csv", index=False)
    print(f"[{name}] {caption}  -> results/tables/{name}.csv")
    print(df.to_string(index=False, max_rows=60))
    return df


def number(name, label, value, fmt="{:.3f}"):
    """Prints one manuscript number with the table / figure it belongs to."""
    v = fmt.format(value) if isinstance(value, (int, float)) and fmt else value
    print(f"[{name}] {label} = {v}")


def figure(name, fig):
    """Saves a manuscript figure as figures/<name>.png (300 dpi)."""
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=300, bbox_inches="tight")
    print(f"[{name}] -> figures/{name}.png")


def pending():
    print("pending inputs:", PENDING if PENDING else "none")


def _md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_data(download=True):
    """Downloads (if missing and download=True), checks (md5) and unpacks the data releases into $SEB_DATA. Returns a table of the assets."""
    DATA.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (url, md5) in RELEASES.items():
        z, d = DATA / name, DATA / name[:-4]
        if not d.exists() and not z.exists() and download:
            subprocess.run(["curl", "-fsSL", "-o", str(z), url], check=False)
            if not z.exists() and name in FALLBACK:
                subprocess.run(["curl", "-fsSL", "-o", str(z), FALLBACK[name]], check=False)
        ok = _md5(z) == md5 if z.exists() else None
        if z.exists() and ok and not d.exists():
            subprocess.run(["unzip", "-q", str(z), "-d", str(DATA)], check=True)
        rows.append(dict(asset=name, url=url, md5_expected=md5, zip_present=z.exists(), md5_ok=ok, unpacked=d.exists()))
    return pd.DataFrame(rows)
