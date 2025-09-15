from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None

class TeamCreate(TeamBase):
    pass

class Team(TeamBase):
    id: int
    
    class Config:
        from_attributes = True

class IncidentUpdateBase(BaseModel):
    update_text: str
    user: str

class IncidentUpdateCreate(IncidentUpdateBase):
    pass

class IncidentUpdate(IncidentUpdateBase):
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True

class IncidentBase(BaseModel):
    title: str
    description: str
    status: str = "Open"
    priority: str = "Medium"
    assigned_team_id: Optional[int] = None
    assignee: Optional[str] = None
    affected_systems: Optional[str] = None
    impact_assessment: Optional[str] = None
    resolution_steps: Optional[str] = None

class IncidentCreate(IncidentBase):
    pass

class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_team_id: Optional[int] = None
    assignee: Optional[str] = None
    affected_systems: Optional[str] = None
    impact_assessment: Optional[str] = None
    resolution_steps: Optional[str] = None

class Incident(IncidentBase):
    id: int
    incident_id: str
    created_at: datetime
    updated_at: datetime
    team: Optional[Team] = None
    updates: List[IncidentUpdate] = []
    
    class Config:
        from_attributes = True

class IncidentList(BaseModel):
    incidents: List[Incident]
    total: int
    page: int
    per_page: int

class AIAnalysisResult(BaseModel):
    potential_causes: List[str]
    suggested_actions: List[str]
    severity_assessment: str
    estimated_resolution_time: str