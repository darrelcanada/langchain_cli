# LangChain CLI Tool

A local LLM-powered CLI tool built with LangChain, featuring persistent chat memory using SQLite, multi-file project structure, and easy extensibility.

## Features

-   **CLI Chat Loop**: Interactive command-line interface for conversing with the LLM.
-   **Persistent Memory**: Chat history is stored in a SQLite database, persisting across sessions.
-   **Session-based Conversation**: Start new sessions, list existing ones, and load past conversations.
-   **Streaming Responses**: LLM responses are streamed to the console for a better user experience.
-   **Configurable LLM**: Easily switch between local Ollama models.
-   **Extensible Agent**: Structured to easily add new tools and functionalities to the agent.

## Project Structure

-   `/app`: Contains the core Python application logic.
    -   `main.py`: The CLI entry point, handles the chat loop and session management.
    -   `llm.py`: Initializes the local LLM (Ollama).
    -   `memory.py`: Manages chat history storage and retrieval using SQLite.
    -   `agent.py`: Sets up the LangChain agent.
    -   `tools/`: An empty directory for future custom tools.
-   `/data`: Stores the `chat.db` SQLite database.
-   `requirements.txt`: Lists all Python dependencies.
-   `README.md`: This file.

## Setup and Installation

### Prerequisites

1.  **Python 3.9+**: Ensure you have a compatible Python version installed.
2.  **Ollama**: Install Ollama from [ollama.ai](https://ollama.ai/).
3.  **Download an LLM model**: Before running, you need to pull at least one model using Ollama. For example, to download Llama 3:
    ```bash
    ollama pull llama3
    ```

### Steps

1.  **Clone the repository** (if applicable) or navigate to the project directory.
    ```bash
    cd /path/to/langchain_cli
    ```

2.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables (optional)**:
    Create a `.env` file in the project root to specify the Ollama model if you don't want to use the default `llama3`.
    ```
    OLLAMA_MODEL=mistral
    ```

## Usage

### Start a chat session

To start an interactive chat:

```bash
python -m app.main chat```

You can specify a different Ollama model (if downloaded):

```bash
python -m app.main chat --model mistral
```

### In-chat Commands

-   `exit` or `quit`: End the current chat session.
-   `/new`: Start a new chat session, generating a new session ID.
-   `/sessions`: List all available past chat session IDs.
-   `/load <session_id>`: Load a specific past chat session by its ID.

### Other Commands

-   **List all sessions**:
    ```bash
    python -m app.main sessions
    ```

-   **Clear a specific session's history**:
    ```bash
    python -m app.main clear-session <session_id>
    ```

-   **Delete all chat data**: This will remove the `data/chat.db` file and the `.current_session_id` file.
    ```bash
    python -m app.main delete-all-data
    ```

## Extending the Agent

The `app/agent.py` and `app/tools/` directories are designed for easy extensibility. You can add new LangChain tools within the `app/tools` directory and integrate them into the agent in `app/agent.py`.
