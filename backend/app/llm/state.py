# backend/app/llm/state.py
from langgraph.graph import MessagesState
from langchain_core.messages import HumanMessage


def initial_state(user_message: str) -> MessagesState:
    return {"messages": [HumanMessage(content=user_message)]}
