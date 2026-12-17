
from langgraph.graph import StateGraph, START, END
from src.agent.schema import State
from src.agent.nodes import (
    decision_node, research_node, orchestrator_node,
    writer_node, reducer_node, router, fanout,
)

graph = StateGraph(State)
graph.add_node("decision", decision_node)
graph.add_node("research", research_node)
graph.add_node("orchestrator", orchestrator_node)
graph.add_node("writer", writer_node)
graph.add_node("reducer", reducer_node)

graph.add_edge(START, "decision")
graph.add_conditional_edges("decision", router)
graph.add_edge("research", "orchestrator")
graph.add_conditional_edges("orchestrator", fanout, ["writer"])
graph.add_edge("writer", "reducer")
graph.add_edge("reducer", END)

QalamAI_app = graph.compile()

result = QalamAI_app.invoke({"topic": "Pakistan mein is hafte ki sone ki qeemat aur wajah"})
print(result["final"])