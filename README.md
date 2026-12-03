# AI-Powered Customer Support Assistant

A Python-based customer support chatbot that responds to common customer enquiries using keyword-based intent detection and a structured knowledge base. The application also maintains conversation history during each chat session.

## Project Overview

This project demonstrates how Python can be used to build a modular customer support automation system. It is being developed incrementally, with a focus on clean code, testing, and practical software development skills.

## Current Features

- **Intent detection:** Identifies customer enquiries using predefined keywords.
- **Text normalization:** Converts text to lowercase and removes punctuation to improve matching.
- **Knowledge base:** Stores company information, frequently asked questions, and predefined responses separately from the chatbot logic.
- **Automated responses:** Generates responses based on the detected customer intent.
- **Conversation management:** Records customer messages and assistant responses during a chat session.
- **Conversation history:** Displays the conversation when the session ends.
- **Unit testing:** Uses Python's `unittest` framework to test chatbot and conversation functionality.

## Project Structure

```text
Customer Support Agent/
│
├── main.py
├── chatbot.py
├── knowledge_base.py
├── conversation.py
├── test_chatbot.py
├── test_conversation.py
├── README.md
└── .gitignore
```

## Technologies Used

- Python
- Regular Expressions (`re`)
- Python Standard Library
- `unittest` for automated testing
- Git and GitHub for version control

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/emmanuelserwadda2-arch/AI-powered-Customer-Support-Assistant.git
```

### 2. Open the project folder

```bash
cd AI-powered-Customer-Support-Assistant
```

### 3. Run the chatbot

```bash
python main.py
```

### 4. Run the automated tests

```bash
python -m unittest -v
```

## Example Interaction

```text
Welcome to Emma Tech Solutions!
AI Customer Support Assistant

How can I help you? When will my package arrive?

Support Assistant: We deliver within 2-3 business days.

How can I help you? Do you accept mobile money?

Support Assistant: We accept cash and mobile money.
```

## Development Roadmap

- [x] Milestone 1: Initial chatbot implementation
- [x] Milestone 2: Modular architecture and intent detection
- [x] Milestone 3: Conversation management and chat history
- [ ] Milestone 4: Improved intent recognition and error handling
- [ ] Milestone 5: Persistent conversation storage
- [ ] Milestone 6: AI-powered responses and advanced automation
- [ ] Milestone 7: Deployment and practical application

## Current Limitations

- Intent detection relies on predefined keywords.
- Typographical errors may prevent the chatbot from recognizing an enquiry.
- The knowledge base contains predefined responses rather than dynamically generated answers.
- Conversation history is currently maintained during the active session.

## Author

**Emmanuel Serwadda**

Aspiring Python Developer | AI Automation Enthusiast | Battery Engineer

GitHub: [emmanuelserwadda2-arch](https://github.com/emmanuelserwadda2-arch)