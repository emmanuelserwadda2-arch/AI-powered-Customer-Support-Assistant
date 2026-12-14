
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 4: Context-Aware Conversations

from knowledge_base import COMPANY_NAME
from chatbot import get_response, detect_intent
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

        # Detect intent before storing the current message
        current_intent = detect_intent(customer_question)

        if current_intent is not None:

            response = get_response(customer_question)

        else:

            # Retrieve the previous customer message
            previous_message = conversation.get_last_user_message()

            # Check the previous message's intent
            previous_intent = (
                detect_intent(previous_message)
                if previous_message else None
            )

            if previous_intent == "payment":

                response = (
                    "Your question appears to be about payment. "
                    "We currently accept cash and mobile money. "
                    "Please confirm with our support team whether "
                    "Airtel Money is supported."
                )

            else:

                response = get_response(customer_question)

        # Store both messages
        conversation.add_message("user", customer_question)
        conversation.add_message("assistant", response)

        print("\nSupport Assistant:", response)

    # Display conversation history
    print("\n========== CONVERSATION HISTORY ==========")

    for message in conversation.get_history():

        print(f"{message['role'].upper()}: {message['message']}")


if __name__ == "__main__":
    start_chatbot()


