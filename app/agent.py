from langchain_core.runnables import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import AgentExecutor, create_react_agent
from langchain import hub
from typing import List, Union
from app.llm import get_llm
from app.memory import SQLiteChatMessageHistory

def get_agent_executor(session_id: str, model_name: str = None) -> RunnableWithMessageHistory:
    """
    Sets up a basic LangChain agent executor with chat history.
    """
    llm = get_llm(model_name)

    # For now, we'll use a simple conversational chain without tools.
    # The structure is prepared for future tool integration.
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a helpful AI assistant. Respond to the user's queries."),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
        ]
    )

    # A simple chain for now, not a full agent with tools.
    # This can be replaced with create_react_agent or similar when tools are added.
    chain = prompt | llm

    agent_executor = RunnableWithMessageHistory(
        chain,
        lambda session_id: SQLiteChatMessageHistory(session_id),
        input_messages_key="input",
        history_messages_key="chat_history",
    )
    return agent_executor

# Example of how an agent *with tools* might be structured in the future
# This part is commented out as the current request is for a basic agent without tools
# from langchain.agents import AgentExecutor, create_react_agent
# from langchain import hub
# from langchain_core.tools import tool

# @tool
# def example_tool(query: str) -> str:
#     """An example tool that echoes the query."""
#     return f"Tool received: {query}"

# def get_tool_agent_executor(session_id: str, model_name: str = None) -> RunnableWithMessageHistory:
#     llm = get_llm(model_name)
#     tools = [example_tool] # Future tools would go here

#     prompt = hub.pull("hwchase17/react")
#     agent = create_react_agent(llm, tools, prompt)
#     agent_executor_with_tools = AgentExecutor(agent=agent, tools=tools, verbose=True)

#     agent_with_chat_history = RunnableWithMessageHistory(
#         agent_executor_with_tools,
#         lambda session_id: SQLiteChatMessageHistory(session_id),
#         input_messages_key="input",
#         history_messages_key="chat_history", # This might need adjustment based on the agent type
#     )
#     return agent_with_chat_history
