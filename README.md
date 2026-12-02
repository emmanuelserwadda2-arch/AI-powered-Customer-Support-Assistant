# AI-Powered Customer Support Assistant

An AI-powered customer support system built with Python. The application receives customer enquiries, identifies their intent, retrieves relevant information from a structured knowledge base, and generates appropriate responses.

## Project Objectives

- Automate responses to common customer enquiries.
- Identify customer intent using keyword-based classification.
- Retrieve accurate information from a structured knowledge base.
- Build a modular and maintainable Python application.
- Establish automated testing for reliability.

## Current Features

- Interactive command-line chatbot.
- Text normalization (lowercase conversion and punctuation removal).
- Keyword-based intent detection.
- Structured customer support knowledge base.
- Automated unit testing using Python's `unittest` framework.

## Project Structure

```text
Customer Support Agent/
│
├── main.py
├── chatbot.py
├── knowledge_base.py
├── test_chatbot.py
├── README.md
└── .gitignore
```

## Technology Stack

- Python 3
- Git and GitHub
- Python unittest

## How to Run

1. Clone the repository.
2. Navigate into the project directory.
3. Run the application:

```bash
python main.py
```

4. Type `exit` to end the conversation.

## Running Tests

Execute:

```bash
python -m unittest -v
```

## Current Development Stage

**Milestone 2: Modular Architecture and Intent Detection**

The project currently uses a rule-based intent detection engine. Future development will introduce improved conversation management, persistent storage, API integration, and AI-powered response generation.

## Future Improvements

- More advanced intent classification.
- Conversation history and database integration.
- FastAPI backend.
- Large Language Model integration.
- Human support escalation.
- Deployment as a web-based customer support application.