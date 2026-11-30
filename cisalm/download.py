"""Getting the NGFS Phase V inputs (the data are not redistributed in this repository).

Three ways, chosen with `--data` on run_all.py, the CISALM_DATA environment variable, or a prompt:

  iiasa   download automatically from the IIASA NGFS Scenario Explorer (needs pyam-iamc + internet)
  local   use files you exported yourself from the Scenario Explorer web interface
          (IAMC format, CSV or XLSX):   python -m cisalm.download --import IAM_FILE [NIGEM_FILE]
  ask     (default) if the data are missing, ask which of the two you want

Whatever the route, the data are checked for completeness (every series the model needs) and
against a content fingerprint of the data behind results/ (data/FINGERPRINT.json).

    python -m cisalm.download                 # download from IIASA
    python -m cisalm.download --import a.csv  # import a manual export
    python -m cisalm.download --instructions  # what to select in the web interface
    python -m cisalm.download --check         # completeness + fingerprint report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
DB = "ngfs_phase_5"
IAM_FILE, NIGEM_FILE = "ngfs_iam.csv", "ngfs_nigem.csv"
MODES = ("ask", "iiasa", "local")

IAMS = ["GCAM 6.0 NGFS", "MESSAGEix-GLOBIOM 2.0-M-R12-NGFS", "REMIND-MAgPIE 3.3-4.8"]
SCENARIOS = ["Net Zero 2050", "Below 2°C", "Delayed transition", "Nationally Determined Contributions (NDCs)",
             "Current Policies", "Fragmented World", "Low demand"]
GSAT = "AR6 climate diagnostics|Surface Temperature (GSAT)|MAGICCv7.5.3|{}th Percentile"
# Chronic damage variables are deliberately NOT used: the Phase V damage estimates rest on
# Kotz, Levermann & Wenz (2024, Nature), retracted 3 December 2025 (see cisalm/physical.py).
IAM_VARS = [
    "GDP|MER|Counterfactual without damage", "GDP|PPP|Counterfactual without damage",
    "Policy Cost|GDP Loss", "Policy Cost|Consumption Loss", "Price|Carbon",
    "Emissions|CO2", "Emissions|CO2|Energy and Industrial Processes",
    "Primary Energy|Coal", "Primary Energy|Oil", "Primary Energy|Gas",
    GSAT.format("5.0"), GSAT.format("50.0"), GSAT.format("95.0"),
]
IAM_REGIONS = ["World", "GCAM 6.0 NGFS|India", "REMIND-MAgPIE 3.3-4.8|India"]
NIGEM = [f"NiGEM NGFS v1.24.2[{m}]" for m in IAMS]
NIGEM_VARS = [f"{v}{s}" for v in ["Long term real interest rate ; %", "Long term interest rate ; %",
                                  "Inflation rate ; %", "Equity prices"]
              for s in ["", "(transition)", "(physical)", "(combined)"]]
NIGEM_REGIONS = ["World", "India", "NiGEM NGFS v1.24.2|India"]

# Series the model cannot run without (World is required; India and NiGEM only for the India variant)
CORE_SCEN = ["Net Zero 2050", "Below 2°C", "Delayed transition",
             "Nationally Determined Contributions (NDCs)", "Current Policies"]
CORE_VARS = ["GDP|MER|Counterfactual without damage", "Price|Carbon",
             "Emissions|CO2|Energy and Industrial Processes", "Primary Energy|Coal",
             "Primary Energy|Oil", "Primary Energy|Gas", GSAT.format("50.0")]

INSTRUCTIONS = f"""
Manual download from the IIASA NGFS Scenario Explorer (database: NGFS Phase V, '{DB}'):

 1. Open the IIASA NGFS Scenario Explorer (Phase V) in a browser and sign in / accept its terms.
 2. Select
      Models:     {', '.join(IAMS)}
      Scenarios:  {', '.join(SCENARIOS)}
      Regions:    World; GCAM 6.0 NGFS|India; REMIND-MAgPIE 3.3-4.8|India  (India optional)
      Variables:
        {chr(10).join('        ' + v for v in IAM_VARS).lstrip()}
 3. Download in IAMC format (CSV or XLSX).
 4. Optional, for the India NiGEM rate channel only: a second download with
      Models:     {', '.join(NIGEM)}
      Region:     NiGEM NGFS v1.24.2|India
      Variables:  'Long term real interest rate ; %(transition)' (and the other NiGEM variables if wanted)
 5. Import:   python -m cisalm.download --import <iam_file> [<nigem_file>]
"""


# ── fetch ───────────────────────────────────────────────────────────────────
def download():
    try:
        import pyam
    except ImportError as e:
        raise ImportError("Automatic download needs pyam:  pip install pyam-iamc\n"
                          "Or download manually:  python -m cisalm.download --instructions") from e
    DATA.mkdir(exist_ok=True)
    print("Downloading NGFS Phase V from the IIASA Scenario Explorer ...")
    conn = pyam.iiasa.Connection(DB)
    conn.query(model=IAMS, scenario=SCENARIOS, variable=IAM_VARS, region=IAM_REGIONS).to_csv(DATA / IAM_FILE)
    conn.query(model=NIGEM, scenario=SCENARIOS + ["Baseline"], variable=NIGEM_VARS,
               region=NIGEM_REGIONS).to_csv(DATA / NIGEM_FILE)
    _log(f"automatic download via pyam {pyam.__version__}")


def _read_iamc(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=0) if path.suffix.lower() in (".xlsx", ".xls") else pd.read_csv(path)
    df.columns = [str(c).strip() for c in df.columns]
    df = df.rename(columns={c: c.capitalize() for c in df.columns if c.lower() in ("model", "scenario", "region", "variable", "unit")})
    missing = {"Model", "Scenario", "Region", "Variable", "Unit"} - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: not IAMC format, missing columns {sorted(missing)}")
    df = df.rename(columns={c: str(int(float(c))) for c in df.columns if c.replace(".0", "").isdigit()})
    return df


def import_files(iam_path, nigem_path=None):
    """Import manual Scenario Explorer exports (IAMC CSV/XLSX) into data/."""
    DATA.mkdir(exist_ok=True)
    iam = _read_iamc(Path(iam_path))
    iam = iam[iam.Model.isin(IAMS) & iam.Variable.isin(IAM_VARS)]
    iam.to_csv(DATA / IAM_FILE, index=False)
    if nigem_path:
        nig = _read_iamc(Path(nigem_path))
        nig[nig.Model.isin(NIGEM)].to_csv(DATA / NIGEM_FILE, index=False)
    _log(f"manual import of {Path(iam_path).name}" + (f" and {Path(nigem_path).name}" if nigem_path else ""))
    report = completeness()
    if report["missing_core"]:
        raise ValueError("Imported data lack series the model needs:\n  "
                         + "\n  ".join(report["missing_core"][:20]) + INSTRUCTIONS)
    print("Imported. ", "Fingerprint matches the published results." if check() else "")


def _log(how):
    (DATA / "DOWNLOAD_LOG.txt").write_text(
        f"Source: IIASA NGFS Scenario Explorer, database '{DB}' (NGFS Phase V)\n"
        f"Obtained: {date.today().isoformat()} by {how}\n", encoding="utf-8")


# ── checks ──────────────────────────────────────────────────────────────────
def _clean_scen(df):
    df["Scenario"] = df["Scenario"].str.replace("?", "°", regex=False)
    return df


def completeness() -> dict:
    df = _clean_scen(pd.read_csv(DATA / IAM_FILE, encoding="utf-8"))
    have = set(zip(df.Model, df.Scenario, df.Region, df.Variable))
    core = [(m, s, "World", v) for m in IAMS for s in CORE_SCEN for v in CORE_VARS]
    missing = [" / ".join(k) for k in core if k not in have]
    models_ok = sorted({m for m in IAMS if all((m, s, "World", v) in have for s in CORE_SCEN for v in CORE_VARS)})
    return {"missing_core": missing if not models_ok else [], "models_complete": models_ok,
            "nigem": (DATA / NIGEM_FILE).exists()}


def fingerprint(path: Path) -> str:
    """Hash of the numeric content (sorted, rounded), independent of file formatting and source route."""
    df = _clean_scen(pd.read_csv(path, encoding="utf-8"))
    key = ["Model", "Scenario", "Region", "Variable"]
    years = sorted(c for c in df.columns if c[:1].isdigit())
    df = df.sort_values(key)
    vals = np.round(df[years].to_numpy(float), 6)
    h = hashlib.sha256()
    h.update("|".join(df[key].astype(str).agg("|".join, axis=1)).encode())
    h.update(np.nan_to_num(vals, nan=-9e9).tobytes())
    return h.hexdigest()


def check(verbose=False) -> bool:
    ref = DATA / "FINGERPRINT.json"
    if not ref.exists():
        return True
    expected = json.loads(ref.read_text())
    files = [f for f in (IAM_FILE, NIGEM_FILE) if (DATA / f).exists()]
    bad = [f for f in files if fingerprint(DATA / f) != expected.get(f)]
    if bad:
        warnings.warn(f"NGFS data in {bad} differ from those behind results/ (obtained {expected.get('downloaded')}). "
                      "IIASA may have revised the database, or the manual export used a different selection; "
                      "results will not match results/RESULTS.md exactly.", stacklevel=2)
    elif verbose:
        print(f"Fingerprint matches the data behind results/ ({', '.join(files)}).")
    return not bad


# ── entry points ────────────────────────────────────────────────────────────
def _mode():
    m = os.environ.get("CISALM_DATA", "ask").lower()
    if m not in MODES:
        raise ValueError(f"CISALM_DATA must be one of {MODES}")
    return m


def ensure():
    """Called by cisalm.data before the first read. Obtains the data if missing."""
    if (DATA / IAM_FILE).exists():
        return
    mode = _mode()
    if mode == "ask":
        if not sys.stdin or not sys.stdin.isatty():
            mode = "iiasa"
        else:
            print("NGFS scenario data are not in data/. How do you want to get them?\n"
                  "  [1] download automatically from IIASA (needs pyam-iamc and internet)\n"
                  "  [2] I will download them manually from the Scenario Explorer website\n")
            mode = "iiasa" if input("Choose 1 or 2 [1]: ").strip() in ("", "1") else "local"
    if mode == "iiasa":
        download()
        check(verbose=True)
    else:
        raise FileNotFoundError("No NGFS data in data/." + INSTRUCTIONS)


def has_nigem() -> bool:
    return (DATA / NIGEM_FILE).exists()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--import", dest="imp", nargs="+", metavar="FILE", help="IAM export [NiGEM export]")
    g.add_argument("--instructions", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.instructions:
        print(INSTRUCTIONS)
    elif a.imp:
        import_files(*a.imp[:2])
    elif a.check:
        print(json.dumps(completeness(), indent=1))
        check(verbose=True)
    else:
        download()
        check(verbose=True)


if __name__ == "__main__":
    main()
