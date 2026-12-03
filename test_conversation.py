
from conversation import Conversation

# Create a conversation
conversation = Conversation()

# Test 1: Empty conversation
assert conversation.get_history() == []

# Test 2: Add customer message
conversation.add_message("user", "Where is my order?")

# Test 3: Add assistant response
conversation.add_message(
    "assistant",
    "Can you provide your order number?"
)

# Test 4: Retrieve conversation history
history = conversation.get_history()

assert len(history) == 2

assert history[0]["role"] == "user"
assert history[1]["role"] == "assistant"

# Test 5: Clear conversation history
conversation.clear_history()

assert conversation.get_history() == []

print("All conversation management tests passed!")
