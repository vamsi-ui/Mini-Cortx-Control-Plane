import nats
from nats.js.api import StreamConfig
import json
import asyncio
from typing import Callable, Any

class NatsManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NatsManager, cls).__new__(cls)
            cls._instance.nc = None
            cls._instance.js = None
        return cls._instance

    async def connect(self, servers=["nats://localhost:4222"]):
        if not self.nc:
            self.nc = await nats.connect(servers=servers)
            self.js = self.nc.jetstream()
            print(f"Connected to NATS at {servers}")

    async def close(self):
        if self.nc:
            await self.nc.close()
            print("NATS connection closed")

    async def publish(self, subject: str, payload: Any):
        if not self.nc:
            raise Exception("NATS not connected")
        
        data = json.dumps(payload).encode() if not isinstance(payload, bytes) else payload
        await self.nc.publish(subject, data)
        print(f"[NATS] Published to {subject}")

    async def subscribe(self, subject: str, cb: Callable):
        if not self.nc:
            raise Exception("NATS not connected")
        
        async def wrapped_cb(msg):
            data = msg.data.decode()
            try:
                parsed = json.loads(data)
            except:
                parsed = data
            await cb(parsed, msg)

        await self.nc.subscribe(subject, cb=wrapped_cb)
        print(f"[NATS] Subscribed to {subject}")

nats_manager = NatsManager()
