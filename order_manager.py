
from datetime import datetime
from uuid import uuid4


class OrderManager:

    def __init__(self):
        self.orders = {}

    def create_order(
        self,
        product,
        quantity,
        customer_name,
        customer_contact,
        fulfilment,
        delivery_location=None
    ):

        # Validate required information
        if not product or not customer_name or not customer_contact:
            raise ValueError("Required customer and product details are missing.")

        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")

        if fulfilment not in ["pickup", "delivery"]:
            raise ValueError("Fulfilment must be pickup or delivery.")

        if fulfilment == "delivery" and not delivery_location:
            raise ValueError("Delivery location is required.")

        # Generate unique order ID
        order_id = f"GMD-{uuid4().hex[:8].upper()}"

        # Create order record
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

        # Store order
        self.orders[order_id] = order

        return order

    def get_order(self, order_id):
        return self.orders.get(order_id)
