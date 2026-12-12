# Orders module: test design

Module under test: `bookstore/orders.py` (`Bookstore.place`, `Bookstore.ship`, `Bookstore.cancel`).
Test oracle: the requirements in section 4 of the project brief (REQ-O1 to REQ-O9, REQ-L1 to REQ-L5).
The implementation is not treated as the specification.

Input domain assumptions (from the brief): quantity and unit price are integers, money is in integer cents,
order ID and SKU are strings, initial stock is a non-negative integer, flags are Booleans. Other types are out of scope.

## 1. Equivalence classes

| Input | Class | ID | Valid? | Requirement |
|---|---|---|---|---|
| Order ID | Not used before | EC-ID1 | valid | REQ-O1 |
| Order ID | Already used | EC-ID2 | invalid | REQ-O1, REQ-O6 |
| SKU | Defined in stock | EC-S1 | valid | REQ-O2 |
| SKU | Not defined in stock | EC-S2 | invalid | REQ-O2, REQ-O6 |
| Quantity | q <= 0 | EC-Q1 | invalid | REQ-O3, REQ-O6 |
| Quantity | 1 <= q <= available stock | EC-Q2 | valid | REQ-O3, REQ-O5 |
| Quantity | q > available stock | EC-Q3 | invalid | REQ-O5, REQ-O6 |
| Unit price | p <= 0 | EC-P1 | invalid | REQ-O4, REQ-O6 |
| Unit price | p >= 1 | EC-P2 | valid | REQ-O4 |
| Available stock | 0 (any positive quantity exceeds it) | EC-K1 | invalid for any order | REQ-O5, REQ-O6 |
| Available stock | >= 1 | EC-K2 | valid | REQ-O5 |

## 2. Boundary values

Stock of SKU `A` is 5 unless stated otherwise.

| Input | Value | Class | Expected result | Requirement |
|---|---|---|---|---|
| Quantity | -1 | EC-Q1 | `ValueError`, state unchanged | REQ-O3, REQ-O6 |
| Quantity | 0 | EC-Q1 | `ValueError`, state unchanged | REQ-O3, REQ-O6 |
| Quantity | 1 | EC-Q2 | placed, stock 4 | REQ-O3, REQ-O7 |
| Quantity | 4 (stock - 1) | EC-Q2 | placed, stock 1 | REQ-O5, REQ-O7 |
| Quantity | 5 (= stock) | EC-Q2 | placed, stock 0 | REQ-O5, REQ-O7 |
| Quantity | 6 (stock + 1) | EC-Q3 | `ValueError`, state unchanged | REQ-O5, REQ-O6 |
| Unit price | -1 | EC-P1 | `ValueError`, state unchanged | REQ-O4, REQ-O6 |
| Unit price | 0 | EC-P1 | `ValueError`, state unchanged | REQ-O4, REQ-O6 |
| Unit price | 1 | EC-P2 | placed | REQ-O4 |
| Stock | 0, quantity 1 | EC-K1 | `ValueError`, state unchanged | REQ-O5, REQ-O6 |
| Stock | 1, quantity 1 | EC-K2 | placed, stock 0 | REQ-O5, REQ-O7 |

Expected totals for REQ-O8 are calculated from the pricing requirements, not from the code:

| Case | Subtotal | Discount | Shipping | Expected total |
|---|---|---|---|---|
| 2 x 2000, no flags | 4000 | 0% -> 0 (REQ-P3) | 1000 (REQ-P6) | 5000 (REQ-P7) |
| 4 x 5000, premium | 20000 | 15% -> 3000 (REQ-P2) | 0 (REQ-P5) | 17000 (REQ-P7) |

## 3. State-transition table

States: `NONE` (no order with this ID), `PLACED`, `SHIPPED`, `CANCELLED`.

| # | Current state | Event | Expected next state | Stock effect | Expected outcome | Requirement |
|---|---|---|---|---|---|---|
| T1 | NONE | place (valid) | PLACED | - quantity | total returned | REQ-O7, REQ-O9 |
| T2 | PLACED | ship | SHIPPED | none | ok | REQ-L1, REQ-L2 |
| T3 | PLACED | cancel | CANCELLED | + quantity (once) | ok | REQ-L1, REQ-L3 |
| T4 | SHIPPED | ship | SHIPPED | none | `ValueError` | REQ-L4 |
| T5 | SHIPPED | cancel | SHIPPED | none | `ValueError` | REQ-L1, REQ-L4 |
| T6 | CANCELLED | ship | CANCELLED | none | `ValueError` | REQ-L1, REQ-L4 |
| T7 | CANCELLED | cancel | CANCELLED | none (no second restock) | `ValueError` | REQ-L3, REQ-L4 |
| T8 | NONE | ship | - | none | `KeyError` | REQ-L5 |
| T9 | NONE | cancel | - | none | `KeyError` | REQ-L5 |
| T10 | PLACED / SHIPPED / CANCELLED | place with same ID | unchanged | none | `ValueError` | REQ-O1, REQ-O6 |

Valid transitions: T1, T2, T3. Invalid transitions: T4 to T10.

## 4. Traceability (orders)

| Requirement | Tests in `tests/test_orders.py` |
|---|---|
| REQ-O1 | `test_req_o1_duplicate_order_id_rejected` |
| REQ-O2 | `test_req_o2_unknown_sku_rejected` |
| REQ-O3 | `test_req_o3_non_positive_quantity_rejected`, `test_req_o5_o7_valid_quantity_boundaries` |
| REQ-O4 | `test_req_o4_non_positive_unit_price_rejected`, `test_req_o4_minimum_unit_price_accepted` |
| REQ-O5 | `test_req_o5_o7_valid_quantity_boundaries`, `test_req_o5_quantity_above_stock_rejected`, `test_req_o5_zero_stock_rejected`, `test_req_o5_single_item_stock_can_be_ordered` |
| REQ-O6 | every rejection test (state-unchanged assertions) |
| REQ-O7 | `test_req_o5_o7_valid_quantity_boundaries`, `test_req_o5_single_item_stock_can_be_ordered`, `test_req_o7_other_sku_stock_not_affected` |
| REQ-O8 | `test_req_o8_total_is_stored_and_returned` |
| REQ-O9 | `test_req_o9_new_order_is_placed` |
| REQ-L1 | `test_req_l1_l2_ship_placed_order`, `test_req_l1_l3_cancel_placed_order`, `test_req_l1_l4_invalid_transitions` |
| REQ-L2 | `test_req_l1_l2_ship_placed_order` |
| REQ-L3 | `test_req_l1_l3_cancel_placed_order`, `test_req_l1_l4_invalid_transitions` (T7) |
| REQ-L4 | `test_req_l1_l4_invalid_transitions` |
| REQ-L5 | `test_req_l5_unknown_order_id_raises_key_error` |
