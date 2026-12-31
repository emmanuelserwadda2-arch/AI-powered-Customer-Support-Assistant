
from datetime import datetime
from uuid import uuid4

from database import get_connection, initialize_database


class OrderManager:

    def __init__(self):
        initialize_database()

    def create_order(
        self,
        product,
        quantity,
        customer_name,
        customer_contact,
        fulfilment,
        delivery_location=None
    ):

        if not product or not customer_name or not customer_contact:
            raise ValueError("Required customer and product details are missing.")

        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")

        if fulfilment not in ["pickup", "delivery"]:
            raise ValueError("Fulfilment must be pickup or delivery.")

        if fulfilment == "delivery" and not delivery_location:
            raise ValueError("Delivery location is required.")

        order_id = f"GMD-{uuid4().hex[:12].upper()}"

        order = {
            "order_id": order_id,
            "product": product,
            "quantity": quantity,
            "customer_name": customer_name,
            "customer_contact": customer_contact,
            "fulfilment": fulfilment,
            "delivery_location": delivery_location,
            "status": "pending_confirmation",
            "created_at": datetime.now().isoformat()
        }

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO orders (
                    order_id, product, quantity, customer_name,
                    customer_contact, fulfilment, delivery_location,
                    status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order["order_id"],
                order["product"],
                order["quantity"],
                order["customer_name"],
                order["customer_contact"],
                order["fulfilment"],
                order["delivery_location"],
                order["status"],
                order["created_at"]
            ))

            connection.commit()

        finally:
            connection.close()

        return order

    
    def update_order_status(self, order_id, new_status):

        allowed_transitions = {
            "pending_confirmation": ["confirmed", "cancelled"],
            "confirmed": ["processing", "cancelled"],
            "processing": ["completed"],
            "completed": [],
            "cancelled": []
        }

        current_order = self.get_order(order_id)

        if current_order is None:
            return False

        current_status = current_order["status"]

        if new_status not in allowed_transitions:
            raise ValueError("Invalid order status.")

        if new_status not in allowed_transitions[current_status]:
            raise ValueError(
                f"Cannot change order from {current_status} to {new_status}."
            )

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "UPDATE orders SET status = ? WHERE order_id = ?",
                (new_status, order_id)
            )

            connection.commit()

        finally:
            connection.close()

        return True

    
    def get_order(self, order_id):

        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT * FROM orders WHERE order_id = ?",
                (order_id,)
            )

            result = cursor.fetchone()

            if result is None:
                return None

            columns = [column[0] for column in cursor.description]

            return dict(zip(columns, result))

        finally:
            connection.close()
