# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# DAY 1: Building our first prototype

company_name = " Emma Tech Solutions"

# Our company's knowledge base
knowledge_base = {
    "delivery": "We deliver within 2-3 business days.",
    "arrive": "We deliver within 2-3 business days.",
    "shipping": "We deliver within 2-3 business days.",
    "deliver": "We deliver within 2-3 business days.",
    "returns": "Customers can return products within 7 days.",
    "payment": "We accept cash and mobile money.",
    "contact": "You can contact our support team at support@emmatechsolutions.com.",
    "warranty": "All products come with a 1-year warranty.",
    "location": "Our office is located at plot 21 Mugavu Road, Bugolobi.",
    "products": "We offer a wide range of products including electronics, home appliances, and more."
}


# Function for answering customer questions
def get_response(question):

    question = question.lower()

    for topic, answer in knowledge_base.items():

        if topic in question:
            return answer

    return "I'm sorry, I don't have an answer to that question. Please contact our support team."


# Main application
print("================================")
print(f"Welcome to {company_name}!")
print("Customer Support Assistant")
print("Type 'exit' to end the conversation.")
print("================================")

while True:

    customer_question = input("\nHow can I help you? ")

    if customer_question.lower() == "exit":
        print("Thank you for contacting us!")
        break

    response = get_response(customer_question)

    print("\nSupport Assistant:", response)
cd "C:\Users\user\Desktop\Customer Support Agent"
python main.py