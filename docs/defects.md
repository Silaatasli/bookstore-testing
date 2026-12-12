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
