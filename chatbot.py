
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



def detect_intents(question):
    question = normalize_text(question)

    detected_intents = []

    special_patterns = {
        "pricing": [
            "how much",
            "price",
            "prices",
            "cost"
        ],
        "payment": [
            "payment",
            "pay",
            "mobile money",
            "mtn",
            "airtel money",
            "bank transfer",
            "cash"
        ],
       "ordering": [
           "place an order",
           "i want to buy",
           "i would like to buy",
           "i want",
           "i need",
           "do you deliver",
           "delivery",
           "deliver",
           "delivered"
        ], 
        "location": [
            "where are you located",
            "where is your farm",
            "farm address",
            "directions",
            "visit your farm",
            "visit the farm"
        ]
    }

    # Detect special customer intentions
    for intent, phrases in special_patterns.items():
        for phrase in phrases:
            pattern = rf"\b{re.escape(phrase)}\b"

            if re.search(pattern, question):
                detected_intents.append(intent)
                break

    # Detect product and general business intentions
    product_intents = [
        "poultry",
        "piggery",
        "yoghurt",
        "coffee",
        "about",
        "greeting",
        "contact"
    ]

    for intent in product_intents:
        for keyword in KNOWLEDGE_BASE[intent]["keywords"]:
            keyword = normalize_text(keyword)
            pattern = rf"\b{re.escape(keyword)}\b"

            if re.search(pattern, question):
                detected_intents.append(intent)
                break

    # Avoid treating specific farm enquiries as general about enquiries
    if any(intent != "about" for intent in detected_intents):
        detected_intents = [
             intent for intent in detected_intents
             if intent != "about"
    ]

    # Remove duplicates while preserving order
    return list(dict.fromkeys(detected_intents))


def detect_intent(question):
    intents = detect_intents(question)

    if intents:
        return intents[0]

    return None




def get_response(question):
    intents = detect_intents(question)

    if not intents:
        return (
            "I'm sorry, I don't have that information yet. "
            "Please contact GMD Mixed Farm on 0784071466 "
            "and our team will assist you."
        )

    responses = []

    for intent in intents:
        response = KNOWLEDGE_BASE[intent]["response"]

        if response not in responses:
            responses.append(response)

    return "\n\n".join(responses)


