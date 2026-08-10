"""
SQLAlchemy ORM models for WaterGuard database.
Defines schemas for sensor data, predictions, and alerts.
"""

from datetime import datetime

from sqlalchemy import Column, Integer, Float, String, DateTime, Text
from db import Base


class SensorData(Base):
    """
    Stores raw sensor readings from pipeline zones.
    """
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    pipe_id = Column(String(50), index=True)
    location = Column(String(100), nullable=True, comment="Area or zone identifier")
    pressure = Column(Float, comment="Pressure in bar")
    flow = Column(Float, comment="Flow in m³/h")
    demand = Column(Float, comment="Demand in m³/h")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<SensorData(pipe_id={self.pipe_id}, pressure={self.pressure}, timestamp={self.timestamp})>"


class Predictions(Base):
    """
    Complete monitoring record: sensor values + prediction results + risk context.
    """
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    pipe_id = Column(String(50), index=True)
    location = Column(String(100), nullable=True, comment="Area or zone identifier")
    pressure = Column(Float, nullable=True, comment="Sensor pressure at prediction time")
    flow = Column(Float, nullable=True, comment="Sensor flow at prediction time")
    demand = Column(Float, nullable=True, comment="Sensor demand at prediction time")
    probability = Column(Float, comment="Leak probability (0.0 to 1.0)")
    status = Column(String(20), comment="Leak or Normal")
    risk_level = Column(String(20), comment="HIGH, MEDIUM, or LOW")
    alert_message = Column(Text, nullable=True, comment="Alert message if generated")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<Predictions(pipe_id={self.pipe_id}, location={self.location}, status={self.status}, risk={self.risk_level}, ts={self.timestamp})>"


class Alerts(Base):
    """
    Stores maintenance alerts for high-risk pipe zones.
    """
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    pipe_id = Column(String(50), index=True)
    risk_level = Column(String(20), comment="HIGH, MEDIUM, or LOW")
    probability = Column(Float, comment="Risk probability")
    recommended_action = Column(Text, comment="Maintenance action to take")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    acknowledged_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Alerts(pipe_id={self.pipe_id}, risk_level={self.risk_level}, created_at={self.created_at})>"
