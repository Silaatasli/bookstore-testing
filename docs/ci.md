# Continuous Integration

## Workflow inspection (`.github/workflows/tests.yml`)

| Element | Setting | What it means |
|---|---|---|
| Trigger | `on: [push, pull_request]` | Runs on every push to any branch (tag pushes included) and on every pull request. No branch filter. |
| Runner | `runs-on: ubuntu-latest` | GitHub-hosted Linux runner. Our runs used image `ubuntu-26.04` (from the logs). |
| Checkout | `actions/checkout@v4` | Fetches the pushed commit. |
| Python version | `actions/setup-python@v5` with `python-version: '3.12'` | Latest 3.12 patch release; our runs used CPython 3.12.16 (locally we used 3.12.10). |
| Installation | `python -m pip install -r requirements.txt` | Installs pytest and pytest-cov from `requirements.txt` (runs installed pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0). No dependency cache, so every run installs from scratch. |
| Tests | `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Runs the whole `tests/` directory verbosely. A failing test makes pytest exit with code 1, which fails the job. |
| Coverage | `--cov=bookstore --cov-branch`, terminal and XML reports | Measures statement and branch coverage of `bookstore/`. There is no minimum coverage threshold (`--cov-fail-under`), so coverage is reported but never fails the build. |
| Artifact upload | `actions/upload-artifact@v4`, `if: always()`, name `coverage`, path `coverage.xml` | Uploads the XML coverage report even when the test step fails, so a red run still has its coverage report. |

Observations:

- The workflow uses a single Python version and a single OS; it does not check other versions.
- The same command is used locally and in CI, so local and CI results can be compared directly. Our local and CI
  results matched in every run (baseline: 2 passed / 54% combined; final: 97 passed / 100%).

## Three CI runs

| # | Purpose | Branch | Commit | Result | Tests | Run |
|---|---|---|---|---|---|---|
| 1 | Corrected application and final test suite | `main` | `2b5dea7` | success | 97 passed | https://github.com/Silaatasli/bookstore-testing/actions/runs/48975420161 |
| 2 | Temporary fault introduced | `ci-fault-demo` | `9e3aae7` | failure | 4 failed, 93 passed | https://github.com/Silaatasli/bookstore-testing/actions/runs/48980249345 |
| 3 | Fault removed, correct code restored | `ci-fault-demo` | `dbe92e2` | success | 97 passed | https://github.com/Silaatasli/bookstore-testing/actions/runs/48980480695 |

Evidence: `evidence/ci/run1-success-48975420161.{json,log}`, `evidence/ci/run2-fault-48980249345.{json,log}`,
`evidence/ci/run2-fault-48980249345-failed.log` (failed step only), `evidence/ci/run3-restored-48980480695.{json,log}`.
Each `.json` file is the run metadata from `gh run view --json`; each `.log` file is the full job log from
`gh run view --log`.

Screenshots of the GitHub Actions pages (`evidence/ci/screenshots/`):

| File | Shows |
|---|---|
| `run1-success.png` | run 1 summary: commit `2b5dea7` on `main`, status Success, `coverage` artifact |
| `run2-failure-summary.png` | run 2 summary: commit `9e3aae7` on `ci-fault-demo`, status Failure, error annotation "Process completed with exit code 1", `coverage` artifact still uploaded |
| `run2-failure-log.png` | run 2 test step log: the four `FAILED` lines and `4 failed, 93 passed` |
| `run3-restored.png` | run 3 summary: commit `dbe92e2` on `ci-fault-demo`, status Success |

All three runs also show a warning annotation from GitHub that the actions `checkout@v4`, `setup-python@v5` and
`upload-artifact@v4` target Node.js 20, which is deprecated. It concerns the action versions in the workflow, not the
tests, and did not affect any result.

The fault was pushed to a separate branch, `ci-fault-demo`, created from `main` at `2b5dea7`. The workflow runs on
pushes to any branch, so the demonstration uses exactly the same workflow as `main`, but `main` never contained the
faulty code. After run 3 the branch content is identical to `main` (`git diff 2b5dea7 dbe92e2` is empty).

### Run 2: the temporary fault

The fault re-introduces defect DEF-P1 as a regression: in `bookstore/pricing.py`, line 4,
`if premium and subtotal >= 10000:` was changed to `if premium and subtotal > 10000:`. Before pushing it, the suite was
run locally and failed in the same four tests.

From the workflow log of run 2:

```
FAILED tests/test_pricing.py::test_discount_rate_decision_table[R1-REQ-P2-P4] - assert 10 == 15
FAILED tests/test_pricing.py::test_discount_rate_decision_table[R2-REQ-P2] - assert 10 == 15
FAILED tests/test_pricing.py::test_premium_discount_rate_boundaries[BVA-10000-REQ-P2] - assert 10 == 15
FAILED tests/test_pricing.py::test_order_total[T6-REQ-P2-P7] - assert 9500 == 9000
========================= 4 failed, 93 passed in 0.38s =========================
##[error]Process completed with exit code 1.
```

The test step failed, the job was marked as failed, and the coverage artifact was still uploaded (`if: always()`). The
log names each failing test with its requirement ID and the expected and actual values, so the regression can be traced
to REQ-P2 and to `discount_rate` without running anything locally.

### Run 3: restoring the correct code

Commit `dbe92e2` reverts the fault commit (`git revert`). All 97 tests passed and coverage returned to 50/50 statements
and 26/26 branches.

## How CI supported regression testing

- Every push runs the whole suite, so a change that breaks an earlier fix is reported within the same push, without
  relying on anyone running the tests locally.
- The regression in run 2 is exactly the defect found in Phase B. The boundary-value tests written for it now act as
  regression tests: they failed as soon as the fault came back.
- Because the workflow runs on all branches, risky changes can be tested on a branch before they reach `main`.
- Limitation: without a coverage threshold, CI would not fail if tests were deleted and coverage dropped; it only fails
  when a test fails.
