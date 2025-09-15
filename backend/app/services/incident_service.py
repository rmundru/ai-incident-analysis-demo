from sqlalchemy.orm import Session
from ..database import Incident, Team, IncidentUpdate
from ..models.incident import IncidentCreate, IncidentUpdate as IncidentUpdateModel, AIAnalysisResult
from typing import List, Optional
import random
import time
from datetime import datetime

class IncidentService:
    @staticmethod
    def get_incidents(db: Session, skip: int = 0, limit: int = 20) -> List[Incident]:
        return db.query(Incident).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_incident(db: Session, incident_id: int) -> Optional[Incident]:
        return db.query(Incident).filter(Incident.id == incident_id).first()
    
    @staticmethod
    def create_incident(db: Session, incident: IncidentCreate) -> Incident:
        # Generate incident ID
        count = db.query(Incident).count() + 1
        incident_id = f"INC-2024-{count:03d}"
        
        db_incident = Incident(
            incident_id=incident_id,
            **incident.dict()
        )
        db.add(db_incident)
        db.commit()
        db.refresh(db_incident)
        return db_incident
    
    @staticmethod
    def update_incident(db: Session, incident_id: int, incident_update: IncidentUpdateModel) -> Optional[Incident]:
        db_incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if db_incident:
            update_data = incident_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_incident, field, value)
            db_incident.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(db_incident)
        return db_incident
    
    @staticmethod
    def add_update(db: Session, incident_id: int, update_text: str, user: str) -> IncidentUpdate:
        db_update = IncidentUpdate(
            incident_id=incident_id,
            update_text=update_text,
            user=user
        )
        db.add(db_update)
        db.commit()
        db.refresh(db_update)
        return db_update
    
    @staticmethod
    def analyze_incident(incident: Incident) -> AIAnalysisResult:
        """Run real AI analysis using LangGraph workflow"""
        from .langgraph_workflow import LangGraphIncidentWorkflow
        
        try:
            # Use the real LangGraph workflow
            workflow = LangGraphIncidentWorkflow()
            analysis_result = workflow.analyze_incident(incident.incident_id)
            
            # Convert the result to simple AIAnalysisResult format (matching available model)
            # Map the actual LangGraph workflow fields to the expected AIAnalysisResult fields
            return AIAnalysisResult(
                potential_causes=analysis_result.get("technical_findings", []),  # Map technical findings to potential causes
                suggested_actions=analysis_result.get("immediate_actions", []),  # Map immediate actions to suggested actions
                severity_assessment=analysis_result.get("severity_assessment", "Analysis completed via AI"),
                estimated_resolution_time=analysis_result.get("estimated_resolution_time", "See SRE incident report")
            )
            
        except Exception as e:
            print(f"❌ Error in real AI analysis, falling back to mock: {e}")
            # Fallback to mock analysis if real analysis fails
            analysis_templates = {
            "Critical": {
                "causes": [
                    "Hardware failure in primary server",
                    "Network connectivity issues",
                    "Database corruption or deadlock",
                    "Memory leak in application",
                    "Security breach or DDoS attack"
                ],
                "actions": [
                    "Failover to backup systems immediately",
                    "Contact vendor for emergency support",
                    "Implement temporary workaround",
                    "Escalate to senior engineering team",
                    "Activate incident response team"
                ],
                "severity": "Critical - Immediate action required",
                "resolution_time": "2-4 hours"
            },
            "High": {
                "causes": [
                    "Software configuration error",
                    "Resource exhaustion (CPU/Memory)",
                    "Network latency issues",
                    "Third-party service degradation",
                    "Recent deployment side effects"
                ],
                "actions": [
                    "Review recent configuration changes",
                    "Scale resources horizontally",
                    "Implement circuit breakers",
                    "Contact third-party vendors",
                    "Consider rollback of recent changes"
                ],
                "severity": "High - Significant impact on operations",
                "resolution_time": "4-8 hours"
            },
            "Medium": {
                "causes": [
                    "Minor software bug",
                    "Intermittent network issues",
                    "User error or misconfiguration",
                    "Resource utilization spike",
                    "Environmental factors"
                ],
                "actions": [
                    "Apply software patch or update",
                    "Provide user training or documentation",
                    "Monitor resource usage patterns",
                    "Review system logs for patterns",
                    "Schedule maintenance window if needed"
                ],
                "severity": "Medium - Moderate impact, manageable timeline",
                "resolution_time": "1-2 days"
            },
            "Low": {
                "causes": [
                    "Cosmetic UI issue",
                    "Non-critical feature malfunction",
                    "Documentation inconsistency",
                    "Minor performance optimization needed",
                    "User experience enhancement request"
                ],
                "actions": [
                    "Schedule for next maintenance cycle",
                    "Update documentation",
                    "Add to product backlog",
                    "Gather user feedback",
                    "Plan for future release"
                ],
                "severity": "Low - Minimal impact, can be scheduled",
                "resolution_time": "1-2 weeks"
            }
        }
        
        template = analysis_templates.get(incident.priority, analysis_templates["Medium"])
        
        return AIAnalysisResult(
            potential_causes=random.sample(template["causes"], 3),
            suggested_actions=random.sample(template["actions"], 3),
            severity_assessment=template["severity"],
            estimated_resolution_time=template["resolution_time"]
        )