
# PROJECT 01: GMD MIXED FARM AI CUSTOMER ASSISTANT
# MILESTONE 1: GMD BUSINESS KNOWLEDGE BASE

COMPANY_NAME = "GMD Mixed Farm"

BUSINESS_PROFILE = {
    "name": COMPANY_NAME,
    "location": "Gayaza Village, Luwero District, Uganda",
    "contact": "0784071466",
    "businesses": [
        "Coffee farming",
        "Broiler poultry",
        "Piggery",
        "Yoghurt production"
    ]
}

KNOWLEDGE_BASE = {

    "greeting": {
        "keywords": ["hello", "hi", "hey", "good morning", "good afternoon"],
        "response": (
            "Hello! Welcome to GMD Mixed Farm. "
            "How can we help you today? "
            "You can enquire about our coffee, broiler chickens, "
            "pigs and yoghurt."
        )
    },

    "about": {
        "keywords": ["about", "farm", "business", "who are you"],
        "response": (
            "GMD Mixed Farm is an agricultural business located "
            "in Gayaza Village, Luwero District, Uganda. "
            "We deal in coffee, broiler poultry, piggery and yoghurt production."
        )
    },

    "coffee": {
        "keywords": [
            "coffee", "robusta", "arabica", "coffee beans"
        ],
        "response": (
            "GMD Mixed Farm grows both Robusta and Arabica coffee. "
            "We sell dried, unprocessed coffee beans. "
            "Contact us for current prices and availability."
        )
    },

    "poultry": {
        "keywords": [
            "broiler", "broilers", "chicken", "chickens",
            "poultry", "live chicken", "live chickens"
        ],
        "response": (
            "GMD Mixed Farm currently sells live broiler chickens. "
            "We plan to introduce dressed and cut chicken products "
            "in the future. Contact us for current prices and availability."
        )
    },

    "piggery": {
        "keywords": [
            "pig", "pigs", "piglet", "piglets",
            "mature pigs", "pork"
        ],
        "response": (
            "Our piggery deals in piglets, mature pigs and pork. "
            "Contact us for current prices and availability."
        )
    },

    "yoghurt": {
        "keywords": [
            "yoghurt", "yogurt", "vanilla", "strawberry",
            "chocolate", "plain yoghurt"
        ],
        "response": (
            "GMD Mixed Farm manufactures and sells its own yoghurt. "
            "Available flavours include vanilla, strawberry, plain "
            "and chocolate. We offer different sizes up to 5 litres. "
            "Contact us for current prices and availability."
        )
    },

    "pricing": {
        "keywords": [
            "price", "prices", "cost", "how much", "pricing"
        ],
        "response": (
            "GMD Mixed Farm generally uses fixed product prices, "
            "although market conditions may affect them. "
            "Please contact us on 0784071466 for the latest prices."
        )
    },

    
    "payment": {
        "keywords": [
            "payment",
            "payments",
            "pay",
            "mobile money",
            "mtn",
            "airtel money",
            "bank transfer",
            "bank transfers",
            "cash"
        ],
        "response": (
            "GMD Mixed Farm accepts MTN Mobile Money, "
            "Airtel Money and bank transfers. "
            "We do not accept cash payments. "
            "Please contact us on 0784071466 "
            "for the approved payment instructions."
        )
    },


    "location": {
        "keywords": [
            "location", "address", "where", "directions"
        ],
        "response": (
            "GMD Mixed Farm is located in Gayaza Village, "
            "Luwero District, Uganda."
        )
    },

    "ordering": {
        "keywords": [
            "order", "ordering", "buy", "purchase", "delivery",
            "deliver", "visit", "collection"
        ],
        "response": (
            "You can place enquiries and orders through our "
            "WhatsApp or phone contact, or visit the farm. "
            "Delivery can also be arranged. "
            "Contact us on 0784071466 to discuss your order."
        )
    },

    "contact": {
        "keywords": [
            "contact", "phone", "number", "whatsapp", "call"
        ],
        "response": (
            "You can reach GMD Mixed Farm by phone or WhatsApp "
            "on 0784071466."
        )
    }

}
