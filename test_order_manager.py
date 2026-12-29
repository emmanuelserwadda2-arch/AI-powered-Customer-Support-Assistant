
import unittest

from order_manager import OrderManager


class TestOrderManager(unittest.TestCase):

    def setUp(self):
        self.manager = OrderManager()

    def test_create_order(self):
        order = self.manager.create_order(
            product="Broiler chickens",
            quantity=20,
            customer_name="John",
            customer_contact="0700000000",
            fulfilment="pickup"
        )

        self.assertEqual(order["product"], "Broiler chickens")
        self.assertEqual(order["quantity"], 20)
        self.assertEqual(order["status"], "pending_confirmation")

    def test_delivery_requires_location(self):
        with self.assertRaises(ValueError):
            self.manager.create_order(
                product="Yoghurt",
                quantity=5,
                customer_name="John",
                customer_contact="0700000000",
                fulfilment="delivery"
            )

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            self.manager.create_order(
                product="Piglets",
                quantity=0,
                customer_name="John",
                customer_contact="0700000000",
                fulfilment="pickup"
            )

    def test_retrieve_order(self):
        order = self.manager.create_order(
            product="Coffee",
            quantity=10,
            customer_name="John",
            customer_contact="0700000000",
            fulfilment="pickup"
        )

        retrieved = self.manager.get_order(order["order_id"])

        self.assertEqual(retrieved, order)


if __name__ == "__main__":
    unittest.main()
