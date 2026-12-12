"""Flaky test demonstration: AFTER the repair (isolated tests).

This file is NOT part of the test suite. Its name does not match pytest's
test_*.py pattern, so `python -m pytest` and the CI workflow never collect it.
Run it only through evidence/flaky/run_flaky_demo.py.

Repair: the shared module-level object is replaced by a fixture, so every
test gets its own new Bookstore, and each test creates the data it needs
(test_ship_order places its own order; test_cancel_restores_stock expects the
fixture's starting stock). No test can see changes made by another test, so
the order of execution no longer matters.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 5})


def test_place_order_reduces_stock(shop):
    """REQ-O7: placing 2 items reduces stock from 5 to 3."""
    shop.place('O1', 'A', 2, 100)
    assert shop.stock['A'] == 3


def test_ship_order(shop):
    """REQ-L2: a placed order can be shipped. The test places its own order."""
    shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'


def test_cancel_restores_stock(shop):
    """REQ-L3: cancelling restores the reserved stock to the starting value."""
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O2')
    assert shop.stock['A'] == 5
