from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Using SQLite for simplicity in this demo, but easy to switch to PostgreSQL
SQLALCHEMY_DATABASE_URL = "sqlite:///./traffic.db"
# SQLALCHEMY_DATABASE_URL = "postgresql://user:password@postgresserver/db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class TrafficRecord(Base):
    __tablename__ = "traffic_records"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    location_id = Column(String, index=True)
    vehicle_count = Column(Integer)
    avg_speed = Column(Float)
    congestion_level = Column(Integer) # Predicted level
    
def init_db():
    Base.metadata.create_all(bind=engine)
