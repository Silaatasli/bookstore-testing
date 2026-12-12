# Defect reports

Defects found by the Phase A test suites when run against the original code (tag `baseline-original`).
Raw evidence: `evidence/phase-a/full-suite-vs-original.txt`, summary: `evidence/phase-a/failures-vs-original.md`.
Each defect is fixed in its own commit.

## DEF-O1: whole available stock cannot be ordered

- Module: `bookstore/orders.py`, `Bookstore.place`
- Requirement: REQ-O5 (sufficient stock is required; ordering the entire stock is allowed)
- Revealing tests:
  - `tests/test_orders.py::test_req_o5_o7_valid_quantity_boundaries[5-0]`
  - `tests/test_orders.py::test_req_o5_single_item_stock_can_be_ordered`
- Steps: `Bookstore({'A': 5}).place('O1', 'A', 5, 100)`
- Expected: order accepted, status PLACED, stock of `A` becomes 0.
- Actual: `ValueError('insufficient stock')`.
- Cause: the stock check uses `quantity >= self.stock[sku]`, which also rejects `quantity == stock`
  (an off-by-one boundary error).
- Correction: reject only when `quantity > self.stock[sku]`.
- Severity: medium. Valid orders for the last items in stock are refused.

## DEF-O2: a SHIPPED order can be cancelled

- Module: `bookstore/orders.py`, `Bookstore.cancel`
- Requirements: REQ-L1 (only a PLACED order can be shipped or cancelled), REQ-L4 (SHIPPED and CANCELLED are final;
  an invalid transition raises `ValueError` and changes neither state nor stock)
- Revealing test: `tests/test_orders.py::test_req_l1_l4_invalid_transitions[T5-ship-cancel]`
- Steps: place order `O1` for 2 items, `ship('O1')`, then `cancel('O1')`.
- Expected: `ValueError`; status stays SHIPPED and stock is unchanged.
- Actual: no error; status becomes CANCELLED and the 2 items are added back to stock.
- Cause: `cancel` only rejects orders that are already CANCELLED instead of accepting only PLACED orders.
- Correction: raise `ValueError` unless the status is `PLACED`.
- Severity: high. Shipped goods are counted as back in stock, so stock becomes wrong.

## DEF-P1: Premium 15% discount is not applied at exactly 10,000 cents

- **Requirement:** REQ-P2. Premium customers receive 15% discount for subtotals of *at least* 10,000 cents,
  otherwise 10%.
- **Location:** `bookstore/pricing.py`, `discount_rate`, line 4.
- **Reproducing tests (all failed on the original code):**
  - `tests/test_pricing.py::test_discount_rate_decision_table[R1-REQ-P2-P4]`
  - `tests/test_pricing.py::test_discount_rate_decision_table[R2-REQ-P2]`
  - `tests/test_pricing.py::test_premium_discount_rate_boundaries[BVA-10000-REQ-P2]`
  - `tests/test_pricing.py::test_order_total[T6-REQ-P2-P7]`
- **Input:** `discount_rate(10000, True, False)`; `order_total(10000, True, False, False)`.
- **Expected:** rate 15; total 10,000 - 1,500 + 500 = 9,000.
- **Actual:** rate 10; total 10,000 - 1,000 + 500 = 9,500 (the customer is overcharged by 500 cents).
- **Cause:** the threshold uses a strict comparison, `subtotal > 10000`, so the boundary value 10,000 falls into the
  10% partition. Values above the boundary (10,001) were already correct, so only a boundary-value test detects it.
- **Correction:** change the comparison to `subtotal >= 10000`. No other line changes.
- **Fixed in:** commit `fdcdedb` ("Fix DEF-P1: apply premium 15% discount at exactly 10000 cents").
- **Verification:** after the fix the four tests above pass. In that run (before the orders fixes were merged) the
  full suite gave 84 passed, 3 failed; the three remaining failures were the orders defects DEF-O1 and DEF-O2, not
  affected by this change. Raw output:
  `evidence/phase-b/after-DEF-P1-pytest.txt`.
