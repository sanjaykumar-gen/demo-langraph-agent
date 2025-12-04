# backend/app/llm/nodes.py
import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, AIMessage

load_dotenv()

llm = AzureChatOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_version=os.environ["AZURE_OPENAI_API_VERSION"],
)

# -------- helper to build role-based nodes ----------

def make_role_agent(role_name: str, instruction: str):
    """Factory to create an agent node with a specific role."""

    def node(state):
        # Prepend a system message with this agent's role
        msgs = [SystemMessage(content=instruction)] + state["messages"]
        resp: AIMessage = llm.invoke(msgs)
        # Tag the message with the agent name so we can find it later
        resp.name = role_name
        return {"messages": [resp]}

    return node


# Define your 4 agents with different roles
agent1_node = make_role_agent(
    "agent1",
    "You are Agent 1 (Business Analyst). Focus on requirements, use-cases and high level impact.",
)

agent2_node = make_role_agent(
    "agent2",
    "You are Agent 2 (System Architect). Focus on architecture, components, and data flow.",
)

agent3_node = make_role_agent(
    "agent3",
    "You are Agent 3 (Backend Engineer). Focus on APIs, DB design, and core logic.",
)

agent4_node = make_role_agent(
    "agent4",
    "You are Agent 4 (DevOps / Reliability). Focus on deployment, scalability, and monitoring.",
)


# ---------- Synthesizer node ----------

def synthesizer_node(state):
    """
    Reads all agent messages and produces a final synthesized answer.
    """
    from langchain_core.messages import HumanMessage

    # Collect all agent outputs
    agent_msgs = [
        m for m in state["messages"]
        if isinstance(m, AIMessage) and m.name in {"agent1", "agent2", "agent3", "agent4"}
    ]

    # Build a combined prompt
    summary_text = "You are the Synthesizer. Combine the agents' answers.\n\n"
    for m in agent_msgs:
        summary_text += f"{m.name.upper()}:\n{m.content}\n\n"

    synth_prompt = [
        SystemMessage(content="Produce a concise, clear final answer using all agents' inputs."),
        HumanMessage(content=summary_text),
    ]

    final_resp: AIMessage = llm.invoke(synth_prompt)
    final_resp.name = "synthesizer"

    return {"messages": [final_resp]}
