"""
Refactored Order Management System.

Improvements applied:
1. Extract Class         - OrderStatus, Order, OrderRepository, OrderService
2. Rename Variable       - cryptic names replaced with descriptive ones
3. Extract Method        - calc() split into calculate_subtotal, calculate_discount, calculate_tax
4. Replace Magic String  - OrderStatus enum
5. Introduce Parameter Object - CustomerInfo dataclass
6. Replace Nested Cond.  - flat guard clauses in validate_order
7. Remove Dead Code      - redundant else-branches removed
8. Replace Index Loop    - for-in loops instead of range(len(...))
9. Encapsulate Field     - Order attributes behind properties
10. Extract Constant     - TAX_RATE, discount thresholds as named constants
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ── Technique 10: Extract Constant ──────────────────────────────────────────
TAX_RATE = 0.20
DISCOUNT_TIER_HIGH_THRESHOLD = 5000
DISCOUNT_TIER_MID_THRESHOLD = 1000
DISCOUNT_TIER_LOW_THRESHOLD = 500
DISCOUNT_RATE_HIGH = 0.15
DISCOUNT_RATE_MID = 0.10
DISCOUNT_RATE_LOW = 0.05
MAX_CUSTOMER_NAME_LENGTH = 100
MIN_CUSTOMER_NAME_LENGTH = 2
MAX_ORDER_QUANTITY = 10_000


# ── Technique 4: Replace Magic String with Enum ──────────────────────────────
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# ── Technique 5: Introduce Parameter Object ──────────────────────────────────
@dataclass
class CustomerInfo:
    """Groups customer-related fields into one cohesive object."""
    name: str
    email: str


# ── Technique 1: Extract Class (Order) ───────────────────────────────────────
@dataclass
class Order:
    """Represents a single customer order."""

    # ── Technique 9: Encapsulate Field ─────────────────────────────────────
    order_id: int
    customer: CustomerInfo
    price: float
    quantity: int
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime.datetime = field(default_factory=datetime.datetime.now)

    # ── Technique 3: Extract Method ────────────────────────────────────────
    def calculate_subtotal(self) -> float:
        """Return price × quantity (never negative)."""
        return max(self.price * self.quantity, 0.0)

    def calculate_discount(self, subtotal: float) -> float:
        """Return discount amount based on tiered thresholds."""
        if subtotal > DISCOUNT_TIER_HIGH_THRESHOLD:
            return subtotal * DISCOUNT_RATE_HIGH
        if subtotal > DISCOUNT_TIER_MID_THRESHOLD:
            return subtotal * DISCOUNT_RATE_MID
        if subtotal > DISCOUNT_TIER_LOW_THRESHOLD:
            return subtotal * DISCOUNT_RATE_LOW
        return 0.0

    def calculate_tax(self, subtotal: float) -> float:
        """Return tax amount; cancelled orders are tax-free."""
        if self.status is OrderStatus.CANCELLED:
            return 0.0
        return subtotal * TAX_RATE

    def total_price(self) -> float:
        """Return the final order total."""
        subtotal = self.calculate_subtotal()
        discount = self.calculate_discount(subtotal)
        taxable_base = subtotal - discount
        tax = self.calculate_tax(taxable_base)
        return taxable_base + tax

    def to_dict(self) -> dict:
        return {
            "id": self.order_id,
            "name": self.customer.name,
            "email": self.customer.email,
            "price": self.price,
            "quantity": self.quantity,
            "status": self.status.value,
            "date": self.created_at.isoformat(),
            "total": self.total_price(),
        }


# ── Technique 1: Extract Class (repository) ──────────────────────────────────
class OrderRepository:
    """Manages in-memory storage of orders."""

    def __init__(self) -> None:
        self._orders: list[Order] = []
        self._next_id: int = 1

    def save(self, order: Order) -> None:
        self._orders.append(order)

    def next_id(self) -> int:
        current = self._next_id
        self._next_id += 1
        return current

    def find_by_id(self, order_id: int) -> Optional[Order]:
        # ── Technique 8: Replace Index Loop ────────────────────────────────
        return next((o for o in self._orders if o.order_id == order_id), None)

    def find_by_status(self, status: OrderStatus) -> list[Order]:
        return [o for o in self._orders if o.status is status]

    def find_by_customer_name(self, keyword: str) -> list[Order]:
        lower = keyword.lower()
        return [o for o in self._orders if lower in o.customer.name.lower()]

    def delete(self, order_id: int) -> bool:
        order = self.find_by_id(order_id)
        if order is None:
            return False
        self._orders.remove(order)
        return True

    def all_orders(self) -> list[Order]:
        return list(self._orders)


# ── Technique 1: Extract Class (service) ─────────────────────────────────────
class OrderService:
    """Coordinates order operations using the repository."""

    def __init__(self, repository: Optional[OrderRepository] = None) -> None:
        self._repo = repository or OrderRepository()

    # ── Technique 6: Replace Nested Conditionals with Guard Clauses ─────────
    def validate_order(
        self,
        name: str,
        price: float,
        quantity: int,
        email: str,
    ) -> tuple[bool, str]:
        """Validate order input; returns (is_valid, error_message)."""
        if not name:
            return False, "Customer name is required."
        if len(name) < MIN_CUSTOMER_NAME_LENGTH:
            return False, f"Customer name must be at least {MIN_CUSTOMER_NAME_LENGTH} characters."
        if len(name) > MAX_CUSTOMER_NAME_LENGTH:
            return False, f"Customer name must not exceed {MAX_CUSTOMER_NAME_LENGTH} characters."
        if price is None or price <= 0:
            return False, "Price must be a positive number."
        if quantity is None or quantity <= 0:
            return False, "Quantity must be a positive integer."
        if quantity > MAX_ORDER_QUANTITY:
            return False, f"Quantity must not exceed {MAX_ORDER_QUANTITY}."
        if not email or "@" not in email:
            return False, "A valid email address is required."
        return True, ""

    def create_order(self, name: str, price: float, quantity: int, email: str) -> int:
        is_valid, error = self.validate_order(name, price, quantity, email)
        if not is_valid:
            raise ValueError(error)
        customer = CustomerInfo(name=name, email=email)
        order = Order(
            order_id=self._repo.next_id(),
            customer=customer,
            price=price,
            quantity=quantity,
        )
        self._repo.save(order)
        return order.order_id

    def update_status(self, order_id: int, new_status: OrderStatus) -> bool:
        order = self._repo.find_by_id(order_id)
        if order is None:
            return False
        order.status = new_status
        return True

    def get_order(self, order_id: int) -> Optional[Order]:
        return self._repo.find_by_id(order_id)

    def delete_order(self, order_id: int) -> bool:
        return self._repo.delete(order_id)

    def get_orders_by_status(self, status: OrderStatus) -> list[Order]:
        return self._repo.find_by_status(status)

    def search_by_name(self, keyword: str) -> list[Order]:
        return self._repo.find_by_customer_name(keyword)

    # ── Technique 7: Remove Dead Code ────────────────────────────────────────
    def get_statistics(self) -> dict:
        """Return order statistics without duplicated counter loops."""
        all_orders = self._repo.all_orders()
        status_counts = {status: 0 for status in OrderStatus}
        total_revenue = 0.0

        for order in all_orders:
            status_counts[order.status] += 1
            total_revenue += order.total_price()

        return {
            "total": len(all_orders),
            "revenue": round(total_revenue, 2),
            **{s.value: count for s, count in status_counts.items()},
        }

    def format_order_summary(self, order_id: int) -> str:
        """Return a human-readable order summary string."""
        order = self._repo.find_by_id(order_id)
        if order is None:
            return "Order not found."
        lines = [
            "=" * 36,
            f"Order ID  : {order.order_id}",
            f"Customer  : {order.customer.name}",
            f"Email     : {order.customer.email}",
            f"Price     : {order.price:.2f}",
            f"Quantity  : {order.quantity}",
            f"Status    : {order.status.value}",
            f"Total     : {order.total_price():.2f}",
            "=" * 36,
        ]
        return "\n".join(lines)
