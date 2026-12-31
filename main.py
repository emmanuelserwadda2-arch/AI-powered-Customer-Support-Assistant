

from knowledge_base import COMPANY_NAME
from chatbot import get_response
from conversation import Conversation
from order_manager import OrderManager
from order_conversation import OrderConversation


def start_chatbot():

    # Initialise the conversation and order systems
    conversation = Conversation()
    order_manager = OrderManager()
    order_conversation = OrderConversation(order_manager)

    # Unique customer identifier for this CLI session
    customer_id = "cli_customer"

    print("=" * 45)
    print(f"Welcome to {COMPANY_NAME}!")
    print("GMD Mixed Farm AI Customer Assistant")
    print("Type 'exit' to end the conversation.")
    print("=" * 45)

    while True:

        customer_question = input("\nHow can I help you? ")

        if customer_question.lower().strip() == "exit":
            print("\nThank you for contacting GMD Mixed Farm!")
            break

        # Continue an existing order conversation
        if customer_id in order_conversation.sessions:

            response = order_conversation.handle_message(
                customer_id,
                customer_question
            )

        # Start an order when product and quantity are provided
        elif order_conversation.extract_order_request(customer_question):

            response = order_conversation.handle_message(
                customer_id,
                customer_question
            )

        # Handle ordinary customer enquiries
        else:

            response = get_response(customer_question)

        # Save conversation history
        conversation.add_message("user", customer_question)
        conversation.add_message("assistant", response)

        print("\nGMD Assistant:", response)

    print("\n========== CONVERSATION HISTORY ==========")

    for message in conversation.get_history():
        print(f"{message['role'].upper()}: {message['message']}")


if __name__ == "__main__":
    start_chatbot()
