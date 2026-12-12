"""Flaky test demonstration: BEFORE the repair (order-dependent tests).

This file is NOT part of the test suite. Its name does not match pytest's
test_*.py pattern, so `python -m pytest` and the CI workflow never collect it.
Run it only through evidence/flaky/run_flaky_demo.py.

Cause of the flakiness: all tests share one module-level Bookstore object,
and two tests silently rely on what an earlier test left in it. In the file
order (place -> ship -> cancel) every test passes, so the problem stays hidden
until the order changes (test selection, parallel runs or random ordering).
"""
from bookstore.orders import Bookstore

shop = Bookstore({'A': 5})  # shared mutable state (the defect in these tests)


def test_place_order_reduces_stock():
    """REQ-O7: placing 2 items reduces stock from 5 to 3."""
    shop.place('O1', 'A', 2, 100)
    assert shop.stock['A'] == 3


def test_ship_order():
    """REQ-L2: a placed order can be shipped.

    Hidden dependency: uses order O1, which only exists if
    test_place_order_reduces_stock ran first.
    """
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'


def test_cancel_restores_stock():
    """REQ-L3: cancelling restores the reserved stock.

    Hidden dependency: expects stock 3, the value left by
    test_place_order_reduces_stock.
    """
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O2')
    assert shop.stock['A'] == 3
