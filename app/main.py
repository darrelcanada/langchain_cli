import typer
import uuid
import os
from typing_extensions import Annotated
from rich.console import Console
from rich.text import Text
from rich.panel import Panel

from app.agent import get_agent_executor
from app.memory import SQLiteChatMessageHistory

app = typer.Typer(pretty_exceptions_show_locals=False)
console = Console()

CURRENT_SESSION_ID_FILE = ".current_session_id"

def get_current_session_id() -> str:
    if os.path.exists(CURRENT_SESSION_ID_FILE):
        with open(CURRENT_SESSION_ID_FILE, "r") as f:
            return f.read().strip()
    return create_new_session_id()

def create_new_session_id() -> str:
    new_session_id = str(uuid.uuid4())
    with open(CURRENT_SESSION_ID_FILE, "w") as f:
        f.write(new_session_id)
    return new_session_id

@app.command()
def chat(
    model: Annotated[
        str,
        typer.Option(help="Specify the Ollama model to use (e.g., llama3)."),
    ] = None,
):
    """
    Start an interactive chat session with the AI.
    """
    console.print(Panel("[bold green]LangChain CLI Chat[/bold green]", expand=False))
    console.print("Type 'exit' or 'quit' to end the chat.")
    console.print("Type '/new' to start a new chat session.")
    console.print("Type '/sessions' to list all past sessions.")
    console.print("Type '/load <session_id>' to load a past session.")
    console.print("\n")

    session_id = get_current_session_id()
    console.print(f"Current Session ID: [bold blue]{session_id}[/bold blue]\n")
    agent_executor = get_agent_executor(session_id, model_name=model)

    # Load initial chat history for the current session
    history = SQLiteChatMessageHistory(session_id).messages
    if history:
        console.print("[bold yellow]Resuming chat history:[/bold yellow]")
        for msg in history:
            if msg.type == "human":
                console.print(f"[bold blue]You:[/bold blue] {msg.content}")
            elif msg.type == "ai":
                console.print(f"[bold green]AI:[/bold green] {msg.content}")
        console.print("-" * 20)
    else:
        console.print("[italic dim]No previous messages in this session.[/italic dim]")


    while True:
        try:
            user_input = console.input("[bold blue]You:[/bold blue] ")
            if user_input.lower() in ["exit", "quit"]:
                break
            elif user_input.lower() == "/new":
                session_id = create_new_session_id()
                agent_executor = get_agent_executor(session_id, model_name=model)
                console.print(f"\n[bold green]Started new chat session.[/bold green]")
                console.print(f"Current Session ID: [bold blue]{session_id}[/bold blue]\n")
                continue
            elif user_input.lower() == "/sessions":
                sessions = SQLiteChatMessageHistory.get_all_session_ids()
                if sessions:
                    console.print("\n[bold yellow]Available Sessions:[/bold yellow]")
                    for sid in sessions:
                        console.print(f"- {sid}")
                else:
                    console.print("[italic dim]No past sessions found.[/italic dim]")
                console.print("\n")
                continue
            elif user_input.lower().startswith("/load "):
                parts = user_input.split(" ", 1)
                if len(parts) == 2:
                    new_session_id_to_load = parts[1].strip()
                    sessions = SQLiteChatMessageHistory.get_all_session_ids()
                    if new_session_id_to_load in sessions:
                        session_id = new_session_id_to_load
                        with open(CURRENT_SESSION_ID_FILE, "w") as f:
                            f.write(session_id)
                        agent_executor = get_agent_executor(session_id, model_name=model)
                        console.print(f"\n[bold green]Loaded session:[/bold green] [bold blue]{session_id}[/bold blue]\n")
                        # Display history of the loaded session
                        history = SQLiteChatMessageHistory(session_id).messages
                        if history:
                            console.print("[bold yellow]Resuming chat history:[/bold yellow]")
                            for msg in history:
                                if msg.type == "human":
                                    console.print(f"[bold blue]You:[/bold blue] {msg.content}")
                                elif msg.type == "ai":
                                    console.print(f"[bold green]AI:[/bold green] {msg.content}")
                            console.print("-" * 20)
                        else:
                            console.print("[italic dim]No previous messages in this session.[/italic dim]")
                    else:
                        console.print(f"[bold red]Error:[/bold red] Session ID '{new_session_id_to_load}' not found.\n")
                else:
                    console.print("[bold red]Usage:[/bold red] /load <session_id>\n")
                continue

            console.print("[bold green]AI:[/bold green] ", end="")
            full_response = ""
            for s in agent_executor.stream({"input": user_input}, config={"configurable": {"session_id": session_id}}):
                if "output" in s:
                    console.print(s["output"], end="")
                    full_response += s["output"]
            console.print("\n")
            if not full_response.strip():
                console.print("[bold red]AI:[/bold red] [italic dim]The LLM did not provide a response. This might indicate an issue with the Ollama server or the model.[/italic dim]")

        except KeyboardInterrupt:
            console.print("\n[bold red]Chat interrupted. Exiting.[/bold red]")
            break
        except Exception as e:
            console.print(f"[bold red]An error occurred:[/bold red] {e}")

@app.command()
def sessions():
    """
    List all available chat session IDs.
    """
    all_sessions = SQLiteChatMessageHistory.get_all_session_ids()
    if all_sessions:
        console.print("[bold yellow]Available Chat Sessions:[/bold yellow]")
        for session_id in all_sessions:
            console.print(f"- {session_id}")
    else:
        console.print("[italic dim]No chat sessions found.[/italic dim]")

@app.command()
def clear_session(
    session_id: Annotated[
        str,
        typer.Argument(help="The ID of the session to clear."),
    ]
):
    """
    Clear all messages for a specific chat session.
    """
    history = SQLiteChatMessageHistory(session_id)
    history.clear()
    console.print(f"[bold green]Cleared session:[/bold green] [bold blue]{session_id}[/bold blue]")

@app.command()
def delete_all_data():
    """
    Deletes the chat.db file and all chat history.
    """
    db_path = os.path.join(os.getcwd(), "data", "chat.db")
    if os.path.exists(db_path):
        os.remove(db_path)
        console.print(f"[bold green]Deleted {db_path}[/bold green]")
    else:
        console.print(f"[bold yellow]No chat.db found at {db_path}.[/bold yellow]")
    
    # Also delete the current session ID file
    if os.path.exists(CURRENT_SESSION_ID_FILE):
        os.remove(CURRENT_SESSION_ID_FILE)
        console.print(f"[bold green]Deleted {CURRENT_SESSION_ID_FILE}[/bold green]")


if __name__ == "__main__":
    app()