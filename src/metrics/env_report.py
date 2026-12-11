"""Prints (and optionally writes as CSV) the software and hardware versions of the current environment: OS, CPU, Python, key packages,
torch, CUDA and cuDNN as seen by torch, and the GPU (torch.cuda + nvidia-smi) when one is visible.
Usage: python src/metrics/env_report.py [out.csv]      (make env_check)"""
import importlib
import platform
import subprocess
import sys

import pandas as pd


def _os():
    try:
        d = dict(ln.strip().split("=", 1) for ln in open("/etc/os-release") if "=" in ln)
        return d.get("PRETTY_NAME", "").strip('"')
    except OSError:
        return platform.platform()


def _cpu():
    try:
        for ln in open("/proc/cpuinfo"):
            if ln.startswith("model name"):
                return ln.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


rows = [("os", _os()), ("kernel", platform.release()), ("cpu", _cpu()), ("python", sys.version.split()[0])]
for m in ("numpy", "pandas", "scipy", "xarray", "netCDF4", "matplotlib", "yaml", "nbformat", "optuna"):
    try:
        rows.append((m, getattr(importlib.import_module(m), "__version__", "?")))
    except ImportError:
        rows.append((m, "not installed"))
import torch  # noqa: E402

rows += [("torch", torch.__version__), ("torch.version.cuda", str(torch.version.cuda)), ("cudnn", str(torch.backends.cudnn.version())),
         ("cuda_available", str(torch.cuda.is_available()))]
if torch.cuda.is_available():
    rows.append(("gpu (torch)", torch.cuda.get_device_name(0)))
    try:
        q = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
        rows.append(("gpu (nvidia-smi: name, driver, memory)", q.stdout.strip()))
        v = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
        rows.append(("cuda driver version (nvidia-smi)", next((x.split("CUDA Version:")[1].split("|")[0].strip() for x in v.splitlines() if "CUDA Version" in x), "?")))
    except OSError:
        pass
D = pd.DataFrame(rows, columns=["item", "version"])
print(D.to_string(index=False))
if len(sys.argv) > 1:
    D.to_csv(sys.argv[1], index=False)
