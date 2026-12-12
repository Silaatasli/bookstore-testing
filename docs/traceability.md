# Traceability: Requirements to Tests

This table combines both modules. The requirement IDs are defined in `docs/test-design-pricing.md` (REQ-P1 to
REQ-P9) and `docs/orders-test-design.md` (REQ-O1 to REQ-O9, REQ-L1 to REQ-L5), from Section 4 of the project brief.

Every test carries its requirement IDs in its name, its parametrize id or its docstring. The mapping below was
generated from the collected suite by `python evidence/traceability/trace_requirements.py`
(output: `evidence/traceability/requirements-to-tests.txt`):

- 97 collected tests (68 in `test_pricing.py`, 27 in `test_orders.py`, 2 in `test_starter.py`)
- 0 tests without a requirement
- 0 requirements without a test

"Cases" counts parametrized test cases. A case can cover more than one requirement, so the column does not add up to 97.

## Pricing (`bookstore/pricing.py`, `tests/test_pricing.py`)

| Requirement | Design source | Tests | Cases |
|---|---|---|---|
| REQ-P1 Negative subtotal raises `ValueError`; zero is valid | EP E1, BVA -1/0/1, rules N1 and SN1 | `test_discount_rate_negative_subtotal_raises_REQ_P1`, `test_shipping_fee_negative_subtotal_raises_REQ_P1`, `test_order_total_negative_subtotal_raises_REQ_P1`, `test_premium_discount_rate_boundaries[BVA-0]`, `test_non_premium_discount_rate_independent_of_subtotal[BVA-0-*]`, `test_standard_shipping_fee_boundaries[BVA-0]`, `test_order_total[T1, T2]` | 25 |
| REQ-P2 Premium 15% at >= 10,000, otherwise 10% | Discount rules R1, R2, R5, R6; BVA 9,999/10,000/10,001 | `test_discount_rate_decision_table[R1, R2, R5, R6]`, `test_premium_discount_rate_boundaries`, `test_order_total[T6, T7]` | 14 |
| REQ-P3 Non-premium 5% with coupon, otherwise 0% | Discount rules R3, R4, R7, R8 | `test_discount_rate_decision_table[R3, R4, R7, R8]`, `test_non_premium_discount_rate_independent_of_subtotal`, `test_order_total[T4]` | 10 |
| REQ-P4 Premium and coupon do not stack | Discount rules R1, R5 (premium + coupon) | `test_discount_rate_decision_table[R1, R5]`, `test_order_total[T5]` | 4 |
| REQ-P5 Free shipping at >= 15,000 | Shipping rules S1-S4; BVA 15,000/15,001 | `test_shipping_fee_decision_table[S1-S4]`, `test_standard_shipping_fee_boundaries[BVA-15000, BVA-15001]`, `test_order_total[T9]` | 8 |
| REQ-P6 Below 15,000: premium 500, non-premium express 1,500, other 1,000 | Shipping rules S5-S8; BVA 0/1/14,999 | `test_shipping_fee_decision_table[S5-S8]`, `test_standard_shipping_fee_boundaries[BVA-0, BVA-1, BVA-14999]`, `test_order_total[T4, T8]`, `test_starter.py::test_standard_shipping` | 12 |
| REQ-P7 Total = subtotal - discount + shipping | Order total cases; integer cents | `test_order_total[T1, T2, T4, T6, T8]`, `test_order_total_is_integer_cents_REQ_P7_P8[T1-T10]` | 15 |
| REQ-P8 Discount rounded down | Rounding partitions; integer cents | `test_order_total[T3, T5, T7]`, `test_order_total_is_integer_cents_REQ_P7_P8[T1-T10]` | 13 |
| REQ-P9 Shipping eligibility uses the original subtotal | Order total cases | `test_order_total[T9, T10]` | 4 |

`test_order_total_is_integer_cents_REQ_P7_P8` was added in mutation round 2 (see `docs/mutation.md`). It reuses the
order total cases T1-T10, so each of its cases also counts for the requirements of that case (for example T9 for
REQ-P5 and REQ-P9); the case counts above include them.

## Orders: new order (`bookstore/orders.py`, `tests/test_orders.py`)

| Requirement | Design source | Tests | Cases |
|---|---|---|---|
| REQ-O1 Unique order ID | EP: used ID (PLACED, SHIPPED, CANCELLED); state table T10 | `test_req_o1_duplicate_order_id_rejected` | 3 |
| REQ-O2 Existing SKU | EP: unknown SKU | `test_req_o2_unknown_sku_rejected` | 1 |
| REQ-O3 Positive quantity | EP/BVA quantity | `test_req_o3_non_positive_quantity_rejected`, `test_req_o5_o7_valid_quantity_boundaries` | 5 |
| REQ-O4 Positive unit price | EP/BVA unit price | `test_req_o4_non_positive_unit_price_rejected`, `test_req_o4_minimum_unit_price_accepted` | 3 |
| REQ-O5 Sufficient stock; ordering all stock is allowed | EP/BVA quantity vs stock (stock, stock + 1, zero stock) | `test_req_o5_o7_valid_quantity_boundaries`, `test_req_o5_single_item_stock_can_be_ordered`, `test_req_o5_quantity_above_stock_rejected`, `test_req_o5_zero_stock_rejected` | 6 |
| REQ-O6 Invalid order raises `ValueError`; stock and orders unchanged | All rejection partitions (state-unchanged assertions) | `test_req_o1_duplicate_order_id_rejected`, `test_req_o2_unknown_sku_rejected`, `test_req_o3_non_positive_quantity_rejected`, `test_req_o4_non_positive_unit_price_rejected`, `test_req_o5_quantity_above_stock_rejected`, `test_req_o5_zero_stock_rejected` | 10 |
| REQ-O7 Stock decreases by the quantity | EP/BVA valid quantities | `test_req_o5_o7_valid_quantity_boundaries`, `test_req_o5_single_item_stock_can_be_ordered`, `test_req_o7_other_sku_stock_not_affected`, `test_starter.py::test_order_reduces_stock` | 6 |
| REQ-O8 Calculated total is stored | Valid order with pricing flags | `test_req_o8_total_is_stored_and_returned` | 2 |
| REQ-O9 New order is PLACED | State table T1 | `test_req_o9_new_order_is_placed` | 1 |

## Orders: lifecycle (`bookstore/orders.py`, `tests/test_orders.py`)

| Requirement | Design source | Tests | Cases |
|---|---|---|---|
| REQ-L1 Only PLACED orders can be shipped or cancelled | State table T2, T3, T4-T7 | `test_req_l1_l2_ship_placed_order`, `test_req_l1_l3_cancel_placed_order`, `test_req_l1_l4_invalid_transitions` | 6 |
| REQ-L2 Ship -> SHIPPED, stock unchanged | State table T2 | `test_req_l1_l2_ship_placed_order` | 1 |
| REQ-L3 Cancel -> CANCELLED, stock restored exactly once | State table T3; T7 (second cancel) | `test_req_l1_l3_cancel_placed_order`, `test_req_l1_l4_invalid_transitions` | 5 |
| REQ-L4 SHIPPED and CANCELLED are terminal; invalid transition raises `ValueError`, nothing changes | State table T4-T7 | `test_req_l1_l4_invalid_transitions` | 4 |
| REQ-L5 Unknown order ID raises `KeyError` | State table T8, T9 | `test_req_l5_unknown_order_id_raises_key_error` | 2 |

## Test to defect and mutant links

| Defect | Requirement | Revealing tests | Mutant re-creating it |
|---|---|---|---|
| DEF-P1 | REQ-P2 | `test_discount_rate_decision_table[R1, R2]`, `test_premium_discount_rate_boundaries[BVA-10000]`, `test_order_total[T6]` | M-P2 |
| DEF-O1 | REQ-O5 | `test_req_o5_o7_valid_quantity_boundaries[5-0]`, `test_req_o5_single_item_stock_can_be_ordered` | M-O1 |
| DEF-O2 | REQ-L1, REQ-L4 | `test_req_l1_l4_invalid_transitions[T5-ship-cancel]` | - |

Defect details: `docs/defects.md`. Mutant details: `docs/mutation.md`.
