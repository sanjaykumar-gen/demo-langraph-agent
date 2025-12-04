from langgraph.graph import StateGraph, START, END, MessagesState
from .nodes import agent1_node, agent2_node, agent3_node, agent4_node, synthesizer_node

def build_graph():
    graph = StateGraph(MessagesState)

    graph.add_node("agent1", agent1_node)
    graph.add_node("agent2", agent2_node)
    graph.add_node("agent3", agent3_node)
    graph.add_node("agent4", agent4_node)
    graph.add_node("synthesizer", synthesizer_node)

    # fan-out: all agents start from START in parallel
    graph.add_edge(START, "agent1")
    graph.add_edge(START, "agent2")
    graph.add_edge(START, "agent3")
    graph.add_edge(START, "agent4")

    # fan-in: synthesizer waits for all 4
    graph.add_edge("agent1", "synthesizer")
    graph.add_edge("agent2", "synthesizer")
    graph.add_edge("agent3", "synthesizer")
    graph.add_edge("agent4", "synthesizer")

    graph.add_edge("synthesizer", END)

    return graph.compile()

chat_graph = build_graph()
