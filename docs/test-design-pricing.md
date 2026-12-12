# Test Design: Pricing (`bookstore/pricing.py`)

The test oracle is the authoritative functional requirements in the project brief (Section 4), not the supplied
implementation. Monetary values are integer cents; flags are Booleans.

## Requirements

| ID | Requirement |
|---|---|
| REQ-P1 | A negative subtotal raises `ValueError`. Zero is a valid subtotal. |
| REQ-P2 | Premium customers receive 15% discount for subtotals of at least 10,000 cents, otherwise 10%. |
| REQ-P3 | Non-premium customers receive 5% with a coupon, otherwise 0%. |
| REQ-P4 | Premium and coupon discounts do not stack. |
| REQ-P5 | Shipping is free for subtotals of at least 15,000 cents. |
| REQ-P6 | Below 15,000 cents: premium shipping costs 500; non-premium express costs 1,500; other shipping costs 1,000. |
| REQ-P7 | Order total = subtotal - discount + shipping. |
| REQ-P8 | The discount amount is rounded down to whole cents. |
| REQ-P9 | Shipping eligibility is based on the original subtotal. |

## Decision table: discount rate (`discount_rate`)

Conditions:

- C1: subtotal >= 10,000
- C2: premium
- C3: coupon

Negative subtotals are handled outside the table (see below).

### Complete decision table

Three Boolean conditions give 2^3 = 8 rules.

| Rule | C1: subtotal >= 10,000 | C2: premium | C3: coupon | Action: discount | Requirement |
|---|---|---|---|---|---|
| R1 | T | T | T | 15% | REQ-P2, REQ-P4 |
| R2 | T | T | F | 15% | REQ-P2 |
| R3 | T | F | T | 5% | REQ-P3 |
| R4 | T | F | F | 0% | REQ-P3 |
| R5 | F | T | T | 10% | REQ-P2, REQ-P4 |
| R6 | F | T | F | 10% | REQ-P2 |
| R7 | F | F | T | 5% | REQ-P3 |
| R8 | F | F | F | 0% | REQ-P3 |

### Reduced decision table

`-` means don't care: the condition does not affect the action in that rule.

| Rule | C1: subtotal >= 10,000 | C2: premium | C3: coupon | Action: discount | Merges |
|---|---|---|---|---|---|
| D1 | T | T | - | 15% | R1, R2 |
| D2 | F | T | - | 10% | R5, R6 |
| D3 | - | F | T | 5% | R3, R7 |
| D4 | - | F | F | 0% | R4, R8 |

Justification of the reductions:

- D1, D2: for premium customers the coupon does not change the rate, because premium and coupon discounts do not
  stack (REQ-P4). R1/R2 and R5/R6 differ only in C3 and have the same action.
- D3, D4: for non-premium customers the 10,000-cent threshold does not change the rate, because the threshold is
  defined only for premium customers (REQ-P2, REQ-P3). R3/R7 and R4/R8 differ only in C1 and have the same action.

The reduction is from 8 rules to 4 without losing any distinct action. Tests still exercise all 8 complete-table
rules, so that each don't-care is shown to have no effect rather than assumed.

### Negative subtotal (outside the table)

| Rule | Subtotal | C2, C3 | Action | Requirement |
|---|---|---|---|---|
| N1 | < 0 | any | raise `ValueError` | REQ-P1 |

Test values for C1 use the boundary: 10,000 (T) and 9,999 (F). Zero is tested as a valid subtotal.

## Decision table: shipping fee (`shipping_fee`)

Conditions:

- C1: subtotal >= 15,000
- C2: premium
- C3: express

Negative subtotals are handled outside the table (see below).

### Complete decision table

| Rule | C1: subtotal >= 15,000 | C2: premium | C3: express | Action: shipping (cents) | Requirement |
|---|---|---|---|---|---|
| S1 | T | T | T | 0 | REQ-P5 |
| S2 | T | T | F | 0 | REQ-P5 |
| S3 | T | F | T | 0 | REQ-P5 |
| S4 | T | F | F | 0 | REQ-P5 |
| S5 | F | T | T | 500 | REQ-P6 |
| S6 | F | T | F | 500 | REQ-P6 |
| S7 | F | F | T | 1,500 | REQ-P6 |
| S8 | F | F | F | 1,000 | REQ-P6 |

### Reduced decision table

| Rule | C1: subtotal >= 15,000 | C2: premium | C3: express | Action: shipping (cents) | Merges |
|---|---|---|---|---|---|
| SD1 | T | - | - | 0 | S1, S2, S3, S4 |
| SD2 | F | T | - | 500 | S5, S6 |
| SD3 | F | F | T | 1,500 | S7 |
| SD4 | F | F | F | 1,000 | S8 |

Justification of the reductions:

- SD1: at or above 15,000 cents shipping is free regardless of customer type or express (REQ-P5). S1-S4 differ
  only in C2 and C3 and have the same action.
- SD2: below the threshold, premium shipping costs 500 cents. The 1,500-cent express fee is defined only for
  non-premium customers (REQ-P6), so express does not change the premium fee. S5/S6 differ only in C3.
- SD3 and SD4 cannot be merged: they differ in C3 and have different actions (1,500 vs 1,000).

The reduction is from 8 rules to 4. Tests still exercise all 8 complete-table rules.

### Negative subtotal (outside the table)

| Rule | Subtotal | C2, C3 | Action | Requirement |
|---|---|---|---|---|
| SN1 | < 0 | any | raise `ValueError` | REQ-P1 |

Test values for C1 use the boundary: 15,000 (T) and 14,999 (F).

### Shipping eligibility uses the original subtotal (REQ-P9)

Shipping is decided before the discount is applied. Example: premium, subtotal 16,000. The discount is 15%
(2,400), so the discounted amount is 13,600, which is below 15,000; shipping must still be free because the
original subtotal is at least 15,000. Expected total: 16,000 - 2,400 + 0 = 13,600. This is checked in the
`order_total` tests.

## Equivalence partitions and boundary values: subtotal

| Partition | Range (cents) | Expected behaviour | Requirement |
|---|---|---|---|
| E1 (invalid) | subtotal < 0 | `ValueError` from `discount_rate`, `shipping_fee` and `order_total` | REQ-P1 |
| E2 (valid) | 0 <= subtotal <= 9,999 | premium 10%; shipping charged | REQ-P1, REQ-P2, REQ-P6 |
| E3 (valid) | 10,000 <= subtotal <= 14,999 | premium 15%; shipping charged | REQ-P2, REQ-P6 |
| E4 (valid) | subtotal >= 15,000 | premium 15%; free shipping | REQ-P2, REQ-P5 |

The non-premium discount (5% with coupon, 0% without) is the same in E2, E3 and E4 (REQ-P3).

Boundary values (each boundary, plus the value on either side):

| Boundary | Values | Why |
|---|---|---|
| 0 (valid/invalid) | -1, 0, 1 | -1 is the largest invalid value; 0 is explicitly valid (REQ-P1) |
| 10,000 (discount threshold) | 9,999, 10,000, 10,001 | "at least 10,000" means 10,000 itself gets 15% (REQ-P2) |
| 15,000 (shipping threshold) | 14,999, 15,000, 15,001 | "at least 15,000" means 15,000 itself ships free (REQ-P5) |

## Equivalence partitions: discount rounding (REQ-P8)

| Partition | Example | Exact discount | Expected discount (rounded down) |
|---|---|---|---|
| Whole cents | premium, 10,000 | 1,500 | 1,500 |
| Fraction, premium 15% | premium, 10,001 | 1,500.15 | 1,500 |
| Fraction, premium 10% | premium, 9,999 | 999.9 | 999 (rounding to nearest would give 1,000) |
| Fraction, coupon 5% | non-premium + coupon, 1 | 0.05 | 0 |

## Order total test cases (REQ-P7, REQ-P8, REQ-P9)

Expected totals are calculated by hand from the requirements: total = subtotal - floor(subtotal x rate / 100) + shipping.

| Case | Subtotal | Premium | Coupon | Express | Rate | Discount | Shipping | Expected total | Requirement |
|---|---|---|---|---|---|---|---|---|---|
| T1 | 0 | F | F | F | 0% | 0 | 1,000 | 1,000 | REQ-P1, REQ-P7 |
| T2 | 0 | T | F | F | 10% | 0 | 500 | 500 | REQ-P1, REQ-P7 |
| T3 | 1 | F | T | F | 5% | 0 | 1,000 | 1,001 | REQ-P8 |
| T4 | 5,000 | F | T | T | 5% | 250 | 1,500 | 6,250 | REQ-P3, REQ-P6, REQ-P7 |
| T5 | 9,999 | T | T | F | 10% | 999 | 500 | 9,500 | REQ-P4, REQ-P8 |
| T6 | 10,000 | T | F | F | 15% | 1,500 | 500 | 9,000 | REQ-P2, REQ-P7 |
| T7 | 10,001 | T | F | T | 15% | 1,500 | 500 | 9,001 | REQ-P2, REQ-P8 |
| T8 | 14,999 | F | F | T | 0% | 0 | 1,500 | 16,499 | REQ-P6, REQ-P7 |
| T9 | 15,000 | F | T | F | 5% | 750 | 0 | 14,250 | REQ-P5, REQ-P9 |
| T10 | 16,000 | T | F | F | 15% | 2,400 | 0 | 13,600 | REQ-P9 |

In T9 and T10 the discounted amount is below 15,000, but shipping stays free because eligibility uses the original
subtotal (REQ-P9).

## Added after mutation round 2: integer cents

The brief states that monetary values are integer cents. Mutant M-P12 (`// 100` -> `// 100.0`, see
`docs/mutation.md`) made `order_total` return a float such as `9001.0`, and no test failed because `9001.0 == 9001` in
Python. The test `test_order_total_is_integer_cents_REQ_P7_P8` reuses cases T1-T10 and asserts that the total is an
`int`. It maps to REQ-P7 (the total) and REQ-P8 (whole cents).
