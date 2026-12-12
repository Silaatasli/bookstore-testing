# Coverage Measurement and Interpretation

All numbers come from our own runs with Python 3.12.10. Statement and branch coverage are calculated separately from
`coverage.xml` (`lines-covered / lines-valid` and `branches-covered / branches-valid`) and cross-checked against the
terminal counts.

Command (template, one line):

```
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

## Results

| # | Code | Suite | Tests | Statement | Branch | Terminal "Cover" | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | original | starter | 2 passed | 30/50 = 60.0% | 11/26 = 42.3% | 54% | `evidence/baseline/` |
| 2 | original | expanded | 80 passed, 7 failed | 50/50 = 100% | 26/26 = 100% | 100% | `evidence/phase-a/` |
| 3 | fixed | starter | 2 passed | 30/50 = 60.0% | 11/26 = 42.3% | 54% | `evidence/coverage/starter-suite-after-fixes-xml.txt`, `coverage-starter-suite-after-fixes.xml` |
| 4 | fixed | expanded | 87 passed | 50/50 = 100% | 26/26 = 100% | 100% | `evidence/coverage/full-suite-after-fixes-xml.txt`, `coverage-full-suite-after-fixes.xml` |
| 5 | fixed | final (after mutation round 2) | 97 passed | 50/50 = 100% | 26/26 = 100% | 100% | `evidence/coverage/final-suite-after-round2-xml.txt`, `coverage-final-suite-after-round2.xml` |

"Fixed" means the code after DEF-O1, DEF-O2 and DEF-P1 (see `docs/defects.md`). Rows 3 and 4 run on the same code, so
the increase from 60.0% / 42.3% to 100% / 100% comes only from the extended suite. The defect fixes changed only
comparison operators and did not change the number of statements or branches (rows 1 and 3 are identical). Row 5 is
the final suite after the test added in mutation round 2 (`docs/mutation.md`); it adds an assertion but executes no new
code, so coverage is unchanged.

### Why the combined column is neither metric

The terminal "Cover" column combines both counts: (covered statements + covered branches) / (statements + branches)
= (30 + 11) / (50 + 26) = 41 / 76 = 53.9%, shown as 54%. It is neither the statement coverage (60.0%) nor the branch
coverage (42.3%), so the report uses the two separate values.

## What the starter suite missed, and which tests cover it

The starter suite has two tests: one standard shipping fee and one successful order. It never calls `ship` or `cancel`
and never exercises an error path. It missed 20 statements and 15 of 26 branch outcomes.

### `bookstore/pricing.py` (missed lines 3, 5, 7, 9, 15, 17, 19, 21; 8 branch outcomes)

| Missed branch (line -> line) | Meaning | Covered by (`tests/test_pricing.py`) |
|---|---|---|
| 2 -> 3 | negative subtotal in `discount_rate` | `test_discount_rate_negative_subtotal_raises_REQ_P1`, `test_order_total_negative_subtotal_raises_REQ_P1` |
| 4 -> 5 | premium, subtotal >= 10,000 -> 15% | `test_discount_rate_decision_table[R1, R2]`, `test_premium_discount_rate_boundaries[BVA-10000, 10001, 15000]` |
| 6 -> 7 | premium below 10,000 -> 10% | `test_discount_rate_decision_table[R5, R6]`, `test_premium_discount_rate_boundaries[BVA-0, 1, 9999]` |
| 8 -> 9 | non-premium with coupon -> 5% | `test_discount_rate_decision_table[R3, R7]`, `test_non_premium_discount_rate_independent_of_subtotal` |
| 14 -> 15 | negative subtotal in `shipping_fee` | `test_shipping_fee_negative_subtotal_raises_REQ_P1` |
| 16 -> 17 | subtotal >= 15,000 -> free shipping | `test_shipping_fee_decision_table[S1-S4]`, `test_standard_shipping_fee_boundaries[BVA-15000, 15001]` |
| 18 -> 19 | premium below 15,000 -> 500 | `test_shipping_fee_decision_table[S5, S6]` |
| 20 -> 21 | non-premium express below 15,000 -> 1,500 | `test_shipping_fee_decision_table[S7]`, `test_order_total[T4, T8]` |

### `bookstore/orders.py` (missed lines 11, 13, 15, 23-26, 29-33; 7 branch outcomes)

| Missed branch (line -> line) | Meaning | Covered by (`tests/test_orders.py`) |
|---|---|---|
| 10 -> 11 | duplicate order ID rejected | `test_req_o1_duplicate_order_id_rejected` |
| 12 -> 13 | unknown SKU, non-positive quantity or price rejected | `test_req_o2_unknown_sku_rejected`, `test_req_o3_non_positive_quantity_rejected`, `test_req_o4_non_positive_unit_price_rejected` |
| 14 -> 15 | insufficient stock rejected | `test_req_o5_quantity_above_stock_rejected`, `test_req_o5_zero_stock_rejected` |
| 24 -> 25 | `ship` on a non-PLACED order rejected | `test_req_l1_l4_invalid_transitions` |
| 24 -> 26 | `ship` on a PLACED order | `test_req_l1_l2_ship_placed_order` |
| 30 -> 31 | `cancel` on a non-PLACED order rejected | `test_req_l1_l4_invalid_transitions` |
| 30 -> 32 | `cancel` on a PLACED order | `test_req_l1_l3_cancel_placed_order` |

## Remaining gaps

There are no missed statements or branch outcomes after the extended suite (row 4), so no further targeted tests were
needed for coverage. Coverage still has limits that the numbers do not show:

- **Branch coverage counts the two outcomes of a decision, not every condition inside it.** Line 12 of `orders.py`
  (`sku not in self.stock or quantity <= 0 or unit_price <= 0`) reaches 100% branch coverage with one invalid input.
  Our equivalence-partition tests check each of the three conditions separately (REQ-O2, REQ-O3, REQ-O4), but the
  coverage figure would be the same without them.
- **Coverage does not check boundary values.** The faulty line of DEF-P1 (`premium and subtotal > 10000`) and of DEF-O1
  (`quantity >= self.stock[sku]`) were both *executed* by the starter suite (they are covered statements in row 1), but
  the defects were not detected. Both branch outcomes of the DEF-P1 line could be covered with 9,999 and 10,001,
  which also pass on the faulty code. Only the boundary-value tests at exactly 10,000 and at quantity = stock revealed
  them.
- **Coverage does not check assertions.** Row 2 shows 100% statement and branch coverage on the original code
  together with 7 failing tests. The failures come from assertions derived from the requirements, not from coverage.
  A test that executes a line without a meaningful assertion would add coverage but detect nothing.

The mutation experiment measures the second and third points directly: it changes operators and constants and checks
whether a test fails.
