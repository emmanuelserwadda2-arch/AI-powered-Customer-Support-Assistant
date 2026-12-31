
import os
import tempfile
import unittest

import database
from order_manager import OrderManager
from order_conversation import OrderConversation


class TestOrderConversation(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_database_name = database.DATABASE_NAME

        database.DATABASE_NAME = os.path.join(
            self.temp_dir.name,
            "test_gmd.db"
        )

        self.order_manager = OrderManager()
        self.bot = OrderConversation(self.order_manager)

    def tearDown(self):
        database.DATABASE_NAME = self.previous_database_name
        self.temp_dir.cleanup()

    def start_pickup_order(self, customer_id="customer_1"):
        self.bot.handle_message(
            customer_id,
            "I want 20 broiler chickens"
        )
        self.bot.handle_message(customer_id, "John")
        self.bot.handle_message(customer_id, "0700000000")

        return self.bot.handle_message(customer_id, "pickup")

    def confirm_order(self, customer_id="customer_1"):
        return self.bot.handle_message(customer_id, "CONFIRM")

    def test_start_order(self):
        response = self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )

        self.assertIn("full name", response)
        self.assertIn("customer_1", self.bot.sessions)

    def test_invalid_phone_number(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )
        self.bot.handle_message("customer_1", "John")

        response = self.bot.handle_message(
            "customer_1",
            "invalid-number"
        )

        self.assertEqual(
            response,
            "Please enter a valid contact number."
        )

        self.assertEqual(
            self.bot.sessions["customer_1"]["stage"],
            "contact"
        )

    def test_pickup_requires_explicit_confirmation(self):
        response = self.start_pickup_order()

        self.assertIn("Please review your order", response)
        self.assertIn("CONFIRM", response)

        self.assertEqual(
            self.bot.sessions["customer_1"]["stage"],
            "review"
        )

        self.assertEqual(
            self.bot.sessions["customer_1"]["fulfilment"],
            "pickup"
        )

    def test_order_is_not_saved_before_confirmation(self):
        self.start_pickup_order()

        connection = database.get_connection()

        try:
            count = connection.execute(
                "SELECT COUNT(*) FROM orders"
            ).fetchone()[0]
        finally:
            connection.close()

        self.assertEqual(count, 0)

    def test_successful_pickup_order(self):
        self.start_pickup_order()

        response = self.confirm_order()

        self.assertIn("Your order request has been submitted", response)

        order_id = response.split("Order reference: ")[1].splitlines()[0]
        saved_order = self.order_manager.get_order(order_id)

        self.assertIsNotNone(saved_order)
        self.assertEqual(saved_order["product"], "Broiler chickens")
        self.assertEqual(saved_order["quantity"], 20)
        self.assertEqual(saved_order["customer_name"], "John")
        self.assertEqual(saved_order["fulfilment"], "pickup")
        self.assertEqual(saved_order["status"], "pending_confirmation")

        self.assertNotIn("customer_1", self.bot.sessions)

    def test_delivery_requires_location(self):
        self.bot.handle_message(
            "customer_1",
            "I want 10 piglets"
        )
        self.bot.handle_message("customer_1", "Mary")
        self.bot.handle_message("customer_1", "0700000001")

        response = self.bot.handle_message(
            "customer_1",
            "delivery"
        )

        self.assertEqual(
            response,
            "Please provide your delivery location."
        )

        self.assertEqual(
            self.bot.sessions["customer_1"]["stage"],
            "location"
        )

        response = self.bot.handle_message(
            "customer_1",
            "Gayaza Village"
        )

        self.assertIn("Please review your order", response)

        self.assertIsNone(
            self.order_manager.get_order("GMD-NONEXISTENT")
        )

        response = self.confirm_order()

        order_id = response.split("Order reference: ")[1].splitlines()[0]
        saved_order = self.order_manager.get_order(order_id)

        self.assertEqual(saved_order["fulfilment"], "delivery")
        self.assertEqual(saved_order["delivery_location"], "Gayaza Village")

    def test_customers_have_separate_sessions(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )
        self.bot.handle_message(
            "customer_2",
            "I want 5 piglets"
        )

        self.bot.handle_message("customer_1", "John")
        self.bot.handle_message("customer_2", "Mary")

        self.bot.handle_message("customer_1", "0700000000")
        self.bot.handle_message("customer_2", "0700000001")

        self.bot.handle_message("customer_1", "pickup")
        self.bot.handle_message("customer_2", "pickup")

        response_1 = self.confirm_order("customer_1")
        response_2 = self.confirm_order("customer_2")

        order_1 = self.order_manager.get_order(
            response_1.split("Order reference: ")[1].splitlines()[0]
        )

        order_2 = self.order_manager.get_order(
            response_2.split("Order reference: ")[1].splitlines()[0]
        )

        self.assertEqual(order_1["customer_name"], "John")
        self.assertEqual(order_1["product"], "Broiler chickens")

        self.assertEqual(order_2["customer_name"], "Mary")
        self.assertEqual(order_2["product"], "Piglets")

    def test_rejects_unknown_product(self):
        response = self.bot.handle_message(
            "customer_1",
            "I want 20 tomatoes"
        )

        self.assertIn(
            "Please specify the product and quantity",
            response
        )

        self.assertNotIn("customer_1", self.bot.sessions)

    def test_natural_language_farm_pickup(self):
        response = self.start_pickup_order()

        self.assertIn("Please review your order", response)

    def test_natural_language_pickup_preference(self):
        self.bot.handle_message("customer_1", "I want 10 piglets")
        self.bot.handle_message("customer_1", "Mary")
        self.bot.handle_message("customer_1", "0700000001")

        response = self.bot.handle_message(
            "customer_1",
            "I prefer pickup"
        )

        self.assertIn("Please review your order", response)

    def test_natural_language_delivery_preference(self):
        self.bot.handle_message("customer_1", "I want 5 piglets")
        self.bot.handle_message("customer_1", "Mary")
        self.bot.handle_message("customer_1", "0700000001")

        response = self.bot.handle_message(
            "customer_1",
            "I prefer delivery"
        )

        self.assertEqual(
            response,
            "Please provide your delivery location."
        )

    def test_natural_language_deliver_to_me(self):
        self.bot.handle_message(
            "customer_1",
            "I want 10 broiler chickens"
        )
        self.bot.handle_message("customer_1", "John")
        self.bot.handle_message("customer_1", "0700000000")

        response = self.bot.handle_message(
            "customer_1",
            "Deliver to me"
        )

        self.assertEqual(
            response,
            "Please provide your delivery location."
        )

    def test_session_survives_application_restart(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )
        self.bot.handle_message("customer_1", "John")

        original_key = self.bot.sessions["customer_1"]["idempotency_key"]

        restarted_bot = OrderConversation(self.order_manager)

        self.assertIn("customer_1", restarted_bot.sessions)
        self.assertEqual(
            restarted_bot.sessions["customer_1"]["stage"],
            "contact"
        )

        self.assertEqual(
            restarted_bot.sessions["customer_1"]["idempotency_key"],
            original_key
        )

        response = restarted_bot.handle_message(
            "customer_1",
            "0700000000"
        )

        self.assertIn("pickup or delivery", response)

    def test_order_can_be_edited_before_confirmation(self):
        self.start_pickup_order()

        response = self.bot.handle_message(
            "customer_1",
            "change quantity to 25"
        )

        self.assertIn("Quantity: 25", response)

        self.assertEqual(
            self.bot.sessions["customer_1"]["quantity"],
            25
        )

        self.assertEqual(
            self.bot.sessions["customer_1"]["stage"],
            "review"
        )

    def test_order_can_be_cancelled(self):
        self.start_pickup_order()

        response = self.bot.handle_message(
            "customer_1",
            "cancel order"
        )

        self.assertIn("cancelled", response.lower())
        self.assertNotIn("customer_1", self.bot.sessions)

        connection = database.get_connection()

        try:
            count = connection.execute(
                "SELECT COUNT(*) FROM orders"
            ).fetchone()[0]
        finally:
            connection.close()

        self.assertEqual(count, 0)

    def test_session_cancellation_survives_database_cleanup(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )

        self.bot.handle_message("customer_1", "cancel")

        restarted_bot = OrderConversation(self.order_manager)

        self.assertNotIn("customer_1", restarted_bot.sessions)


if __name__ == "__main__":
    unittest.main()
