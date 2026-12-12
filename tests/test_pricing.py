"""Pricing tests derived from docs/test-design-pricing.md.

Expected values come from the requirements (REQ-P1..REQ-P9), not from the implementation.
Each test id names the design row and the requirement it covers.
"""
import pytest

from bookstore.pricing import discount_rate, shipping_fee, order_total


# ---------------------------------------------------------------------------
# Discount: complete decision table (R1-R8), threshold at the boundary
# ---------------------------------------------------------------------------
DISCOUNT_TABLE = [
    # subtotal, premium, coupon, expected rate
    pytest.param(10000, True, True, 15, id="R1-REQ-P2-P4"),
    pytest.param(10000, True, False, 15, id="R2-REQ-P2"),
    pytest.param(10000, False, True, 5, id="R3-REQ-P3"),
    pytest.param(10000, False, False, 0, id="R4-REQ-P3"),
    pytest.param(9999, True, True, 10, id="R5-REQ-P2-P4"),
    pytest.param(9999, True, False, 10, id="R6-REQ-P2"),
    pytest.param(9999, False, True, 5, id="R7-REQ-P3"),
    pytest.param(9999, False, False, 0, id="R8-REQ-P3"),
]


@pytest.mark.parametrize("subtotal, premium, coupon, expected", DISCOUNT_TABLE)
def test_discount_rate_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# ---------------------------------------------------------------------------
# Discount: boundary values for subtotal (E2/E3, 0 boundary)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        pytest.param(0, 10, id="BVA-0-REQ-P1-P2"),
        pytest.param(1, 10, id="BVA-1-REQ-P2"),
        pytest.param(9999, 10, id="BVA-9999-REQ-P2"),
        pytest.param(10000, 15, id="BVA-10000-REQ-P2"),
        pytest.param(10001, 15, id="BVA-10001-REQ-P2"),
        pytest.param(15000, 15, id="BVA-15000-REQ-P2"),
    ],
)
def test_premium_discount_rate_boundaries(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


@pytest.mark.parametrize(
    "subtotal, coupon, expected",
    [
        pytest.param(0, True, 5, id="BVA-0-coupon-REQ-P1-P3"),
        pytest.param(0, False, 0, id="BVA-0-no-coupon-REQ-P1-P3"),
        pytest.param(15000, True, 5, id="BVA-15000-coupon-REQ-P3"),
        pytest.param(15000, False, 0, id="BVA-15000-no-coupon-REQ-P3"),
    ],
)
def test_non_premium_discount_rate_independent_of_subtotal(subtotal, coupon, expected):
    assert discount_rate(subtotal, False, coupon) == expected


# ---------------------------------------------------------------------------
# Shipping: complete decision table (S1-S8), threshold at the boundary
# ---------------------------------------------------------------------------
SHIPPING_TABLE = [
    # subtotal, premium, express, expected fee
    pytest.param(15000, True, True, 0, id="S1-REQ-P5"),
    pytest.param(15000, True, False, 0, id="S2-REQ-P5"),
    pytest.param(15000, False, True, 0, id="S3-REQ-P5"),
    pytest.param(15000, False, False, 0, id="S4-REQ-P5"),
    pytest.param(14999, True, True, 500, id="S5-REQ-P6"),
    pytest.param(14999, True, False, 500, id="S6-REQ-P6"),
    pytest.param(14999, False, True, 1500, id="S7-REQ-P6"),
    pytest.param(14999, False, False, 1000, id="S8-REQ-P6"),
]


@pytest.mark.parametrize("subtotal, premium, express, expected", SHIPPING_TABLE)
def test_shipping_fee_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# ---------------------------------------------------------------------------
# Shipping: boundary values for subtotal (E2-E4, 0 boundary)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        pytest.param(0, 1000, id="BVA-0-REQ-P1-P6"),
        pytest.param(1, 1000, id="BVA-1-REQ-P6"),
        pytest.param(14999, 1000, id="BVA-14999-REQ-P6"),
        pytest.param(15000, 0, id="BVA-15000-REQ-P5"),
        pytest.param(15001, 0, id="BVA-15001-REQ-P5"),
    ],
)
def test_standard_shipping_fee_boundaries(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


# ---------------------------------------------------------------------------
# Negative subtotal (N1, SN1, E1): every flag combination raises ValueError
# ---------------------------------------------------------------------------
FLAGS = [(a, b) for a in (False, True) for b in (False, True)]


@pytest.mark.parametrize("subtotal", [-1, -10000], ids=["BVA--1", "neg-large"])
@pytest.mark.parametrize("premium, coupon", FLAGS)
def test_discount_rate_negative_subtotal_raises_REQ_P1(subtotal, premium, coupon):
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, coupon)


@pytest.mark.parametrize("subtotal", [-1, -10000], ids=["BVA--1", "neg-large"])
@pytest.mark.parametrize("premium, express", FLAGS)
def test_shipping_fee_negative_subtotal_raises_REQ_P1(subtotal, premium, express):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


def test_order_total_negative_subtotal_raises_REQ_P1():
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


# ---------------------------------------------------------------------------
# Order total (T1-T10): subtraction, rounding down, original-subtotal shipping
# ---------------------------------------------------------------------------
TOTAL_CASES = [
    # subtotal, premium, coupon, express, expected total
    pytest.param(0, False, False, False, 1000, id="T1-REQ-P1-P7"),
    pytest.param(0, True, False, False, 500, id="T2-REQ-P1-P7"),
    pytest.param(1, False, True, False, 1001, id="T3-REQ-P8"),
    pytest.param(5000, False, True, True, 6250, id="T4-REQ-P3-P6-P7"),
    pytest.param(9999, True, True, False, 9500, id="T5-REQ-P4-P8"),
    pytest.param(10000, True, False, False, 9000, id="T6-REQ-P2-P7"),
    pytest.param(10001, True, False, True, 9001, id="T7-REQ-P2-P8"),
    pytest.param(14999, False, False, True, 16499, id="T8-REQ-P6-P7"),
    pytest.param(15000, False, True, False, 14250, id="T9-REQ-P5-P9"),
    pytest.param(16000, True, False, False, 13600, id="T10-REQ-P9"),
]


@pytest.mark.parametrize("subtotal, premium, coupon, express, expected", TOTAL_CASES)
def test_order_total(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


# ---------------------------------------------------------------------------
# Monetary values are integer cents (brief, Section 4; REQ-P7, REQ-P8).
# Added in mutation round 2: mutant M-P12 (`// 100` -> `// 100.0`) returned
# 9001.0 instead of 9001 and survived, because 9001.0 == 9001 in Python.
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("subtotal, premium, coupon, express, expected", TOTAL_CASES)
def test_order_total_is_integer_cents_REQ_P7_P8(subtotal, premium, coupon, express, expected):
    # The value itself is checked by test_order_total; this test checks the type only.
    assert type(order_total(subtotal, premium, coupon, express)) is int
