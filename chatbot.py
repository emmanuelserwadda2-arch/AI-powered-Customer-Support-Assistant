
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 2: Chatbot Engine

import string
import re

from knowledge_base import KNOWLEDGE_BASE


def normalize_text(text):
    """Converts text to lowercase and removes punctuation."""

    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = " ".join(text.split())

    return text


def detect_intent(question):
    """Identifies the customer's intent using predefined keywords."""

    question = normalize_text(question)

    for intent, details in KNOWLEDGE_BASE.items():

        for keyword in details["keywords"]:

            keyword = normalize_text(keyword)
            pattern = rf"\b{re.escape(keyword)}\b"

            if re.search(pattern, question):
                return intent

    return None


def get_response(question):
    """Retrieves a response based on the detected intent."""

    intent = detect_intent(question)

    if intent is not None:
        return KNOWLEDGE_BASE[intent]["response"]

    return (
        "I'm sorry, I don't have an answer to that question. "
        "Please contact our support team."
    )

