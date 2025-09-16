from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json
import asyncio
from .config import config, LLMProvider
from .services.llm_factory import llm_factory
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

# Database setup
DATABASE_URL = "sqlite:///./incidents.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    description = Column(Text)
    incidents = relationship("Incident", back_populates="team")

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(String(20), unique=True, index=True)
    title = Column(String(200), index=True)
    description = Column(Text)
    status = Column(String(20), default="Open", index=True)
    priority = Column(String(20), default="Medium", index=True)
    assigned_team_id = Column(Integer, ForeignKey("teams.id"))
    assignee = Column(String(100))
    affected_systems = Column(Text)
    impact_assessment = Column(Text)
    resolution_steps = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    team = relationship("Team", back_populates="incidents")

class IncidentUpdate(Base):
    __tablename__ = "incident_updates"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"))
    update_text = Column(Text)
    user = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)

class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), unique=True)
    analysis_data = Column(Text)  # JSON string of analysis results
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Pydantic Models
class TeamResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    class Config:
        from_attributes = True

class IncidentUpdateResponse(BaseModel):
    id: int
    update_text: str
    user: str
    timestamp: datetime
    class Config:
        from_attributes = True

class IncidentResponse(BaseModel):
    id: int
    incident_id: str
    title: str
    description: str
    status: str
    priority: str
    assigned_team_id: Optional[int] = None
    assignee: Optional[str] = None
    affected_systems: Optional[str] = None
    impact_assessment: Optional[str] = None
    resolution_steps: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    team: Optional[TeamResponse] = None
    class Config:
        from_attributes = True

class IncidentList(BaseModel):
    incidents: List[IncidentResponse]
    total: int
    page: int
    per_page: int

class EvidenceSummary(BaseModel):
    log_analysis: str
    change_correlation: str
    metric_analysis: str
    historical_pattern: str

class ConfidenceAssessment(BaseModel):
    level: str
    reasoning: str

class AIAnalysisResult(BaseModel):
    root_cause_hypothesis: str
    evidence_summary: EvidenceSummary
    technical_findings: List[str]
    immediate_actions: List[str]
    preventive_measures: List[str]
    confidence_assessment: ConfidenceAssessment
    estimated_resolution_time: str
    
    # New SRE report format
    sre_incident_report: Optional[str] = None
    
    # Legacy fields for backward compatibility
    potential_causes: Optional[List[str]] = None
    suggested_actions: Optional[List[str]] = None
    severity_assessment: Optional[str] = None

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# FastAPI app
app = FastAPI(title="Incident Management Portal", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def read_root():
    return {"message": "Incident Management Portal API", "version": "1.0.0"}

@app.get("/api/incidents/", response_model=IncidentList)
def get_incidents(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """Get list of incidents with pagination"""
    incidents = db.query(Incident).offset(skip).limit(limit).all()
    total = db.query(Incident).count()
    
    return IncidentList(
        incidents=incidents,
        total=total,
        page=skip // limit + 1,
        per_page=limit
    )

@app.get("/api/incidents/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    """Get incident details by ID"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@app.get("/api/teams/", response_model=List[TeamResponse])
def get_teams(db: Session = Depends(get_db)):
    """Get list of all teams"""
    return db.query(Team).all()

@app.get("/api/llm/providers")
def get_llm_providers():
    """Get available LLM providers and their status"""
    try:
        providers = llm_factory.get_available_providers()
        return {
            "current_provider": config.llm.provider,
            "providers": providers,
            "langsmith_enabled": config.langsmith.enabled,
            "langsmith_project": config.langsmith.project if config.langsmith.enabled else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get LLM providers: {e}")

@app.post("/api/llm/test")
def test_llm_provider(provider: LLMProvider, db: Session = Depends(get_db)):
    """Test connection to a specific LLM provider"""
    try:
        result = llm_factory.test_llm_connection(provider)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to test LLM provider: {e}")

@app.get("/api/llm/config")
def get_llm_config():
    """Get current LLM configuration (without sensitive data)"""
    return {
        "provider": config.llm.provider,
        "ollama_base_url": config.llm.ollama_base_url,
        "ollama_model": config.llm.ollama_model,
        "claude_model": config.llm.claude_model,
        "temperature": config.llm.temperature,
        "max_tokens": config.llm.max_tokens,
        "langsmith_enabled": config.langsmith.enabled,
        "langsmith_project": config.langsmith.project,
        "has_anthropic_key": bool(config.llm.anthropic_api_key),
        "has_langsmith_key": bool(config.langsmith.api_key)
    }

@app.get("/api/incidents/{incident_id}/analyze-stream")
async def analyze_incident_stream(incident_id: int, provider: Optional[LLMProvider] = Query(None), db: Session = Depends(get_db)):
    """Stream real-time progress of incident analysis"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status in ["Closed"]:
        raise HTTPException(status_code=400, detail="Cannot analyze closed incidents")
    
    async def generate_progress():
        from .services.agentic_workflow import AgenticWorkflowService
        import queue
        import threading
        
        progress_queue = queue.Queue()
        result_queue = queue.Queue()
        
        def progress_callback(data):
            progress_queue.put(data)
        
        def run_analysis():
            try:
                workflow_service = AgenticWorkflowService(llm_provider=provider)
                analysis_result = workflow_service.analyze_incident(incident.incident_id, progress_callback)
                result_queue.put({"type": "result", "data": analysis_result})
            except Exception as e:
                result_queue.put({"type": "error", "data": str(e)})
        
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
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )

@app.post("/api/incidents/{incident_id}/analyze", response_model=AIAnalysisResult)
def analyze_incident(incident_id: int, force_regenerate: bool = False, provider: Optional[LLMProvider] = Query(None), db: Session = Depends(get_db)):
    """Trigger agentic AI analysis workflow for an incident with caching and timeout handling"""
    from .services.agentic_workflow import AgenticWorkflowService
    import json
    import time
    
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status in ["Closed"]:
        raise HTTPException(status_code=400, detail="Cannot analyze closed incidents")
    
    # Check for cached analysis result (unless force regenerate)
    if not force_regenerate:
        cached_analysis = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
        if cached_analysis:
            try:
                cached_data = json.loads(cached_analysis.analysis_data)
                
                # Check if cached analysis has SRE format - if not, regenerate
                if not cached_data.get("sre_incident_report"):
                    print(f"🔄 Cached analysis missing SRE format for incident {incident_id}, regenerating...")
                    # Delete old cache and regenerate
                    db.delete(cached_analysis)
                    db.commit()
                else:
                    print(f"✅ Using cached SRE analysis for incident {incident_id}")
                    evidence_summary = cached_data.get("evidence_summary", {})
                    confidence_assessment = cached_data.get("confidence_assessment", {})
                    
                    return AIAnalysisResult(
                        root_cause_hypothesis=cached_data.get("root_cause_hypothesis", "Analysis completed"),
                        evidence_summary=EvidenceSummary(
                            log_analysis=evidence_summary.get("log_analysis", "No log analysis available"),
                            change_correlation=evidence_summary.get("change_correlation", "No change correlation analysis"),
                            metric_analysis=evidence_summary.get("metric_analysis", "No metrics analysis available"),
                            historical_pattern=evidence_summary.get("historical_pattern", "No historical pattern analysis")
                        ),
                        technical_findings=cached_data.get("technical_findings", ["Cached analysis available"]),
                        immediate_actions=cached_data.get("immediate_actions", ["Review cached analysis"]),
                        preventive_measures=cached_data.get("preventive_measures", ["Implement standard monitoring"]),
                        confidence_assessment=ConfidenceAssessment(
                            level=confidence_assessment.get("level", "Low"),
                            reasoning=confidence_assessment.get("reasoning", "Cached analysis")
                        ),
                        estimated_resolution_time=cached_data.get("estimated_resolution_time", "Time estimate not available"),
                        past_incidents=cached_data.get("past_incidents", []),
                        # New SRE report format
                        sre_incident_report=cached_data.get("sre_incident_report"),
                        # Legacy compatibility
                        potential_causes=cached_data.get("technical_findings", ["Cached analysis"]),
                        suggested_actions=cached_data.get("immediate_actions", ["Review cached analysis"]),
                        severity_assessment=cached_data.get("root_cause_hypothesis", "Cached analysis")
                    )
            except Exception as e:
                print(f"Error loading cached analysis: {e}")
                # Continue to regenerate if cache is corrupted
    
    # Generate new analysis
    workflow_service = AgenticWorkflowService(llm_provider=provider)
    
    try:
        start_time = time.time()
        print(f"🚀 Starting analysis for incident {incident_id}")
        analysis_result = workflow_service.analyze_incident(incident.incident_id)
        duration = time.time() - start_time
        print(f"✅ Analysis completed in {duration:.2f} seconds")
        
        # Cache the analysis result
        try:
            analysis_json = json.dumps(analysis_result, default=str)
            existing_cache = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
            
            if existing_cache:
                existing_cache.analysis_data = analysis_json
                existing_cache.updated_at = datetime.utcnow()
            else:
                new_cache = AnalysisResult(
                    incident_id=incident_id,
                    analysis_data=analysis_json
                )
                db.add(new_cache)
            
            db.commit()
        except Exception as cache_error:
            print(f"Error caching analysis result: {cache_error}")
            db.rollback()
        
        # Convert to API response format
        evidence_summary = analysis_result.get("evidence_summary", {})
        confidence_assessment = analysis_result.get("confidence_assessment", {})
        
        return AIAnalysisResult(
            root_cause_hypothesis=analysis_result.get("root_cause_hypothesis", "Analysis completed"),
            evidence_summary=EvidenceSummary(
                log_analysis=evidence_summary.get("log_analysis", "No log analysis available"),
                change_correlation=evidence_summary.get("change_correlation", "No change correlation analysis"),
                metric_analysis=evidence_summary.get("metric_analysis", "No metrics analysis available"),
                historical_pattern=evidence_summary.get("historical_pattern", "No historical pattern analysis")
            ),
            technical_findings=analysis_result.get("technical_findings", ["Analysis service provided no technical findings"]),
            immediate_actions=analysis_result.get("immediate_actions", ["Review incident manually"]),
            preventive_measures=analysis_result.get("preventive_measures", ["Implement standard monitoring"]),
            confidence_assessment=ConfidenceAssessment(
                level=confidence_assessment.get("level", "Low"),
                reasoning=confidence_assessment.get("reasoning", "Analysis service unavailable")
            ),
            estimated_resolution_time=analysis_result.get("estimated_resolution_time", "Time estimate not available"),
            past_incidents=analysis_result.get("past_incidents", []),
            # New SRE report format
            sre_incident_report=analysis_result.get("sre_incident_report"),
            # Legacy compatibility
            potential_causes=analysis_result.get("technical_findings", ["Manual investigation required"]),
            suggested_actions=analysis_result.get("immediate_actions", ["Review system manually"]),
            severity_assessment=analysis_result.get("root_cause_hypothesis", "Analysis completed")
        )
        
    except Exception as e:
        print(f"❌ Error in agentic analysis: {e}")
        import traceback
        print(f"❌ Traceback: {traceback.format_exc()}")
        # Fallback to basic analysis if agentic workflow fails
        return AIAnalysisResult(
            root_cause_hypothesis=f"{incident.priority} priority incident requires immediate attention",
            evidence_summary=EvidenceSummary(
                log_analysis="Analysis service temporarily unavailable",
                change_correlation="Manual review required",
                metric_analysis="System monitoring data not accessible",
                historical_pattern="Historical analysis not available"
            ),
            technical_findings=["Analysis service temporarily unavailable", "Manual investigation required"],
            immediate_actions=["Review system logs manually", "Escalate to engineering team", "Check recent deployments"],
            preventive_measures=["Implement redundant monitoring", "Establish manual analysis procedures"],
            confidence_assessment=ConfidenceAssessment(
                level="Low",
                reasoning="Analysis service unavailable, manual investigation required"
            ),
            estimated_resolution_time="Manual analysis required",
            past_incidents=[],
            # Legacy compatibility
            potential_causes=["Analysis service temporarily unavailable", "Manual investigation required"],
            suggested_actions=["Review system logs manually", "Escalate to engineering team", "Check recent deployments"],
            severity_assessment=f"{incident.priority} priority incident requires immediate attention"
        )

@app.post("/api/clear-old-analysis-cache")
def clear_old_analysis_cache(db: Session = Depends(get_db)):
    """Clear cached analyses that don't have SRE format to force regeneration"""
    import json
    try:
        cached_analyses = db.query(AnalysisResult).all()
        cleared_count = 0
        
        for cached_analysis in cached_analyses:
            try:
                cached_data = json.loads(cached_analysis.analysis_data)
                if not cached_data.get("sre_incident_report"):
                    print(f"🗑️ Clearing old cache for incident {cached_analysis.incident_id}")
                    db.delete(cached_analysis)
                    cleared_count += 1
            except Exception:
                # If we can't parse the cache, delete it
                print(f"🗑️ Clearing corrupted cache for incident {cached_analysis.incident_id}")
                db.delete(cached_analysis)
                cleared_count += 1
        
        db.commit()
        print(f"✅ Cleared {cleared_count} old cached analyses without SRE format")
        
        return {"message": f"Cleared {cleared_count} old cached analyses", "cleared_count": cleared_count}
    except Exception as e:
        print(f"❌ Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {e}")

@app.get("/api/incidents/{incident_id}/analysis", response_model=AIAnalysisResult)
def get_cached_analysis(incident_id: int, db: Session = Depends(get_db)):
    """Get cached analysis result for an incident (no LLM call)"""
    import json
    
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    # Check for cached analysis result
    cached_analysis = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
    if not cached_analysis:
        raise HTTPException(status_code=404, detail="No cached analysis found for this incident")
    
    try:
        cached_data = json.loads(cached_analysis.analysis_data)
        evidence_summary = cached_data.get("evidence_summary", {})
        confidence_assessment = cached_data.get("confidence_assessment", {})
        
        return AIAnalysisResult(
            root_cause_hypothesis=cached_data.get("root_cause_hypothesis", "Analysis completed"),
            evidence_summary=EvidenceSummary(
                log_analysis=evidence_summary.get("log_analysis", "No log analysis available"),
                change_correlation=evidence_summary.get("change_correlation", "No change correlation analysis"),
                metric_analysis=evidence_summary.get("metric_analysis", "No metrics analysis available"),
                historical_pattern=evidence_summary.get("historical_pattern", "No historical pattern analysis")
            ),
            technical_findings=cached_data.get("technical_findings", ["Cached analysis available"]),
            immediate_actions=cached_data.get("immediate_actions", ["Review cached analysis"]),
            preventive_measures=cached_data.get("preventive_measures", ["Implement standard monitoring"]),
            confidence_assessment=ConfidenceAssessment(
                level=confidence_assessment.get("level", "Medium"),
                reasoning=confidence_assessment.get("reasoning", "Cached analysis result")
            ),
            estimated_resolution_time=cached_data.get("estimated_resolution_time", "Time estimate not available"),
            past_incidents=cached_data.get("past_incidents", []),
            # New SRE report format
            sre_incident_report=cached_data.get("sre_incident_report"),
            # Legacy compatibility
            potential_causes=cached_data.get("technical_findings", ["Cached analysis"]),
            suggested_actions=cached_data.get("immediate_actions", ["Review cached analysis"]),
            severity_assessment=cached_data.get("root_cause_hypothesis", "Cached analysis")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading cached analysis: {e}")

@app.get("/api/incidents/{incident_id}/rca")
def download_rca(incident_id: int, db: Session = Depends(get_db)):
    """Generate and download Root Cause Analysis document as PDF"""
    from fastapi.responses import Response
    from .services.agentic_workflow import AgenticWorkflowService
    from .services.pdf_service import PDFDocumentService
    import json
    
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status != "Closed":
        raise HTTPException(status_code=400, detail="RCA documents can only be generated for closed incidents")
    
    try:
        # Initialize services
        workflow_service = AgenticWorkflowService()
        pdf_service = PDFDocumentService()
        
        # Prepare incident data for RCA generation
        incident_data = {
            "incident_details": {
                "incident_id": incident.incident_id,
                "title": incident.title,
                "description": incident.description,
                "status": incident.status,
                "priority": incident.priority,
                "impacted_services": incident.affected_systems or "Multiple services",
                "timestamp": incident.created_at.isoformat() if incident.created_at else "",
                "affected_users": 1000,  # Default values for demo
                "revenue_impact": 10000,
                "discovery_method": "Monitoring Alert",
                "escalation_path": "L1->L2->L3"
            }
        }
        
        # Check for cached analysis to include in RCA
        cached_analysis = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
        if cached_analysis:
            try:
                cached_data = json.loads(cached_analysis.analysis_data)
                incident_data.update(cached_data)
            except:
                pass  # If parsing fails, use default data
        
        # If no cached analysis, generate a basic one
        if not cached_analysis:
            analysis_result = workflow_service.analyze_incident(incident.incident_id)
            incident_data.update(analysis_result)
        
        # Generate RCA document as PDF
        pdf_bytes = pdf_service.generate_rca_pdf(incident_data)
        
        # Return as downloadable PDF file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=RCA-{incident.incident_id}.pdf"}
        )
        
    except Exception as e:
        print(f"Error generating RCA document: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate RCA document")

@app.get("/api/incidents/{incident_id}/postmortem")
def download_postmortem(incident_id: int, db: Session = Depends(get_db)):
    """Generate and download Post-Mortem document as PDF"""
    from fastapi.responses import Response
    from .services.agentic_workflow import AgenticWorkflowService
    from .services.pdf_service import PDFDocumentService
    import json
    
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if incident.status != "Closed":
        raise HTTPException(status_code=400, detail="Post-Mortem documents can only be generated for closed incidents")
    
    try:
        # Initialize services
        workflow_service = AgenticWorkflowService()
        pdf_service = PDFDocumentService()
        
        # Prepare incident data for Post-Mortem generation
        incident_data = {
            "incident_details": {
                "incident_id": incident.incident_id,
                "title": incident.title,
                "description": incident.description,
                "status": incident.status,
                "priority": incident.priority,
                "impacted_services": incident.affected_systems or "Multiple services",
                "timestamp": incident.created_at.isoformat() if incident.created_at else "",
                "affected_users": 1000,  # Default values for demo
                "revenue_impact": 10000,
                "discovery_method": "Monitoring Alert",
                "escalation_path": "L1->L2->L3"
            }
        }
        
        # Check for cached analysis to include in Post-Mortem
        cached_analysis = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
        if cached_analysis:
            try:
                cached_data = json.loads(cached_analysis.analysis_data)
                incident_data.update(cached_data)
            except:
                pass  # If parsing fails, use default data
        
        # If no cached analysis, generate a basic one
        if not cached_analysis:
            analysis_result = workflow_service.analyze_incident(incident.incident_id)
            incident_data.update(analysis_result)
        
        # Generate Post-Mortem document as PDF
        pdf_bytes = pdf_service.generate_postmortem_pdf(incident_data)
        
        # Return as downloadable PDF file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=PostMortem-{incident.incident_id}.pdf"}
        )
        
    except Exception as e:
        print(f"Error generating Post-Mortem document: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate Post-Mortem document")

@app.get("/api/incidents/{incident_id}/sre-analysis")
def download_sre_analysis(incident_id: int, db: Session = Depends(get_db)):
    """Generate and download SRE Analysis Report as PDF"""
    from fastapi.responses import Response
    from .services.pdf_service import PDFDocumentService
    import json
    
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    # Check for cached analysis
    cached_analysis = db.query(AnalysisResult).filter(AnalysisResult.incident_id == incident_id).first()
    if not cached_analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this incident. Please analyze the incident first.")
    
    try:
        # Initialize PDF service
        pdf_service = PDFDocumentService()
        
        # Parse cached analysis data
        cached_data = json.loads(cached_analysis.analysis_data)
        
        # Prepare incident data
        incident_data = {
            "incident_details": {
                "incident_id": incident.incident_id,
                "title": incident.title,
                "description": incident.description,
                "status": incident.status,
                "priority": incident.priority,
                "impacted_services": incident.affected_systems or "Multiple services",
                "timestamp": incident.created_at.isoformat() if incident.created_at else "",
            }
        }
        incident_data.update(cached_data)
        
        # Generate SRE Analysis document as PDF
        pdf_bytes = pdf_service.generate_sre_analysis_pdf(incident_data)
        
        # Return as downloadable PDF file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=SRE-Analysis-{incident.incident_id}.pdf"}
        )
        
    except Exception as e:
        print(f"Error generating SRE Analysis document: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate SRE Analysis document")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)