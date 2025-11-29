from backend.state import AgentState
from backend.nats_utils import nats_manager
from backend.llm_utils import get_completion
import asyncio

async def router_agent(state: AgentState) -> AgentState:
    print("--- Router Agent ---")
    request = state["request"]
    
    # LLM Routing
    system_prompt = """
    You are a router for a customer support system. 
    Analyze the incoming request and decide the next step.
    Output ONLY one of the following words:
    - classification (if it's a support ticket, bug report, or complaint)
    - enrichment (if it's a general inquiry, feature request, or feedback)
    """
    
    decision = await get_completion(system_prompt, f"Type: {request.type}\nPayload: {request.payload}")
    decision = decision.strip().lower()
    
    # Fallback
    if decision not in ["classification", "enrichment"]:
        decision = "classification"

    print(f"Router decided: {decision}")

    # Publish event
    await nats_manager.publish(f"requests.{request.request_id}.events", {
        "agent": "RouterAgent",
        "event": "routed",
        "details": f"Routed to {decision}"
    })

    state["current_step"] = decision
    return state
