import asyncio
import websockets
import json
import random
import time

async def send_traffic_data():
    uri = "ws://localhost:8000/ws/traffic-data"
    async with websockets.connect(uri) as websocket:
        print(f"Connected to {uri}")
        locations = ["LOC_A", "LOC_B", "LOC_C"]
        
        try:
            while True:
                # Simulate data
                data = {
                    "location_id": random.choice(locations),
                    "vehicle_count": random.randint(10, 120),
                    "avg_speed": random.uniform(20.0, 90.0)
                }
                
                print(f"Sending: {data}")
                await websocket.send(json.dumps(data))
                
                # Wait for response
                response = await websocket.recv()
                print(f"Received: {response}")
                
                await asyncio.sleep(2) # Send every 2 seconds
                
        except websockets.exceptions.ConnectionClosed:
            print("Connection closed")

if __name__ == "__main__":
    try:
        asyncio.run(send_traffic_data())
    except KeyboardInterrupt:
        print("Simulator stopped.")
    except Exception as e:
        print(f"Failed to connect: {e}. Make sure the server is running.")
