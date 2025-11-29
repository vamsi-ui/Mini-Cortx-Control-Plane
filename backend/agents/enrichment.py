from backend.state import AgentState, EnrichmentResult
from backend.nats_utils import nats_manager
from backend.llm_utils import get_completion
import asyncio
import json

async def enrichment_agent(state: AgentState) -> AgentState:
    print("--- Enrichment Agent ---")
    result = state["result"]
    request = state["request"]
    
    priority = result.classification.priority if result.classification else "UNKNOWN"
    category = result.classification.category if result.classification else "GENERAL"
    
    system_prompt = f"""
    You are a helpful support assistant.
    The user has a {priority} priority issue regarding {category}.
    
    1. Generate a polite, helpful response to the user.
    2. Analyze the sentiment of the original request (Positive, Neutral, Negative).
    
    Return JSON:
    {{
        "suggested_response": "...",
        "sentiment": "..."
    }}
    """
    
    response = await get_completion(system_prompt, request.payload)
    
    try:
        cleaned = response.replace("```json", "").replace("```", "").strip()
        data = json.loads(cleaned)
        suggested_response = data.get("suggested_response", "We are looking into your issue.")
        sentiment = data.get("sentiment", "Neutral")
    except:
        print(f"Failed to parse enrichment JSON: {response}")
        suggested_response = "We have received your request."
        sentiment = "Neutral"
    
    enrichment = EnrichmentResult(
        suggested_response=suggested_response,
        sentiment=sentiment
    )

    state["result"].enrichment = enrichment
    
    # Publish event
    await nats_manager.publish(f"requests.{state['request'].request_id}.events", {
        "agent": "EnrichmentAgent",
        "event": "enriched",
        "details": "Generated suggested response"
    })

    return state
