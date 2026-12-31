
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

    def test_start_order(self):
        response = self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )

        self.assertEqual(
            response,
            "Certainly! May I have your full name?"
        )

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

    def test_successful_pickup_order(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )

        self.bot.handle_message("customer_1", "John")
        self.bot.handle_message("customer_1", "0700000000")

        response = self.bot.handle_message(
            "customer_1",
            "pickup"
        )

        self.assertIn(
            "Your order request has been recorded",
            response
        )

        self.assertNotIn(
            "customer_1",
            self.bot.sessions
        )

        order_id = response.split("Order reference: ")[1].splitlines()[0]

        saved_order = self.order_manager.get_order(order_id)

        self.assertIsNotNone(saved_order)
        self.assertEqual(saved_order["product"], "Broiler chickens")
        self.assertEqual(saved_order["quantity"], 20)
        self.assertEqual(saved_order["customer_name"], "John")
        self.assertEqual(saved_order["fulfilment"], "pickup")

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

        self.assertIn(
            "Your order request has been recorded",
            response
        )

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

        response_1 = self.bot.handle_message(
            "customer_1",
            "pickup"
        )

        response_2 = self.bot.handle_message(
            "customer_2",
            "pickup"
        )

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

        self.assertNotIn(
            "customer_1",
            self.bot.sessions
        )


    
    def test_natural_language_farm_pickup(self):
        self.bot.handle_message(
            "customer_1",
            "I want 20 broiler chickens"
        )

        self.bot.handle_message("customer_1", "John")
        self.bot.handle_message("customer_1", "0700000000")

        response = self.bot.handle_message(
            "customer_1",
            "I want farm pickup"
        )

        self.assertIn("Your order request has been recorded", response)

        order_id = response.split("Order reference: ")[1].splitlines()[0]
        saved_order = self.order_manager.get_order(order_id)

        self.assertEqual(saved_order["fulfilment"], "pickup")

    def test_natural_language_pickup_preference(self):
        self.bot.handle_message(
            "customer_1",
            "I want 10 piglets"
        )

        self.bot.handle_message("customer_1", "Mary")
        self.bot.handle_message("customer_1", "0700000001")

        response = self.bot.handle_message(
            "customer_1",
            "I prefer pickup"
        )

        self.assertIn("Your order request has been recorded", response)

    def test_natural_language_delivery_preference(self):
        self.bot.handle_message(
            "customer_1",
            "I want 5 piglets"
        )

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

        self.assertEqual(
            self.bot.sessions["customer_1"]["fulfilment"],
            "delivery"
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

        self.assertEqual(
            self.bot.sessions["customer_1"]["stage"],
            "location"
        )
   

if __name__ == "__main__":
    unittest.main()
