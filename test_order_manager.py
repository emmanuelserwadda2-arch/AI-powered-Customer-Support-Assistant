

import tempfile
import unittest
from pathlib import Path

import database
from database import (
    get_order_session,
    save_order_session,
    delete_order_session
)
from order_manager import OrderManager


class TestOrderManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database = database.DATABASE_NAME

        database.DATABASE_NAME = str(
            Path(self.temp_dir.name) / "test_gmd.db"
        )

        self.manager = OrderManager()

    def tearDown(self):
        database.DATABASE_NAME = self.original_database
        self.temp_dir.cleanup()

    def create_test_order(self, **overrides):
        details = {
            "product": "Broiler chickens",
            "quantity": 20,
            "customer_name": "John",
            "customer_contact": "0781234567",
            "fulfilment": "pickup"
        }

        details.update(overrides)
        return self.manager.create_order(**details)

    def test_create_order(self):
        order = self.create_test_order()

        self.assertTrue(order["order_id"].startswith("GMD-"))
        self.assertEqual(order["status"], "pending_confirmation")
        self.assertEqual(order["quantity"], 20)

    def test_delivery_requires_location(self):
        with self.assertRaises(ValueError):
            self.create_test_order(
                fulfilment="delivery"
            )

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            self.create_test_order(quantity=0)

        with self.assertRaises(ValueError):
            self.create_test_order(quantity=-5)

        with self.assertRaises(ValueError):
            self.create_test_order(quantity=2.5)

    def test_order_persists_across_instances(self):
        order = self.create_test_order()

        another_manager = OrderManager()
        retrieved = another_manager.get_order(order["order_id"])

        self.assertEqual(
            retrieved["order_id"],
            order["order_id"]
        )

    def test_update_order_status(self):
        order = self.create_test_order()

        result = self.manager.update_order_status(
            order["order_id"],
            "confirmed"
        )

        self.assertTrue(result)

        updated = self.manager.get_order(order["order_id"])

        self.assertEqual(updated["status"], "confirmed")

    def test_invalid_status_transition(self):
        order = self.create_test_order()

        with self.assertRaises(ValueError):
            self.manager.update_order_status(
                order["order_id"],
                "completed"
            )

    def test_nonexistent_order(self):
        result = self.manager.update_order_status(
            "GMD-NONEXISTENT",
            "confirmed"
        )

        self.assertFalse(result)

    def test_retrieve_order(self):
        order = self.create_test_order()
        retrieved = self.manager.get_order(order["order_id"])

        self.assertEqual(retrieved["product"], "Broiler chickens")
        self.assertEqual(retrieved["customer_name"], "John")

    def test_duplicate_submission_returns_existing_order(self):
        first = self.create_test_order(
            idempotency_key="customer-123-order-1"
        )

        second = self.create_test_order(
            idempotency_key="customer-123-order-1"
        )

        self.assertEqual(first["order_id"], second["order_id"])

    def test_idempotency_key_cannot_be_reused_for_different_order(self):
        self.create_test_order(
            idempotency_key="customer-123-order-2"
        )

        with self.assertRaises(ValueError):
            self.create_test_order(
                quantity=30,
                idempotency_key="customer-123-order-2"
            )

    def test_save_and_restore_customer_session(self):
        session = {
            "product": "Yoghurt",
            "quantity": 5,
            "stage": "contact"
        }

        save_order_session("customer-123", session)

        restored = get_order_session("customer-123")

        self.assertEqual(restored, session)

    def test_delete_customer_session(self):
        session = {"product": "Coffee", "quantity": 2}

        save_order_session("customer-456", session)
        delete_order_session("customer-456")

        self.assertIsNone(
            get_order_session("customer-456")
        )


if __name__ == "__main__":
    unittest.main()
