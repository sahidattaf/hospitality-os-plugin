# Note on the pilot scripts

## What these files are

`run-synthetic-pilot.py` and `finalize-pap-labels.py` are archival evidence. Each matches its recorded SHA-256:

| Script | Manifest | Bytes | SHA-256 |
|---|---|---:|---|
| `run-synthetic-pilot.py` | `ARTIFACT-SHA256.csv` | 35068 | `8FEB4263155EFA778D15EB597630EEDF06209D0BB7B578095E235A307CB53375` |
| `finalize-pap-labels.py` | `REVISION-ARTIFACT-SHA256.csv` | 16262 | `0A599BC51F4616E7E95EBF25896407C99851D4BF3C2F5C5833771988C4D9A1BC` |

## Not runnable from this repository

Do not expect these scripts to run from a clone. They depend on `Gate-6A-package-byte-inventory.csv`, which is not in this repository, and on local paths on the machine where the pilot ran.

## Synthetic data

All customer data, budgets and service times in the pilot are synthetic.

## Original review and report files

The original `OWNER-REVIEW.md` and `TEST-REPORT.md` listed in `ARTIFACT-SHA256.csv` were not recovered. The current files of those names match `REVISION-ARTIFACT-SHA256.csv`.
