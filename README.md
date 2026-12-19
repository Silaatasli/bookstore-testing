# Online Bookstore: Software Testing Project

Test engineering project for the supplied Online Bookstore application (`bookstore/pricing.py`,
`bookstore/orders.py`). The functional requirements in Section 4 of the project brief are the test oracle; the
implementation is not treated as the specification.

Team: Sıla Atasli, Yonca Yürükçü.

## Project structure

```
bookstore/              application under test (corrected; original code at tag baseline-original)
tests/
  test_starter.py       supplied starter tests (unchanged)
  test_pricing.py       pricing tests (decision tables, boundary values, order totals)
  test_orders.py        order and lifecycle tests (partitions, boundary values, state transitions)
demo/flaky/             separate flaky-test demonstration (not collected by pytest or CI)
docs/                   test designs, traceability, defect reports, coverage, mutation and CI documents
evidence/               raw terminal outputs and logs of every experiment
.github/workflows/      CI workflow (tests.yml)
requirements.txt
```

## Setup

Run all commands from this directory (the one that contains `requirements.txt`), with Python 3.12.

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (macOS / Linux)
python -m pip install -r requirements.txt
```

## Running the final tests

```
python -m pytest -v
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

Expected result: 97 passed; statement coverage 50/50, branch coverage 26/26.

## Reproducing the experiments

| Experiment | Command | Output |
|---|---|---|
| Mutation, orders | `python evidence/mutation/mutate_orders.py` | `evidence/mutation/orders-mutants.md`, `orders-mutants-raw.txt` |
| Mutation, pricing | `python evidence/mutation/mutate_pricing.py` | `evidence/mutation/pricing-mutants.md`, `pricing-mutants-raw.txt` |
| Flaky-test demonstration | `python evidence/flaky/run_flaky_demo.py` | `evidence/flaky/flaky-results.md`, `flaky-raw.txt` |
| Traceability matrix | `python evidence/traceability/trace_requirements.py` | `evidence/traceability/requirements-to-tests.txt` |

The mutation scripts apply each mutant to a temporary copy of the project, so the files in `bookstore/` are never
modified.

The original starter code and tests are kept at the Git tag `baseline-original` (`git checkout baseline-original`).

## Documents

| Document | Contents |
|---|---|
| `docs/test-design-pricing.md` | pricing requirements, decision tables, partitions, boundary values, order total cases |
| `docs/orders-test-design.md` | orders partitions, boundary values, state-transition table |
| `docs/traceability.md` | requirements-to-tests matrix |
| `docs/defects.md` | defect reports DEF-P1, DEF-O1, DEF-O2 |
| `docs/coverage.md` | statement and branch coverage before and after, interpretation |
| `docs/mutation.md` | mutation experiment, scores, analysis |
| `docs/ci.md` | workflow inspection and the three CI runs |
| `evidence/flaky/README.md` | flaky-test investigation |

## Evidence

| Folder | Contents |
|---|---|
| `evidence/baseline/` | starter tests and coverage on the original code |
| `evidence/phase-a/` | expanded suite on the original code, before any fix |
| `evidence/phase-b/` | test runs after each defect fix |
| `evidence/coverage/` | terminal and XML coverage reports |
| `evidence/mutation/` | mutation scripts, result tables, raw logs |
| `evidence/ci/` | metadata and logs of the CI runs |
| `evidence/flaky/` | flaky demonstration runner and results |
| `evidence/traceability/` | traceability script and output |
