# Phase A: full suite against the original code

Run on 2026-12-12, Python 3.12.10, macOS, code at tag `baseline-original` (no changes in `bookstore/`).
Raw output: `full-suite-vs-original.txt` (`python -m pytest -v -rf`) and `coverage-vs-original.txt`
(`python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing`).

Result: 87 tests, 80 passed, 7 failed.
Coverage: statement 50/50, branch 26/26 (see `coverage-split-vs-original.txt`).

| # | Failing test | Requirement | Observed | Expected |
|---|---|---|---|---|
| 1 | `test_orders.py::test_req_o5_o7_valid_quantity_boundaries[5-0]` | REQ-O5 | ordering the whole stock (5 of 5) raises `ValueError('insufficient stock')` | order accepted, stock 0 |
| 2 | `test_orders.py::test_req_o5_single_item_stock_can_be_ordered` | REQ-O5 | ordering 1 of 1 raises `ValueError('insufficient stock')` | order accepted, stock 0 |
| 3 | `test_orders.py::test_req_l1_l4_invalid_transitions[T5-ship-cancel]` | REQ-L1, REQ-L4 | cancelling a SHIPPED order succeeds | `ValueError`, state and stock unchanged |
| 4 | `test_pricing.py::test_discount_rate_decision_table[R1-REQ-P2-P4]` | REQ-P2, REQ-P4 | `discount_rate(10000, True, True)` returns 10 | 15 |
| 5 | `test_pricing.py::test_discount_rate_decision_table[R2-REQ-P2]` | REQ-P2 | `discount_rate(10000, True, False)` returns 10 | 15 |
| 6 | `test_pricing.py::test_premium_discount_rate_boundaries[BVA-10000-REQ-P2]` | REQ-P2 | `discount_rate(10000, True, False)` returns 10 | 15 |
| 7 | `test_pricing.py::test_order_total[T6-REQ-P2-P7]` | REQ-P2, REQ-P7 | `order_total(10000, True, False, False)` returns 9500 | 9000 |

Failures 1 and 2 have the same symptom (whole stock cannot be ordered). Failures 4 to 7 share one symptom: a premium
subtotal of exactly 10000 gets 10% instead of 15%.
