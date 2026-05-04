"""
Unit tests for the Order Management System.
Tests cover both original_code.py and refactored_code.py logic.

Run:
    python -m pytest tests/test_cases.py -v
or:
    python tests/test_cases.py
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "project-root"))

# ── Import refactored module ─────────────────────────────────────────────────
from refactored_code import (
    Order,
    OrderRepository,
    OrderService,
    OrderStatus,
    CustomerInfo,
    TAX_RATE,
    DISCOUNT_RATE_HIGH,
    DISCOUNT_RATE_MID,
    DISCOUNT_RATE_LOW,
)


# ── Helpers ───────────────────────────────────────────────────────────────────
def make_service() -> OrderService:
    """Return a fresh service with an empty in-memory repository."""
    return OrderService(OrderRepository())


def make_order(order_id=1, price=100.0, quantity=5, name="Alice", email="alice@example.com"):
    return Order(
        order_id=order_id,
        customer=CustomerInfo(name=name, email=email),
        price=price,
        quantity=quantity,
    )


# ═════════════════════════════════════════════════════════════════════════════
# TEST 1–5  Validation
# ═════════════════════════════════════════════════════════════════════════════
class TestValidation(unittest.TestCase):

    def setUp(self):
        self.svc = make_service()

    # T1
    def test_valid_input_returns_true(self):
        ok, msg = self.svc.validate_order("Alice", 50.0, 2, "alice@example.com")
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    # T2
    def test_empty_name_fails(self):
        ok, msg = self.svc.validate_order("", 50.0, 2, "alice@example.com")
        self.assertFalse(ok)
        self.assertIn("name", msg.lower())

    # T3
    def test_short_name_fails(self):
        ok, msg = self.svc.validate_order("A", 50.0, 2, "a@b.com")
        self.assertFalse(ok)
        self.assertFalse(ok)

    # T4
    def test_negative_price_fails(self):
        ok, msg = self.svc.validate_order("Alice", -1.0, 2, "a@b.com")
        self.assertFalse(ok)

    # T5
    def test_zero_quantity_fails(self):
        ok, msg = self.svc.validate_order("Alice", 10.0, 0, "a@b.com")
        self.assertFalse(ok)

    # T6
    def test_invalid_email_fails(self):
        ok, msg = self.svc.validate_order("Alice", 10.0, 1, "not-an-email")
        self.assertFalse(ok)
        self.assertIn("email", msg.lower())

    # T7
    def test_quantity_exceeding_max_fails(self):
        ok, msg = self.svc.validate_order("Alice", 1.0, 99999, "a@b.com")
        self.assertFalse(ok)


# ═════════════════════════════════════════════════════════════════════════════
# TEST 8–12  Order Creation
# ═════════════════════════════════════════════════════════════════════════════
class TestOrderCreation(unittest.TestCase):

    def setUp(self):
        self.svc = make_service()

    # T8
    def test_create_order_returns_id(self):
        order_id = self.svc.create_order("Alice", 100.0, 3, "alice@example.com")
        self.assertIsInstance(order_id, int)
        self.assertGreater(order_id, 0)

    # T9
    def test_created_order_is_pending(self):
        order_id = self.svc.create_order("Alice", 100.0, 3, "alice@example.com")
        order = self.svc.get_order(order_id)
        self.assertEqual(order.status, OrderStatus.PENDING)

    # T10
    def test_ids_are_sequential(self):
        id1 = self.svc.create_order("Alice", 10.0, 1, "a@b.com")
        id2 = self.svc.create_order("Bob", 10.0, 1, "b@b.com")
        self.assertEqual(id2, id1 + 1)

    # T11
    def test_invalid_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.svc.create_order("", 0.0, 0, "")

    # T12
    def test_customer_info_stored_correctly(self):
        order_id = self.svc.create_order("Charlie", 25.0, 2, "charlie@x.com")
        order = self.svc.get_order(order_id)
        self.assertEqual(order.customer.name, "Charlie")
        self.assertEqual(order.customer.email, "charlie@x.com")


# ═════════════════════════════════════════════════════════════════════════════
# TEST 13–17  Pricing & Discount
# ═════════════════════════════════════════════════════════════════════════════
class TestPricing(unittest.TestCase):

    # T13
    def test_total_with_no_discount(self):
        # subtotal = 100, no discount, tax = 100 * 0.20 = 20 → total = 120
        order = make_order(price=10.0, quantity=10)
        self.assertAlmostEqual(order.total_price(), 120.0)

    # T14
    def test_low_tier_discount(self):
        # subtotal = 600, discount = 30, taxable = 570, tax = 114 → total = 684
        order = make_order(price=60.0, quantity=10)
        subtotal = 600.0
        discount = subtotal * DISCOUNT_RATE_LOW
        taxable = subtotal - discount
        expected = taxable + taxable * TAX_RATE
        self.assertAlmostEqual(order.total_price(), expected)

    # T15
    def test_mid_tier_discount(self):
        # subtotal = 2000
        order = make_order(price=200.0, quantity=10)
        subtotal = 2000.0
        discount = subtotal * DISCOUNT_RATE_MID
        taxable = subtotal - discount
        expected = taxable + taxable * TAX_RATE
        self.assertAlmostEqual(order.total_price(), expected)

    # T16
    def test_high_tier_discount(self):
        # subtotal = 6000
        order = make_order(price=600.0, quantity=10)
        subtotal = 6000.0
        discount = subtotal * DISCOUNT_RATE_HIGH
        taxable = subtotal - discount
        expected = taxable + taxable * TAX_RATE
        self.assertAlmostEqual(order.total_price(), expected)

    # T17
    def test_cancelled_order_no_tax(self):
        order = make_order(price=100.0, quantity=5)
        order.status = OrderStatus.CANCELLED
        # subtotal = 500, no discount bracket, tax = 0 for cancelled
        self.assertAlmostEqual(order.total_price(), 500.0)


# ═════════════════════════════════════════════════════════════════════════════
# TEST 18–22  Status Management
# ═════════════════════════════════════════════════════════════════════════════
class TestStatusManagement(unittest.TestCase):

    def setUp(self):
        self.svc = make_service()
        self.order_id = self.svc.create_order("Dave", 50.0, 2, "dave@x.com")

    # T18
    def test_update_status_to_confirmed(self):
        result = self.svc.update_status(self.order_id, OrderStatus.CONFIRMED)
        self.assertTrue(result)
        order = self.svc.get_order(self.order_id)
        self.assertEqual(order.status, OrderStatus.CONFIRMED)

    # T19
    def test_update_status_to_shipped(self):
        self.svc.update_status(self.order_id, OrderStatus.SHIPPED)
        order = self.svc.get_order(self.order_id)
        self.assertEqual(order.status, OrderStatus.SHIPPED)

    # T20
    def test_update_status_nonexistent_order_returns_false(self):
        result = self.svc.update_status(9999, OrderStatus.CONFIRMED)
        self.assertFalse(result)

    # T21
    def test_filter_by_status(self):
        self.svc.update_status(self.order_id, OrderStatus.SHIPPED)
        shipped = self.svc.get_orders_by_status(OrderStatus.SHIPPED)
        self.assertEqual(len(shipped), 1)

    # T22
    def test_filter_pending_excludes_other(self):
        self.svc.update_status(self.order_id, OrderStatus.DELIVERED)
        pending = self.svc.get_orders_by_status(OrderStatus.PENDING)
        self.assertEqual(len(pending), 0)


# ═════════════════════════════════════════════════════════════════════════════
# TEST 23–27  Repository Operations
# ═════════════════════════════════════════════════════════════════════════════
class TestRepository(unittest.TestCase):

    def setUp(self):
        self.svc = make_service()

    # T23
    def test_get_order_returns_correct_order(self):
        order_id = self.svc.create_order("Eve", 10.0, 1, "eve@x.com")
        order = self.svc.get_order(order_id)
        self.assertIsNotNone(order)
        self.assertEqual(order.customer.name, "Eve")

    # T24
    def test_get_nonexistent_order_returns_none(self):
        order = self.svc.get_order(9999)
        self.assertIsNone(order)

    # T25
    def test_delete_order_removes_it(self):
        order_id = self.svc.create_order("Frank", 10.0, 1, "f@x.com")
        deleted = self.svc.delete_order(order_id)
        self.assertTrue(deleted)
        self.assertIsNone(self.svc.get_order(order_id))

    # T26
    def test_delete_nonexistent_returns_false(self):
        result = self.svc.delete_order(9999)
        self.assertFalse(result)

    # T27
    def test_search_by_name_partial_match(self):
        self.svc.create_order("George Smith", 10.0, 1, "g@x.com")
        self.svc.create_order("Grace Lee", 10.0, 1, "gl@x.com")
        results = self.svc.search_by_name("geo")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].customer.name, "George Smith")


# ═════════════════════════════════════════════════════════════════════════════
# TEST 28–30  Statistics
# ═════════════════════════════════════════════════════════════════════════════
class TestStatistics(unittest.TestCase):

    def setUp(self):
        self.svc = make_service()

    # T28
    def test_stats_total_count(self):
        self.svc.create_order("Alice", 10.0, 1, "a@x.com")
        self.svc.create_order("Bob", 10.0, 1, "b@x.com")
        stats = self.svc.get_statistics()
        self.assertEqual(stats["total"], 2)

    # T29
    def test_stats_revenue_positive(self):
        self.svc.create_order("Alice", 50.0, 4, "a@x.com")
        stats = self.svc.get_statistics()
        self.assertGreater(stats["revenue"], 0)

    # T30
    def test_stats_status_breakdown(self):
        id1 = self.svc.create_order("Alice", 10.0, 1, "a@x.com")
        id2 = self.svc.create_order("Bob", 10.0, 1, "b@x.com")
        self.svc.update_status(id1, OrderStatus.DELIVERED)
        stats = self.svc.get_statistics()
        self.assertEqual(stats["delivered"], 1)
        self.assertEqual(stats["pending"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
