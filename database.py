"""
Database configuration and models for Smart Farm Control System
"""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_farm.db")

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()

# Database Models
class PumpingHistory(Base):
    __tablename__ = "pumping_history"
    
    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(10), nullable=False)  # "start" or "stop"
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration_minutes = Column(Float, nullable=True)  # Duration if it's a stop action
    water_level_before = Column(Integer, nullable=True)  # Water level before action
    water_level_after = Column(Integer, nullable=True)  # Water level after action
    notes = Column(Text, nullable=True)  # Additional notes
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class WateringHistory(Base):
    __tablename__ = "watering_history"
    
    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(10), nullable=False)  # "start" or "stop"
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration_minutes = Column(Float, nullable=True)  # Duration if it's a stop action
    water_level_before = Column(Integer, nullable=True)  # Water level before action
    water_level_after = Column(Integer, nullable=True)  # Water level after action
    notes = Column(Text, nullable=True)  # Additional notes
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class SystemStatus(Base):
    __tablename__ = "system_status"
    
    id = Column(Integer, primary_key=True, index=True)
    pumping_active = Column(Boolean, default=False, nullable=False)
    watering_active = Column(Boolean, default=False, nullable=False)
    float_sensor_status = Column(Boolean, default=True, nullable=False)
    water_level = Column(Integer, default=3, nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow, nullable=False)

class WateringSchedule(Base):
    __tablename__ = "watering_schedule"
    
    id = Column(Integer, primary_key=True, index=True)
    watering_time = Column(String(5), nullable=False)  # "HH:MM" format
    excluded_dates = Column(Text, nullable=True)  # JSON string of excluded dates
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

# Database dependency
def get_db() -> Generator[Session, None, None]:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database initialization
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

# Migration tracking table
class Migration(Base):
    __tablename__ = "migrations"
    
    id = Column(Integer, primary_key=True, index=True)
    migration_name = Column(String(255), unique=True, nullable=False)
    applied_at = Column(DateTime, default=datetime.utcnow, nullable=False)

# Utility functions
def get_migration_status(migration_name: str, db: Session) -> bool:
    """Check if a migration has been applied"""
    return db.query(Migration).filter(Migration.migration_name == migration_name).first() is not None

def mark_migration_applied(migration_name: str, db: Session):
    """Mark a migration as applied"""
    migration = Migration(migration_name=migration_name)
    db.add(migration)
    db.commit()

def get_current_system_status(db: Session) -> SystemStatus:
    """Get current system status or create default"""
    status = db.query(SystemStatus).first()
    if not status:
        status = SystemStatus()
        db.add(status)
        db.commit()
        db.refresh(status)
    return status

def update_system_status(
    db: Session,
    pumping_active: bool = None,
    watering_active: bool = None,
    float_sensor_status: bool = None,
    water_level: int = None
):
    """Update system status"""
    status = get_current_system_status(db)
    
    if pumping_active is not None:
        status.pumping_active = pumping_active
    if watering_active is not None:
        status.watering_active = watering_active
    if float_sensor_status is not None:
        status.float_sensor_status = float_sensor_status
    if water_level is not None:
        status.water_level = water_level
    
    status.last_updated = datetime.utcnow()
    db.commit()
    db.refresh(status)
    return status
