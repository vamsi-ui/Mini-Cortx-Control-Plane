from backend.state import AgentState, ClassificationResult
from backend.nats_utils import nats_manager
from backend.llm_utils import get_completion
import asyncio
import json

async def classification_agent(state: AgentState) -> AgentState:
    print("--- Classification Agent ---")
    request = state["request"]
    
    system_prompt = """
    Analyze the customer request.
    Return a JSON object with:
    - priority: "HIGH", "MEDIUM", or "LOW"
    - category: "ACCESS_CONTROL", "BILLING", "TECHNICAL", or "GENERAL"
    
    Example: {"priority": "HIGH", "category": "ACCESS_CONTROL"}
    """
    
    response = await get_completion(system_prompt, request.payload)
    
    try:
        # Clean up potential markdown code blocks
        cleaned = response.replace("```json", "").replace("```", "").strip()
        data = json.loads(cleaned)
        priority = data.get("priority", "MEDIUM")
        category = data.get("category", "GENERAL")
    except:
        print(f"Failed to parse classification JSON: {response}")
        priority = "MEDIUM"
        category = "GENERAL"
    
    classification = ClassificationResult(
        priority=priority,
        category=category
    )

    # Update Result
    state["result"].classification = classification
    
    # Publish event
    await nats_manager.publish(f"requests.{request.request_id}.events", {
        "agent": "ClassificationAgent",
        "event": "classified",
        "details": f"Priority: {priority}, Category: {category}"
    })

    return state
