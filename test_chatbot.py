
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 2: Automated Testing

import unittest

from chatbot import normalize_text, detect_intent, get_response


class TestChatbot(unittest.TestCase):

    def test_text_normalization(self):
        self.assertEqual(normalize_text("HELLO!!!"), "hello")

    def test_delivery_intent(self):
        self.assertEqual(
            detect_intent("When will my package arrive?"),
            "delivery"
        )

    def test_payment_intent(self):
        self.assertEqual(
            detect_intent("Do you accept mobile money?"),
            "payment"
        )

    def test_returns_intent(self):
        self.assertEqual(
            detect_intent("Can I get a refund?"),
            "returns"
        )

    def test_unknown_intent(self):
        self.assertIsNone(
            detect_intent("What is the weather today?")
        )

    def test_response_retrieval(self):
        self.assertEqual(
            get_response("Where is your office?"),
            "Our office is located at plot 21 Mugavu Road, Bugolobi."
        )


if __name__ == "__main__":
    unittest.main()

