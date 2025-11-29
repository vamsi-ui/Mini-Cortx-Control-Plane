import asyncio
import json
import uuid
from backend.nats_utils import NatsManager

TEST_CASES = [
    {
        "type": "support_ticket",
        "payload": "CRITICAL: The production database is unresponsive and customers are getting 500 errors."
    },
    {
        "type": "support_ticket",
        "payload": "I forgot my password and cannot access my account."
    },
    {
        "type": "billing_inquiry",
        "payload": "I believe I was charged twice for this month's subscription."
    },
    {
        "type": "feature_request",
        "payload": "It would be really nice if the dashboard had a dark mode option."
    },
    {
        "type": "general_inquiry",
        "payload": "What are your customer support operating hours?"
    }
]

async def run_test():
    manager = NatsManager()
    await manager.connect()

    print(f"--- Starting Test Suite ({len(TEST_CASES)} cases) ---\n")

    # Map request_id -> Future
    pending_requests = {}

    async def on_complete(data, msg):
        req_id = data.get("request_id")
        if req_id in pending_requests:
            future = pending_requests[req_id]
            if not future.done():
                future.set_result(data)

    await manager.subscribe("requests.completed", on_complete)

    for i, test_case in enumerate(TEST_CASES, 1):
        request_id = str(uuid.uuid4())
        payload = {
            "request_id": request_id,
            "type": test_case["type"],
            "payload": test_case["payload"]
        }

        # Create a future for this specific request
        future = asyncio.get_event_loop().create_future()
        pending_requests[request_id] = future

        print(f"[{i}/{len(TEST_CASES)}] Sending: {test_case['payload'][:50]}...")
        await manager.publish("requests.inbound", payload)

        try:
            result = await asyncio.wait_for(future, timeout=10.0)
            
            # Print Summary
            classification = result.get("classification") or {}
            enrichment = result.get("enrichment") or {}
            
            print(f"   --->PASSED")
            print(f"      Priority: {classification.get('priority', 'N/A')} | Category: {classification.get('category', 'N/A')}")
            print(f"      Sentiment: {enrichment.get('sentiment', 'N/A')}")
            print(f"      Response: {enrichment.get('suggested_response', '')[:60]}...")
            print("-" * 60)
            
        except asyncio.TimeoutError:
            print(f"   --->FAILED: TIMEOUT for {request_id}")
            print("-" * 60)

    await manager.close()

if __name__ == "__main__":
    asyncio.run(run_test())
