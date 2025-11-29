from backend.state import AgentState
from backend.nats_utils import nats_manager
import asyncio
import datetime

async def audit_agent(state: AgentState) -> AgentState:
    print("--- Audit Agent ---")
    request_id = state["request"].request_id
    
    # In a real system, we might fetch logs from a DB or NATS stream.
    # Here we just append a final log entry.
    timestamp = datetime.datetime.now().isoformat()
    log_entry = f"[{timestamp}] AuditAgent: Workflow completed successfully."
    
    state["result"].audit_trail.append(log_entry)
    state["result"].status = "COMPLETED"

    # Publish final result to NATS
    await nats_manager.publish(f"requests.completed", state["result"].model_dump())
    
    return state
