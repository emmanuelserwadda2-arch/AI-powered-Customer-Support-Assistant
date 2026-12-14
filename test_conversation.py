
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# TESTS: Conversation Management

from conversation import Conversation

# TEST 1: Create an empty conversation
conversation = Conversation()
assert conversation.get_history() == []

# TEST 2: Add messages to conversation
conversation.add_message("user", "Where is my order?")
conversation.add_message("assistant", "Can you provide your order number?")

history = conversation.get_history()

assert len(history) == 2
assert history[0]["role"] == "user"
assert history[1]["role"] == "assistant"

# TEST 3: Retrieve the last assistant response
last_response = conversation.get_last_assistant_response()

assert last_response == "Can you provide your order number?"

# TEST 4: Retrieve the last user message
conversation.add_message("user", "My order number is 1045.")

last_user_message = conversation.get_last_user_message()

assert last_user_message == "My order number is 1045."

# TEST 5: Clear conversation history
conversation.clear_history()

assert conversation.get_history() == []

print("All conversation management tests passed!")
