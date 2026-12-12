"""Tests for bookstore/orders.py.

Expected results come from the requirements (REQ-O1..O9, REQ-L1..L5),
not from the implementation. See docs/orders-test-design.md for the
equivalence classes, boundary values and state-transition table.
"""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """A fresh store for every test: SKU 'A' has 5 items, 'B' has 10."""
    return Bookstore({'A': 5, 'B': 10})


def snapshot(store):
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)


def assert_unchanged(store, before):
    """REQ-O6 / REQ-L4: a rejected operation must not change stock or orders."""
    assert snapshot(store) == before


# ---------------------------------------------------------------------------
# New orders: valid inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('quantity, stock_after', [
    (1, 4),   # lower boundary of valid quantity
    (4, 1),   # stock - 1
    (5, 0),   # whole stock (REQ-O5 allows ordering all of it)
])
def test_req_o5_o7_valid_quantity_boundaries(shop, quantity, stock_after):
    """REQ-O3, REQ-O5, REQ-O7: valid quantities are accepted and reduce stock."""
    shop.place('O1', 'A', quantity, 100)
    assert shop.stock['A'] == stock_after
    assert shop.orders['O1']['quantity'] == quantity


def test_req_o5_single_item_stock_can_be_ordered():
    """REQ-O5, REQ-O7: stock of 1, quantity 1 is accepted and stock becomes 0."""
    store = Bookstore({'A': 1})
    store.place('O1', 'A', 1, 100)
    assert store.stock['A'] == 0


def test_req_o4_minimum_unit_price_accepted(shop):
    """REQ-O4: the smallest positive price (1 cent) is valid."""
    shop.place('O1', 'A', 1, 1)
    assert 'O1' in shop.orders


def test_req_o9_new_order_is_placed(shop):
    """REQ-O9: a successful order starts in PLACED."""
    shop.place('O1', 'A', 1, 100)
    assert shop.orders['O1']['status'] == 'PLACED'


@pytest.mark.parametrize('quantity, unit_price, flags, expected_total', [
    # 4000 subtotal, 0% discount (REQ-P3), 1000 shipping (REQ-P6)
    (2, 2000, {}, 5000),
    # 20000 subtotal, premium 15% = 3000 (REQ-P2), free shipping (REQ-P5)
    (4, 5000, {'premium': True}, 17000),
])
def test_req_o8_total_is_stored_and_returned(quantity, unit_price, flags,
                                             expected_total):
    """REQ-O8: the calculated total is returned and stored with the order."""
    store = Bookstore({'A': 10})
    total = store.place('O1', 'A', quantity, unit_price, **flags)
    assert total == expected_total
    assert store.orders['O1']['total'] == expected_total


def test_req_o7_other_sku_stock_not_affected(shop):
    """REQ-O7: only the ordered SKU's stock is reduced."""
    shop.place('O1', 'A', 2, 100)
    assert shop.stock['B'] == 10


# ---------------------------------------------------------------------------
# New orders: invalid inputs (REQ-O6: ValueError and no state change)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('existing_state', ['PLACED', 'SHIPPED', 'CANCELLED'])
def test_req_o1_duplicate_order_id_rejected(shop, existing_state):
    """REQ-O1, REQ-O6: an order ID that was already used is rejected (T10)."""
    shop.place('O1', 'A', 1, 100)
    if existing_state == 'SHIPPED':
        shop.ship('O1')
    elif existing_state == 'CANCELLED':
        shop.cancel('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'B', 1, 100)
    assert_unchanged(shop, before)


def test_req_o2_unknown_sku_rejected(shop):
    """REQ-O2, REQ-O6: a SKU that is not in stock is rejected."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'Z', 1, 100)
    assert_unchanged(shop, before)


@pytest.mark.parametrize('quantity', [-1, 0])
def test_req_o3_non_positive_quantity_rejected(shop, quantity):
    """REQ-O3, REQ-O6: quantity must be positive."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', quantity, 100)
    assert_unchanged(shop, before)


@pytest.mark.parametrize('unit_price', [-1, 0])
def test_req_o4_non_positive_unit_price_rejected(shop, unit_price):
    """REQ-O4, REQ-O6: unit price must be positive."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 1, unit_price)
    assert_unchanged(shop, before)


def test_req_o5_quantity_above_stock_rejected(shop):
    """REQ-O5, REQ-O6: stock + 1 is rejected."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'A', 6, 100)
    assert_unchanged(shop, before)


def test_req_o5_zero_stock_rejected():
    """REQ-O5, REQ-O6: nothing can be ordered from zero stock."""
    store = Bookstore({'A': 0})
    before = snapshot(store)
    with pytest.raises(ValueError):
        store.place('O1', 'A', 1, 100)
    assert_unchanged(store, before)


# ---------------------------------------------------------------------------
# Lifecycle: valid transitions
# ---------------------------------------------------------------------------

def test_req_l1_l2_ship_placed_order(shop):
    """REQ-L1, REQ-L2: PLACED -> SHIPPED (T2), stock does not change."""
    shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_req_l1_l3_cancel_placed_order(shop):
    """REQ-L1, REQ-L3: PLACED -> CANCELLED (T3), reserved stock comes back."""
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == 5


# ---------------------------------------------------------------------------
# Lifecycle: invalid transitions (REQ-L4: ValueError and no state change)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('transition_id, first, second', [
    ('T4', 'ship', 'ship'),
    ('T5', 'ship', 'cancel'),
    ('T6', 'cancel', 'ship'),
    ('T7', 'cancel', 'cancel'),
])
def test_req_l1_l4_invalid_transitions(shop, transition_id, first, second):
    """REQ-L1, REQ-L3, REQ-L4: SHIPPED and CANCELLED are final states."""
    shop.place('O1', 'A', 2, 100)
    getattr(shop, first)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)('O1')
    assert_unchanged(shop, before)


@pytest.mark.parametrize('transition_id, action', [('T8', 'ship'),
                                                   ('T9', 'cancel')])
def test_req_l5_unknown_order_id_raises_key_error(shop, transition_id, action):
    """REQ-L5: ship or cancel with an unknown order ID raises KeyError."""
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)('NOPE')
    assert_unchanged(shop, before)
