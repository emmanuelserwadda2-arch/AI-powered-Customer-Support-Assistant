
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 3: Conversation Integration

from knowledge_base import COMPANY_NAME
from chatbot import get_response
from conversation import Conversation


def start_chatbot():

    # Create a new conversation
    conversation = Conversation()

    print("=" * 45)
    print(f"Welcome to {COMPANY_NAME}!")
    print("AI Customer Support Assistant")
    print("Type 'exit' to end the conversation.")
    print("=" * 45)

    while True:

        customer_question = input("\nHow can I help you? ")

        if customer_question.lower().strip() == "exit":
            print("\nThank you for contacting us!")
            break

        # Store customer message
        conversation.add_message("user", customer_question)

        # Generate assistant response
        response = get_response(customer_question)

        # Store assistant response
        conversation.add_message("assistant", response)

        print("\nSupport Assistant:", response)

    # Display conversation history
    print("\n========== CONVERSATION HISTORY ==========")

    for message in conversation.get_history():

        print(f"{message['role'].upper()}: {message['message']}")


if __name__ == "__main__":
    start_chatbot()


