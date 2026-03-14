from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import json
import joblib
import pandas as pd
from datetime import datetime
import asyncio
from database import SessionLocal, init_db, TrafficRecord
import os

app = FastAPI(title="Real-Time Traffic Prediction System")

# Load Model
MODEL_PATH = "traffic_model.pkl"
model = None

@app.on_event("startup")
def startup_event():
    global model
    init_db()
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("Model loaded successfully.")
    else:
        print("Model not found. Please run train_model.py first.")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Real-Time Traffic Prediction API"}

@app.websocket("/ws/traffic-data")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            traffic_data = json.loads(data)
            
            # Prepare data for prediction
            # Model expects: ['hour', 'day_of_week', 'vehicle_count', 'avg_speed']
            now = datetime.now()
            features = pd.DataFrame([{
                'hour': now.hour,
                'day_of_week': now.weekday(),
                'vehicle_count': traffic_data['vehicle_count'],
                'avg_speed': traffic_data['avg_speed']
            }])
            
            prediction = -1
            if model:
                prediction = int(model.predict(features)[0])
            
            # Save to DB
            db_record = TrafficRecord(
                location_id=traffic_data.get('location_id', 'unknown'),
                vehicle_count=traffic_data['vehicle_count'],
                avg_speed=traffic_data['avg_speed'],
                congestion_level=prediction
            )
            db.add(db_record)
            db.commit()
            
            # Send back response/confirmation with prediction
            response = {
                "location_id": traffic_data.get('location_id'),
                "timestamp": str(now),
                "prediction": prediction,
                "status": "processed"
            }
            await manager.broadcast(json.dumps(response))
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"Error: {e}")
        manager.disconnect(websocket)
