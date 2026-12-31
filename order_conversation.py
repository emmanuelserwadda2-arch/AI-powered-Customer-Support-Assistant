

import re
from threading import RLock
from uuid import uuid4

from database import (
    delete_order_session,
    get_all_order_sessions,
    save_order_session
)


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

    CONFIRM_PHRASES = {
        "confirm",
        "yes",
        "yes confirm",
        "confirm order",
        "place order",
        "submit order"
    }

    CANCEL_PHRASES = {
        "cancel",
        "cancel order",
        "cancel my order",
        "stop order",
        "never mind"
    }

    def __init__(self, order_manager):
        self.order_manager = order_manager
        self.sessions = get_all_order_sessions()
        self.lock = RLock()

    def extract_order_request(self, message):
        text = message.lower()

        quantity_match = re.search(r"\b(\d+)\b", text)

        if not quantity_match:
            return None

        quantity = int(quantity_match.group(1))

        if quantity <= 0:
            return None

        for keyword in sorted(self.PRODUCTS, key=len, reverse=True):
            if keyword in text:
                return {
                    "product": self.PRODUCTS[keyword],
                    "quantity": quantity
                }

        return None

    def _persist_session(self, customer_id):
        save_order_session(
            customer_id,
            self.sessions[customer_id]
        )

    def _remove_session(self, customer_id):
        self.sessions.pop(customer_id, None)
        delete_order_session(customer_id)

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
            "idempotency_key": str(uuid4()),
            "stage": "name"
        }

        self._persist_session(customer_id)

        return "Certainly! May I have your full name?"

    def handle_message(self, customer_id, message):
        with self.lock:
            return self._handle_message(customer_id, message)

    def _handle_message(self, customer_id, message):
        message = message.strip()

        if not message:
            return "Please provide the requested information."

        session = self.sessions.get(customer_id)

        if session is None:
            return self.start_order(customer_id, message)

        normalized = " ".join(message.lower().split())

        if normalized in self.CANCEL_PHRASES:
            self._remove_session(customer_id)
            return (
                "Your order request has been cancelled. "
                "No order was submitted."
            )

        stage = session["stage"]

        if stage == "name":
            session["customer_name"] = message
            session["stage"] = "contact"
            self._persist_session(customer_id)
            return "Thank you. What is your contact number?"

        if stage == "contact":
            contact = re.sub(r"[\s-]", "", message)

            if not re.fullmatch(r"\+?\d{7,15}", contact):
                return "Please enter a valid contact number."

            session["customer_contact"] = contact
            session["stage"] = "fulfilment"
            self._persist_session(customer_id)

            return "Would you prefer farm pickup or delivery?"

        if stage == "fulfilment":
            choice = normalized

            pickup_phrases = {
                "pickup",
                "pick up",
                "farm pickup",
                "collect",
                "collect from farm",
                "i want pickup",
                "i want farm pickup",
                "i prefer pickup",
                "i will pick up"
            }

            delivery_phrases = {
                "delivery",
                "deliver",
                "i want delivery",
                "i prefer delivery",
                "deliver to me",
                "home delivery"
            }

            if choice in pickup_phrases:
                session["fulfilment"] = "pickup"
                session["delivery_location"] = None
                session["stage"] = "review"
                self._persist_session(customer_id)
                return self.order_summary(session)

            if choice in delivery_phrases:
                session["fulfilment"] = "delivery"
                session["stage"] = "location"
                self._persist_session(customer_id)
                return "Please provide your delivery location."

            return (
                "I didn't understand your preference. "
                "Would you prefer farm pickup or delivery?"
            )

        if stage == "location":
            session["delivery_location"] = message
            session["stage"] = "review"
            self._persist_session(customer_id)
            return self.order_summary(session)

        if stage == "review":
            if normalized in self.CONFIRM_PHRASES:
                return self.save_order(customer_id)

            if normalized in {"edit", "change", "edit order"}:
                return (
                    "To edit your order, tell me what to change. "
                    "For example: change quantity to 25."
                )

            edit_response = self.edit_order(
                customer_id,
                message
            )

            if edit_response:
                return edit_response

            return (
                "Please confirm your order, cancel it, or tell me "
                "what you would like to change."
            )

        return "Something went wrong with this order session. Please try again."

    def order_summary(self, session):
        summary = (
            "Please review your order:\n\n"
            f"Product: {session['product']}\n"
            f"Quantity: {session['quantity']}\n"
            f"Customer name: {session['customer_name']}\n"
            f"Contact: {session['customer_contact']}\n"
            f"Fulfilment: {session['fulfilment'].title()}\n"
        )

        if session["fulfilment"] == "delivery":
            summary += (
                f"Delivery location: "
                f"{session['delivery_location']}\n"
            )

        summary += (
            "\nReply CONFIRM to submit your order, "
            "CANCEL to cancel it, or tell me what to change."
        )

        return summary

    def edit_order(self, customer_id, message):
        session = self.sessions[customer_id]

        match = re.fullmatch(
            r"\s*change\s+"
            r"(quantity|product|name|contact|fulfilment|location)"
            r"\s+to\s+(.+?)\s*",
            message,
            flags=re.IGNORECASE
        )

        if not match:
            return None

        field = match.group(1).lower()
        value = match.group(2).strip()

        if field == "quantity":
            if not re.fullmatch(r"\d+", value):
                return "Please provide a positive whole-number quantity."

            quantity = int(value)

            if quantity <= 0:
                return "Quantity must be greater than zero."

            session["quantity"] = quantity

        elif field == "product":
            product_request = self.extract_order_request(
                f"1 {value}"
            )

            if not product_request:
                return "That product is not currently supported."

            session["product"] = product_request["product"]

        elif field == "name":
            session["customer_name"] = value

        elif field == "contact":
            contact = re.sub(r"[\s-]", "", value)

            if not re.fullmatch(r"\+?\d{7,15}", contact):
                return "Please enter a valid contact number."

            session["customer_contact"] = contact

        elif field == "fulfilment":
            choice = value.lower()

            if choice in {"pickup", "farm pickup", "pick up"}:
                session["fulfilment"] = "pickup"
                session["delivery_location"] = None

            elif choice in {"delivery", "deliver"}:
                session["fulfilment"] = "delivery"

                if not session["delivery_location"]:
                    session["stage"] = "location"
                    self._persist_session(customer_id)
                    return "Please provide your delivery location."

            else:
                return "Please choose pickup or delivery."

        elif field == "location":
            if session["fulfilment"] != "delivery":
                return "A delivery location is only needed for delivery."

            session["delivery_location"] = value

        self._persist_session(customer_id)
        return self.order_summary(session)

    def save_order(self, customer_id):
        session = self.sessions[customer_id]

        order = self.order_manager.create_order(
            product=session["product"],
            quantity=session["quantity"],
            customer_name=session["customer_name"],
            customer_contact=session["customer_contact"],
            fulfilment=session["fulfilment"],
            delivery_location=session["delivery_location"],
            idempotency_key=session["idempotency_key"]
        )

        self._remove_session(customer_id)

        return (
            "Thank you! Your order request has been submitted.\n"
            f"Order reference: {order['order_id']}\n"
            f"Product: {order['product']}\n"
            f"Quantity: {order['quantity']}\n"
            "Status: Pending confirmation.\n\n"
            "Our team will confirm availability, pricing and "
            "fulfilment arrangements."
        )
