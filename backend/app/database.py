from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime
import os

DATABASE_URL = "sqlite:///./incidents.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Team(Base):
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    description = Column(Text)
    
    incidents = relationship("Incident", back_populates="team")

class Incident(Base):
    __tablename__ = "incidents"
    
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(String(20), unique=True, index=True)  # INC-2024-001
    title = Column(String(200), index=True)
    description = Column(Text)
    status = Column(String(20), default="Open", index=True)  # Open, In Progress, Resolved, Closed
    priority = Column(String(20), default="Medium", index=True)  # Critical, High, Medium, Low
    assigned_team_id = Column(Integer, ForeignKey("teams.id"))
    assignee = Column(String(100))
    affected_systems = Column(Text)
    impact_assessment = Column(Text)
    resolution_steps = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    team = relationship("Team", back_populates="incidents")
    updates = relationship("IncidentUpdate", back_populates="incident")

class IncidentUpdate(Base):
    __tablename__ = "incident_updates"
    
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"))
    update_text = Column(Text)
    user = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    incident = relationship("Incident", back_populates="updates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    Base.metadata.create_all(bind=engine)