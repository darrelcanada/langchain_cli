from langchain_community.chat_models import ChatOllama
from langchain_core.language_models.chat_models import BaseChatModel
import os
from dotenv import load_dotenv

load_dotenv()

def get_llm(model_name: str = None) -> BaseChatModel:
    """
    Initializes and returns a ChatOllama instance.
    Uses 'ollama/llama3' as default if OLLAMA_MODEL environment variable is not set.
    """
    if model_name is None:
        model_name = os.getenv("OLLAMA_MODEL", "llama3:8b") # Default to llama3:8b if not specified

    print(f"Initializing LLM with model: {model_name}")
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    llm = ChatOllama(model=model_name, base_url=ollama_base_url)
    return llm

if __name__ == "__main__":
    # Example usage:
    llm = get_llm()
    print(llm.invoke("Hello, how are you?"))

    # Example with a specific model
    # llm_mistral = get_llm("mistral")
    # print(llm_mistral.invoke("Tell me a short story."))
