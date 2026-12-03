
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
