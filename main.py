
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 2: Main Application

from knowledge_base import COMPANY_NAME
from chatbot import get_response


def start_chatbot():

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

        response = get_response(customer_question)

        print("\nSupport Assistant:", response)


if __name__ == "__main__":
    start_chatbot()
