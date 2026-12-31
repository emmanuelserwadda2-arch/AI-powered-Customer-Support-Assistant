
import re
from threading import RLock


class OrderConversation:

    PRODUCTS = {
        "broiler chickens": "Broiler chickens",
        "broiler chicken": "Broiler chickens",
        "broilers": "Broiler chickens",
        "broiler": "Broiler chickens",
        "piglets": "Piglets",
        "mature pigs": "Mature pigs",
        "pork": "Pork",
        "yoghurt": "Yoghurt",
        "yogurt": "Yoghurt",
        "coffee": "Coffee",
    }

    def __init__(self, order_manager):
        self.order_manager = order_manager
        self.sessions = {}
        self.lock = RLock()

    def extract_order_request(self, message):
        text = message.lower()

        quantity_match = re.search(r"\b(\d+)\b", text)

        if not quantity_match:
            return None

        quantity = int(quantity_match.group(1))

        if quantity <= 0:
            return None

        for keyword, product in self.PRODUCTS.items():
            if keyword in text:
                return {
                    "product": product,
                    "quantity": quantity
                }

        return None

    def start_order(self, customer_id, message):

        if customer_id in self.sessions:
            return "You already have an order in progress."

        order_request = self.extract_order_request(message)

        if not order_request:
            return (
                "Please specify the product and quantity. "
                "For example: I want 20 broiler chickens."
            )

        self.sessions[customer_id] = {
            **order_request,
            "customer_name": None,
            "customer_contact": None,
            "fulfilment": None,
            "delivery_location": None,
            "stage": "name"
        }

        return "Certainly! May I have your full name?"

    def handle_message(self, customer_id, message):
        """Safely process messages from concurrent customers."""

        with self.lock:
            return self._handle_message(customer_id, message)

    def _handle_message(self, customer_id, message):

        session = self.sessions.get(customer_id)

        if not session:
            return self.start_order(customer_id, message)

        message = message.strip()

        if not message:
            return "Please provide the requested information."

        stage = session["stage"]

        if stage == "name":
            session["customer_name"] = message
            session["stage"] = "contact"
            return "Thank you. What is your contact number?"

        elif stage == "contact":
            contact = re.sub(r"[\s-]", "", message)

            if not re.fullmatch(r"\+?\d{7,15}", contact):
                return "Please enter a valid contact number."

            session["customer_contact"] = contact
            session["stage"] = "fulfilment"
            return "Would you prefer farm pickup or delivery?"

        
        elif stage == "fulfilment":
            choice = message.lower().strip()
            choice = " ".join(choice.split())

            pickup_phrases = [
                "pickup",
                "pick up",
                "farm pickup",
                "collect",
                "collect from farm",
                "i want pickup",
                "i want farm pickup",
                "i prefer pickup",
                "i will pick up"
            ]

            delivery_phrases = [
                "delivery",
                "deliver",
                "i want delivery",
                "i prefer delivery",
                "deliver to me",
                "home delivery"
            ]

            if any(phrase in choice for phrase in pickup_phrases):
                session["fulfilment"] = "pickup"
                return self.save_order(customer_id)

            elif any(phrase in choice for phrase in delivery_phrases):
                session["fulfilment"] = "delivery"
                session["stage"] = "location"
                return "Please provide your delivery location."

            return (
                "I didn't understand your preference. "
                "Would you prefer farm pickup or delivery?"
            )


        elif stage == "location":
            session["delivery_location"] = message
            return self.save_order(customer_id)

    def save_order(self, customer_id):

        session = self.sessions[customer_id]

        order = self.order_manager.create_order(
            product=session["product"],
            quantity=session["quantity"],
            customer_name=session["customer_name"],
            customer_contact=session["customer_contact"],
            fulfilment=session["fulfilment"],
            delivery_location=session["delivery_location"]
        )

        del self.sessions[customer_id]

        return (
            f"Thank you! Your order request has been recorded.\n"
            f"Order reference: {order['order_id']}\n"
            f"Product: {order['product']}\n"
            f"Quantity: {order['quantity']}\n"
            f"Status: Pending confirmation.\n\n"
            "Our team will confirm availability, pricing and "
            "fulfilment arrangements."
        )
