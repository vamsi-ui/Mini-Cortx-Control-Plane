import asyncio
import json
from backend.nats_utils import nats_manager
from backend.graph import create_workflow
from backend.state import WorkRequest, WorkflowResult

async def process_request(data: dict):
    print(f"Processing request: {data.get('request_id')}")
    
    try:
        request = WorkRequest(**data)
        initial_state = {
            "request": request,
            "result": WorkflowResult(request_id=request.request_id, original_request=request),
            "current_step": "start"
        }
        
        app = create_workflow()
        await app.ainvoke(initial_state)
        print(f"Workflow finished for {request.request_id}")
        
    except Exception as e:
        print(f"Error processing request: {e}")
        # Publish error to dead letter queue (DLQ)
        await nats_manager.publish("requests.dlq", {"error": str(e), "payload": data})

async def main():
    # Connect to NATS
    try:
        await nats_manager.connect()
    except Exception as e:
        print(f"Failed to connect to NATS: {e}")
        print("Ensure NATS server is running (e.g. docker run -p 4222:4222 nats:latest)")
        return

    # Subscribe to inbound requests
    await nats_manager.subscribe("requests.inbound", lambda data, msg: asyncio.create_task(process_request(data)))

    print("Cortx Control Plane Backend Running...")
    print("Listening on 'requests.inbound'...")

    # Keep running
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
