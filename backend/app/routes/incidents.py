from fastapi import APIRouter, Depends, HTTPException, Response, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.incident import IncidentCreate, IncidentUpdate, Incident, IncidentList, AIAnalysisResult
from ..services.incident_service import IncidentService
from ..services.document_service import DocumentService
from typing import Optional
import json
import asyncio
import queue
import threading
import pandas as pd
from datetime import datetime

router = APIRouter(prefix="/api/incidents", tags=["incidents"])

def sanitize_for_json(obj):
    """Convert pandas Timestamps and other non-serializable objects to JSON-safe formats"""
    if isinstance(obj, pd.Timestamp):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {key: sanitize_for_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]
    elif hasattr(obj, 'isoformat'):  # datetime objects
        return obj.isoformat()
    else:
        return obj

@router.get("/", response_model=IncidentList)
def get_incidents(skip: int = 0, limit: int = 20, status: Optional[str] = None, priority: Optional[str] = None, db: Session = Depends(get_db)):
    """Get list of incidents with pagination and optional filtering"""
    db_incidents = IncidentService.get_incidents(db, skip=skip, limit=limit)
    total = len(db_incidents)  # In a real app, you'd want a proper count query
    
    # Convert SQLAlchemy objects to Pydantic models
    incidents = []
    for db_incident in db_incidents:
        incident_dict = {
            "id": db_incident.id,
            "incident_id": db_incident.incident_id,
            "title": db_incident.title,
            "description": db_incident.description,
            "status": db_incident.status,
            "priority": db_incident.priority,
            "assigned_team_id": db_incident.assigned_team_id,
            "assignee": db_incident.assignee,
            "affected_systems": db_incident.affected_systems,
            "impact_assessment": db_incident.impact_assessment,
            "resolution_steps": db_incident.resolution_steps,
            "created_at": db_incident.created_at.isoformat() if db_incident.created_at else None,
            "updated_at": db_incident.updated_at.isoformat() if db_incident.updated_at else None,
            "team": {
                "id": db_incident.team.id,
                "name": db_incident.team.name,
                "description": db_incident.team.description
            } if db_incident.team else None,
            "updates": [
                {
                    "id": update.id,
                    "update_text": update.update_text,
                    "user": update.user,
                    "timestamp": update.timestamp.isoformat() if update.timestamp else None
                }
                for update in db_incident.updates
            ]
        }
        incidents.append(Incident(**incident_dict))
    
    return IncidentList(
        incidents=incidents,
        total=total,
        page=skip // limit + 1,
        per_page=limit
    )

@router.get("/{incident_id}", response_model=Incident)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    """Get incident details by ID"""
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.post("/", response_model=Incident)
def create_incident(incident: IncidentCreate, db: Session = Depends(get_db)):
    """Create a new incident"""
    return IncidentService.create_incident(db, incident)

@router.put("/{incident_id}", response_model=Incident)
def update_incident(incident_id: int, incident_update: IncidentUpdate, db: Session = Depends(get_db)):
    """Update an existing incident"""
    incident = IncidentService.update_incident(db, incident_id, incident_update)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.post("/{incident_id}/analyze", response_model=AIAnalysisResult)
def analyze_incident(incident_id: int, db: Session = Depends(get_db)):
    """Trigger AI analysis for an incident"""
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status in ["Closed"]:
        raise HTTPException(status_code=400, detail="Cannot analyze closed incidents")
    
    analysis = IncidentService.analyze_incident(incident)
    return analysis

@router.get("/{incident_id}/analyze-stream")
async def analyze_incident_stream(incident_id: int, provider: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Stream real-time progress of incident analysis"""
    # Get incident using IncidentService to match existing pattern
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status in ["Closed"]:
        raise HTTPException(status_code=400, detail="Cannot analyze closed incidents")
    
    async def generate_progress():
        from ..services.langgraph_workflow import LangGraphIncidentWorkflow
        
        progress_queue = queue.Queue()
        result_queue = queue.Queue()
        
        def progress_callback(data):
            progress_queue.put(data)
        
        def run_analysis():
            try:
                # Use the working LangGraph workflow
                workflow = LangGraphIncidentWorkflow(llm_provider=provider or "claude")
                
                # Run the workflow
                analysis_result = workflow.analyze_incident(incident.incident_id, progress_callback)
                
                # Sanitize the result for JSON serialization
                sanitized_result = sanitize_for_json(analysis_result)
                
                result_queue.put({"type": "result", "data": sanitized_result})
            except Exception as e:
                error_msg = str(e)
                if "api_key" in error_msg.lower() or "anthropic" in error_msg.lower():
                    error_msg = "Claude API key not configured. Please set ANTHROPIC_API_KEY environment variable."
                elif "openai" in error_msg.lower():
                    error_msg = "OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
                print(f"❌ Analysis failed: {error_msg}")
                result_queue.put({"type": "error", "data": error_msg})
        
        # Start analysis in background thread
        analysis_thread = threading.Thread(target=run_analysis)
        analysis_thread.start()
        
        # Stream progress updates
        while analysis_thread.is_alive() or not progress_queue.empty():
            try:
                if not progress_queue.empty():
                    progress_data = progress_queue.get_nowait()
                    yield f"data: {json.dumps(progress_data)}\n\n"
                else:
                    await asyncio.sleep(0.1)
            except:
                break
        
        # Send final result
        if not result_queue.empty():
            final_result = result_queue.get()
            yield f"data: {json.dumps(final_result)}\n\n"
    
    return StreamingResponse(
        generate_progress(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*"
        }
    )

@router.get("/{incident_id}/rca-document")
def download_rca_document(incident_id: int, db: Session = Depends(get_db)):
    """Download RCA document for a closed incident"""
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status != "Closed":
        raise HTTPException(status_code=400, detail="RCA document only available for closed incidents")
    
    pdf_content = DocumentService.generate_rca_document(incident)
    
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=RCA-{incident.incident_id}.pdf"}
    )

@router.get("/{incident_id}/postmortem-document")
def download_postmortem_document(incident_id: int, db: Session = Depends(get_db)):
    """Download Post-Mortem document for a closed incident"""
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status != "Closed":
        raise HTTPException(status_code=400, detail="Post-Mortem document only available for closed incidents")
    
    pdf_content = DocumentService.generate_postmortem_document(incident)
    
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=PostMortem-{incident.incident_id}.pdf"}
    )

@router.post("/{incident_id}/updates")
def add_incident_update(incident_id: int, update_text: str, user: str, db: Session = Depends(get_db)):
    """Add an update to an incident"""
    incident = IncidentService.get_incident(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    update = IncidentService.add_update(db, incident_id, update_text, user)
    return update