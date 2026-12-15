
import unittest

from chatbot import get_response, detect_intent


class TestGMDChatbot(unittest.TestCase):

    def test_pricing_intent(self):
        self.assertEqual(
            detect_intent("How much is a kilogram of coffee?"),
            "pricing"
        )

    def test_poultry_intent(self):
        self.assertEqual(
            detect_intent("Do you have live broilers?"),
            "poultry"
        )

    def test_ordering_intent(self):
        self.assertEqual(
            detect_intent("I want to buy five piglets"),
            "ordering"
        )

    def test_delivery_intent(self):
        self.assertEqual(
            detect_intent("Do you deliver yoghurt?"),
            "ordering"
        )

    def test_farm_visit_intent(self):
        self.assertEqual(
            detect_intent("Can I visit your farm?"),
            "location"
        )

    def test_location_intent(self):
        self.assertEqual(
            detect_intent("Where are you located?"),
            "location"
        )

    def test_unknown_question(self):
        response = get_response("Do you sell fish?")

        self.assertIn("don't have that information", response)
        self.assertIn("0784071466", response)


if __name__ == "__main__":
    unittest.main()

