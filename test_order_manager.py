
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


    
    def test_order_persists_across_instances(self):
        order = self.manager.create_order(
            product="Broiler chickens",
            quantity=20,
            customer_name="John",
            customer_contact="0700000000",
            fulfilment="pickup"
        )

        # Create a completely new manager instance
        new_manager = OrderManager()

        # Retrieve the order from the database
        retrieved = new_manager.get_order(order["order_id"])

        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["order_id"], order["order_id"])
        self.assertEqual(retrieved["quantity"], 20)
        self.assertEqual(
            retrieved["status"],
            "pending_confirmation"
        )


    
    def test_update_order_status(self):
        order = self.manager.create_order(
            product="Broiler chickens",
            quantity=20,
            customer_name="John",
            customer_contact="0700000000",
            fulfilment="pickup"
        )

        result = self.manager.update_order_status(
            order["order_id"],
            "confirmed"
        )

        updated_order = self.manager.get_order(order["order_id"])

        self.assertTrue(result)
        self.assertEqual(updated_order["status"], "confirmed")

    def test_invalid_status_transition(self):
        order = self.manager.create_order(
            product="Coffee",
            quantity=10,
            customer_name="John",
            customer_contact="0700000000",
            fulfilment="pickup"
        )

        with self.assertRaises(ValueError):
            self.manager.update_order_status(
                order["order_id"],
                "completed"
            )

    def test_update_nonexistent_order(self):
        result = self.manager.update_order_status(
            "GMD-NONEXISTENT",
            "confirmed"
        )

        self.assertFalse(result)

    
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
