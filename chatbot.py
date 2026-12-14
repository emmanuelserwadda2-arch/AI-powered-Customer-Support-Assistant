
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
    question = normalize_text(question)

    # Give specific customer intentions priority.
    special_patterns = {
        "payment": [
             "payment",
             "mobile money",
             "mtn",
             "airtel money",
             "bank transfer",
             "cash"
        ],
         
        
        
        "pricing": [
            "how much",
            "price",
            "prices",
            "cost"
        ],
        "location": [
            "where are you located",
            "where is your farm",
            "farm address",
            "directions",
            "visit your farm",
            "visit the farm"
        ],
        "ordering": [
            "place an order",
            "i want to buy",
            "i would like to buy",
            "do you deliver",
            "delivery",
            "deliver"
        ]
    }

    for intent, phrases in special_patterns.items():
        for phrase in phrases:
            if phrase in question:
                return intent

    # Fall back to general product and business keywords.
    priority_order = [
        "contact",
        "poultry",
        "piggery",
        "yoghurt",
        "coffee",
        "about",
        "greeting"
    ]

    for intent in priority_order:
        for keyword in KNOWLEDGE_BASE[intent]["keywords"]:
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

