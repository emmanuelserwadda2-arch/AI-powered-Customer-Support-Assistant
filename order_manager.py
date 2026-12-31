

from datetime import datetime, timezone
from uuid import uuid4

from database import get_connection, initialize_database


class OrderManager:

    ALLOWED_TRANSITIONS = {
        "pending_confirmation": ["confirmed", "cancelled"],
        "confirmed": ["processing", "cancelled"],
        "processing": ["completed"],
        "completed": [],
        "cancelled": []
    }

    def __init__(self):
        initialize_database()

    def create_order(
        self,
        product,
        quantity,
        customer_name,
        customer_contact,
        fulfilment,
        delivery_location=None,
        idempotency_key=None
    ):

        if not all([product, customer_name, customer_contact]):
            raise ValueError("Required customer and product details are missing.")

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            raise ValueError("Quantity must be a positive whole number.")

        if fulfilment not in ["pickup", "delivery"]:
            raise ValueError("Fulfilment must be pickup or delivery.")

        if fulfilment == "delivery" and not delivery_location:
            raise ValueError("Delivery location is required.")

        connection = get_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            if idempotency_key:
                existing = connection.execute("""
                    SELECT * FROM orders
                    WHERE idempotency_key = ?
                """, (idempotency_key,)).fetchone()

                if existing:
                    existing_order = dict(existing)

                    expected = {
                        "product": product,
                        "quantity": quantity,
                        "customer_name": customer_name,
                        "customer_contact": customer_contact,
                        "fulfilment": fulfilment,
                        "delivery_location": delivery_location
                    }

                    actual = {
                        key: existing_order[key]
                        for key in expected
                    }

                    if actual != expected:
                        raise ValueError(
                            "Idempotency key has already been used "
                            "for a different order."
                        )

                    connection.commit()
                    return existing_order

            order = {
                "order_id": f"GMD-{uuid4().hex[:12].upper()}",
                "product": product,
                "quantity": quantity,
                "customer_name": customer_name,
                "customer_contact": customer_contact,
                "fulfilment": fulfilment,
                "delivery_location": delivery_location,
                "status": "pending_confirmation",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "idempotency_key": idempotency_key
            }

            connection.execute("""
                INSERT INTO orders (
                    order_id, product, quantity, customer_name,
                    customer_contact, fulfilment, delivery_location,
                    status, created_at, idempotency_key
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order["order_id"],
                order["product"],
                order["quantity"],
                order["customer_name"],
                order["customer_contact"],
                order["fulfilment"],
                order["delivery_location"],
                order["status"],
                order["created_at"],
                order["idempotency_key"]
            ))

            connection.commit()
            return order

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def update_order_status(self, order_id, new_status):

        if new_status not in self.ALLOWED_TRANSITIONS:
            raise ValueError("Invalid order status.")

        connection = get_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            current_order = connection.execute("""
                SELECT status
                FROM orders
                WHERE order_id = ?
            """, (order_id,)).fetchone()

            if current_order is None:
                connection.rollback()
                return False

            current_status = current_order["status"]

            if new_status not in self.ALLOWED_TRANSITIONS[current_status]:
                raise ValueError(
                    f"Cannot change order from {current_status} "
                    f"to {new_status}."
                )

            cursor = connection.execute("""
                UPDATE orders
                SET status = ?
                WHERE order_id = ? AND status = ?
            """, (new_status, order_id, current_status))

            if cursor.rowcount != 1:
                raise RuntimeError("Order status update conflict.")

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_order(self, order_id):

        connection = get_connection()

        try:
            result = connection.execute("""
                SELECT * FROM orders
                WHERE order_id = ?
            """, (order_id,)).fetchone()

            return dict(result) if result else None

        finally:
            connection.close()
