import asyncio
import websockets
import json
import random

async def send_traffic_data():
    uri = "ws://localhost:8000/ws/traffic-data"
    async with websockets.connect(uri) as websocket:
        print(f"Connected to {uri}")
        locations = ["LOC_TEST"]
        
        for _ in range(3): # Send 3 messages
            data = {
                "location_id": "LOC_TEST",
                "vehicle_count": random.randint(50, 100),
                "avg_speed": random.uniform(30.0, 60.0)
            }
            print(f"Sending: {data}")
            await websocket.send(json.dumps(data))
            response = await websocket.recv()
            print(f"Received: {response}")
            await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(send_traffic_data())
    except Exception as e:
        print(f"Error: {e}")
