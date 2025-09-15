import csv
import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from .llm_service import LLMService
from .langgraph_workflow import LangGraphIncidentWorkflow
from ..config import config, LLMProvider

class AgenticWorkflowService:
    """
    Orchestrates the incident analysis workflow by gathering data from multiple sources
    and coordinating with the LLM service for analysis and document generation.
    """
    
    def __init__(self, use_langgraph: bool = True, llm_provider: Optional[LLMProvider] = None):
        """
        Initialize the AgenticWorkflowService
        
        Args:
            use_langgraph: Whether to use LangGraph workflow (default) or traditional workflow
            llm_provider: LLM provider to use (ollama, claude)
        """
        self.data_dir = "/Users/raghum/Desktop/ai-projects/ai-incident-analyzer/backend/data"
        self.use_langgraph = use_langgraph
        self.llm_provider = llm_provider or config.llm.provider
        
        if use_langgraph:
            try:
                self.langgraph_workflow = LangGraphIncidentWorkflow(llm_provider=self.llm_provider)
                print(f"✅ LangGraph workflow initialized with {self.llm_provider}")
            except Exception as e:
                print(f"❌ Failed to initialize LangGraph workflow: {e}")
                print("🔄 Falling back to traditional LLM service")
                self.use_langgraph = False
                self.llm_service = LLMService()
        else:
            self.llm_service = LLMService()
            print(f"✅ Traditional workflow initialized")
        
    def gather_incident_details(self, incident_id: str) -> Dict[str, Any]:
        """Step 1: Read incident metadata from CSV"""
        try:
            df = pd.read_csv(f"{self.data_dir}/incident_details.csv")
            incident_row = df[df['incident_id'] == incident_id]
            
            if incident_row.empty:
                # Return default data if not found in CSV
                return {
                    "incident_id": incident_id,
                    "timestamp": datetime.now().isoformat(),
                    "impacted_services": "Unknown",
                    "severity": "Medium",
                    "affected_users": 0,
                    "revenue_impact": 0,
                    "description": "Incident details not found in historical data",
                    "initial_symptoms": "Unknown",
                    "discovery_method": "Manual",
                    "escalation_path": "Standard"
                }
            
            return incident_row.iloc[0].to_dict()
        except Exception as e:
            print(f"Error reading incident details: {e}")
            return {}
    
    def query_logs(self, incident_id: str, time_window_hours: int = 2) -> List[Dict[str, Any]]:
        """Step 2a: Query relevant logs from CSV"""
        try:
            df = pd.read_csv(f"{self.data_dir}/logs.csv")
            
            # Filter logs related to the incident
            relevant_logs = df[df['incident_id'] == incident_id]
            
            # If no direct correlation, look for logs around the incident time
            if relevant_logs.empty:
                incident_details = self.gather_incident_details(incident_id)
                if incident_details.get('timestamp'):
                    incident_time = pd.to_datetime(incident_details['timestamp'])
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    
                    # Get logs within time window
                    start_time = incident_time - timedelta(hours=time_window_hours)
                    end_time = incident_time + timedelta(hours=time_window_hours//2)
                    
                    relevant_logs = df[
                        (df['timestamp'] >= start_time) & 
                        (df['timestamp'] <= end_time)
                    ].head(20)  # Limit to prevent overwhelming the LLM
            
            return relevant_logs.to_dict('records')
        except Exception as e:
            print(f"Error querying logs: {e}")
            return []
    
    def query_change_records(self, incident_id: str) -> List[Dict[str, Any]]:
        """Step 2b: Query change control records from CSV"""
        try:
            df = pd.read_csv(f"{self.data_dir}/change_control.csv")
            
            # First, look for direct correlations
            relevant_changes = df[df['incident_correlation'] == incident_id]
            
            # If no direct correlation, look for recent changes to affected services
            if relevant_changes.empty:
                incident_details = self.gather_incident_details(incident_id)
                affected_services = incident_details.get('impacted_services', '').split(',')
                
                # Look for changes in the past 7 days to any affected service
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                recent_date = datetime.now() - timedelta(days=7)
                
                for service in affected_services:
                    service_changes = df[
                        (df['service'].str.contains(service.strip(), case=False, na=False)) &
                        (df['timestamp'] >= recent_date)
                    ]
                    relevant_changes = pd.concat([relevant_changes, service_changes])
            
            return relevant_changes.drop_duplicates().to_dict('records')
        except Exception as e:
            print(f"Error querying change records: {e}")
            return []
    
    def query_metrics(self, incident_id: str) -> List[Dict[str, Any]]:
        """Step 2c: Query relevant metrics from CSV"""
        try:
            df = pd.read_csv(f"{self.data_dir}/metrics.csv")
            
            # Filter metrics related to the incident
            relevant_metrics = df[df['incident_id'] == incident_id]
            
            # Group by service and get the most critical metrics
            if not relevant_metrics.empty:
                # Prioritize CRITICAL status metrics
                critical_metrics = relevant_metrics[relevant_metrics['status'] == 'CRITICAL']
                warning_metrics = relevant_metrics[relevant_metrics['status'] == 'WARNING']
                
                # Combine and limit results
                result_metrics = pd.concat([critical_metrics, warning_metrics]).head(15)
            else:
                result_metrics = pd.DataFrame()
            
            return result_metrics.to_dict('records')
        except Exception as e:
            print(f"Error querying metrics: {e}")
            return []
    
    def query_past_incidents(self, incident_id: str) -> List[Dict[str, Any]]:
        """Step 2d: Query similar past incidents from CSV"""
        try:
            df = pd.read_csv(f"{self.data_dir}/past_incidents.csv")
            
            # Get current incident details to find similar patterns
            current_incident = self.gather_incident_details(incident_id)
            current_services = set(current_incident.get('impacted_services', '').lower().split(','))
            
            similar_incidents = []
            
            for _, past_incident in df.iterrows():
                # Check for service overlap
                past_services = set(past_incident.get('services_affected', '').lower().split(','))
                service_overlap = len(current_services.intersection(past_services))
                
                # Check for pattern similarity
                current_description = current_incident.get('description', '').lower()
                past_root_cause = past_incident.get('root_cause', '').lower()
                
                # Simple similarity scoring
                similarity_score = service_overlap
                if any(keyword in current_description for keyword in ['connection', 'pool', 'timeout']):
                    if any(keyword in past_root_cause for keyword in ['connection', 'pool', 'timeout']):
                        similarity_score += 2
                
                if similarity_score > 0:
                    incident_dict = past_incident.to_dict()
                    incident_dict['similarity_score'] = similarity_score
                    similar_incidents.append(incident_dict)
            
            # Sort by similarity and return top 5
            similar_incidents.sort(key=lambda x: x['similarity_score'], reverse=True)
            return similar_incidents[:5]
            
        except Exception as e:
            print(f"Error querying past incidents: {e}")
            return []
    
    def analyze_incident(self, incident_id: str, progress_callback=None) -> Dict[str, Any]:
        """
        Step 3: Orchestrate the complete incident analysis workflow
        """
        print(f"Starting agentic workflow analysis for incident {incident_id}")
        
        if self.use_langgraph:
            # Use LangGraph workflow for analysis
            print("Using LangGraph workflow for analysis")
            try:
                return self.langgraph_workflow.analyze_incident(incident_id, progress_callback)
            except Exception as e:
                print(f"LangGraph workflow failed: {e}")
                print("Falling back to traditional workflow")
                # Fall back to traditional workflow
                return self._traditional_analyze_incident(incident_id)
        else:
            # Use traditional workflow
            print("Using traditional workflow for analysis")
            return self._traditional_analyze_incident(incident_id)
    
    def _traditional_analyze_incident(self, incident_id: str) -> Dict[str, Any]:
        """Traditional incident analysis workflow (fallback)"""
        print(f"Starting traditional workflow analysis for incident {incident_id}")
        
        # Step 1: Gather incident details
        incident_details = self.gather_incident_details(incident_id)
        print(f"Gathered incident details: {incident_details.get('title', 'Unknown')}")
        
        # Step 2: Query all data sources
        logs = self.query_logs(incident_id)
        changes = self.query_change_records(incident_id)
        metrics = self.query_metrics(incident_id)
        past_incidents = self.query_past_incidents(incident_id)
        
        print(f"Gathered data - Logs: {len(logs)}, Changes: {len(changes)}, Metrics: {len(metrics)}, Past Incidents: {len(past_incidents)}")
        
        # Step 3: Construct context for LLM analysis
        context = {
            "incident_details": incident_details,
            "logs": logs,
            "change_records": changes,
            "metrics": metrics,
            "similar_past_incidents": past_incidents
        }
        
        # Step 4: Generate LLM analysis
        analysis_result = self.llm_service.analyze_incident_with_context(context)
        
        # Step 5: Add metadata and supporting data
        analysis_result.update({
            "analysis_timestamp": datetime.now().isoformat(),
            "data_sources_used": {
                "logs_count": len(logs),
                "changes_count": len(changes),
                "metrics_count": len(metrics),
                "similar_incidents_count": len(past_incidents)
            },
            "supporting_context": {
                "key_logs": logs[:5],  # Top 5 most relevant logs
                "recent_changes": changes[:3],  # Most recent relevant changes
                "critical_metrics": [m for m in metrics if m.get('status') == 'CRITICAL'][:5]
            }
        })
        
        return analysis_result
    
    def generate_rca_document(self, incident_id: str, incident_data: Dict[str, Any]) -> str:
        """Generate Root Cause Analysis document using LLM"""
        # First get the analysis if not provided
        if not incident_data.get('analysis_complete') and not incident_data.get('analysis_result'):
            analysis = self.analyze_incident(incident_id)
            incident_data.update(analysis)
        
        # Use traditional LLM service for document generation (both workflows support this)
        if not hasattr(self, 'llm_service'):
            self.llm_service = LLMService()
        
        return self.llm_service.generate_rca_document(incident_data)
    
    def generate_postmortem_document(self, incident_id: str, incident_data: Dict[str, Any]) -> str:
        """Generate Post-Mortem document using LLM"""
        # First get the analysis if not provided
        if not incident_data.get('analysis_complete') and not incident_data.get('analysis_result'):
            analysis = self.analyze_incident(incident_id)
            incident_data.update(analysis)
        
        # Use traditional LLM service for document generation (both workflows support this)
        if not hasattr(self, 'llm_service'):
            self.llm_service = LLMService()
        
        return self.llm_service.generate_postmortem_document(incident_data)