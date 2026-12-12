# Flaky test investigation: order-dependent tests

## What the demonstration shows

`demo/flaky/demo_order_dependent_before.py` contains three tests that share one module-level `Bookstore` object:

| Test | Hidden dependency |
|---|---|
| `test_place_order_reduces_stock` | expects the starting stock of 5, so it fails if another test changed the stock first |
| `test_ship_order` | ships order `O1`, which only exists if `test_place_order_reduces_stock` ran first |
| `test_cancel_restores_stock` | expects stock 3, the value left by `test_place_order_reduces_stock` |

In the file order (place -> ship -> cancel) all three tests pass, so the problem is hidden in a normal run. The result
changes as soon as the order changes, for example when a single test is selected, tests run in parallel or a random
ordering plugin is used.

## Cause

Shared mutable state between tests. The tests do not create the data they need; they depend on side effects of
earlier tests. This is an order-dependent (test-order) flaky test, not a defect in `bookstore/orders.py`.

## Repair

`demo/flaky/demo_order_dependent_after.py` isolates the tests with a pytest fixture that returns a new
`Bookstore({'A': 5})` for every test (controlled, independent test data). Each test creates its own order, and the
cancel test expects the fixture's starting stock. The assertions check the same requirements (REQ-O7, REQ-L2,
REQ-L3).

## Procedure and results

`python evidence/flaky/run_flaky_demo.py` runs each file 10 times. Run n executes the three tests in a random order
chosen with `random.Random(n)`, passed to pytest as explicit node IDs (pytest keeps the command-line order), so every
run is reproducible.

| Version | Runs | Runs with a failure | Runs fully passing |
|---|---|---|---|
| Before the repair | 10 | 8 | 2 (runs 5 and 9) |
| After the repair | 10 | 0 | 10 |

Per-run results: `flaky-results.md`. Full pytest output: `flaky-raw.txt`.

## Keeping the main suite stable

The demo files are named `demo_*.py`, which does not match pytest's default `test_*.py` pattern. `python -m pytest`
and the CI workflow therefore never collect them, and no intentionally unstable test is part of the final suite. The
main suite was run after adding the demo: 97 passed.
