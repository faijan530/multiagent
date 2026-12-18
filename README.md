
# Multi-Agent AI Development Assistant

A Python-based multi-agent application built with AutoGen.

## Agents

- Researcher: Analyzes requirements and researches solutions.
- Coder: Generates Python implementations.
- Reviewer: Evaluates code and provides feedback.

## Architecture

User -> Researcher -> Coder -> Reviewer

Reviewer -> Coder (Feedback)

## Technologies

- Python
- AutoGen
- Gemini API
- OpenAI-compatible API
- Python-dotenv

## Installation

Create a virtual environment:

    python -m venv venv

Activate on Windows Git Bash:

    source venv/Scripts/activate

Install dependencies:

    pip install -r requirements.txt

Configure environment variables in .env.

Run the application:

    python main.py

## Output

Conversation history is saved in the outputs directory.

## Security

Never commit API keys or virtual environments.
