from langgraph.graph import StateGraph, END
from backend.state import AgentState
from backend.agents.router import router_agent
from backend.agents.classification import classification_agent
from backend.agents.enrichment import enrichment_agent
from backend.agents.audit import audit_agent

def create_workflow():
    workflow = StateGraph(AgentState)
    workflow.add_node("router", router_agent)
    workflow.add_node("classification", classification_agent)
    workflow.add_node("enrichment", enrichment_agent)
    workflow.add_node("audit", audit_agent)
    workflow.set_entry_point("router")
    def route_decision(state: AgentState):
        if state["current_step"] == "classification":
            return "classification"
        return "enrichment"

    workflow.add_conditional_edges(
        "router",
        route_decision,
        {
            "classification": "classification",
            "enrichment": "enrichment"
        }
    )

    workflow.add_edge("classification", "enrichment")
    workflow.add_edge("enrichment", "audit")
    workflow.add_edge("audit", END)

    return workflow.compile()
