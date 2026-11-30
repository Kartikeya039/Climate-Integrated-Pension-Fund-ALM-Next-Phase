# Data

The NGFS scenario data are **not redistributed** in this repository. You get them yourself from the IIASA NGFS Scenario Explorer (database `ngfs_phase_5`, NGFS Phase V), in one of two ways.

| Route | How | Needs |
|---|---|---|
| **Automatic** | `python -m cisalm.download`, or simply run the model and choose option 1 | `pyam-iamc`, internet |
| **Manual** | Export from the Scenario Explorer website in IAMC format (CSV or XLSX), then `python -m cisalm.download --import <iam_file> [<nigem_file>]`. `python -m cisalm.download --instructions` lists exactly what to select | a browser; `openpyxl` for XLSX |

If the data are missing when you run the model, it asks which route you want. To skip the prompt, for example in scripts or CI, use `python run_all.py --data iiasa` or `--data local`, or set `CISALM_DATA=iiasa|local`.

Every import is checked in two ways:

- **Completeness.** All five scenarios and the core variables must be present for at least one IAM, World region (`python -m cisalm.download --check`). The India region and the NiGEM file are optional; without NiGEM, the India NiGEM rate variant is skipped.
- **Fingerprint.** `FINGERPRINT.json` hashes the numeric content of the data behind `results/` (obtained 2026-11-30). The automatic and manual routes give the same fingerprint for the same selection. If IIASA revises the database, or your export differs, the model warns you that results will not match `results/RESULTS.md`.

The data remain subject to the NGFS/IIASA terms of use and are not covered by this repository's code licence. Please cite:

> NGFS (2024). NGFS Climate Scenarios, Phase V. Network for Greening the Financial System. Data via the IIASA NGFS Scenario Explorer.
