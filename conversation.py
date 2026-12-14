
# PROJECT 01: AI CUSTOMER SUPPORT ASSISTANT
# MILESTONE 3: Conversation Management

class Conversation:

    def __init__(self):
        self.history = []

    def add_message(self, role, message):

        conversation_entry = {
            "role": role,
            "message": message
        }

        self.history.append(conversation_entry)

    def get_history(self):

        return self.history

    def clear_history(self):

        self.history = []

    def get_last_assistant_response(self):

        for message in reversed(self.history):

            if message["role"] == "assistant":
                return message["message"]

        return None

    def get_last_user_message(self):
        for message in reversed(self.history):
            if message["role"] == "user":
                 return message["message"]

        return None

