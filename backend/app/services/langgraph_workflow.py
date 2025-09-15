import json
import pandas as pd
from typing import Dict, List, Any, TypedDict, Optional
from datetime import datetime, timedelta
from langgraph.graph import StateGraph, END
from langsmith import traceable
from ..config import config, LLMProvider
from .llm_factory import llm_factory
from .data_collectors import DataCollectors


class IncidentAnalysisState(TypedDict):
    """State object for the incident analysis workflow"""
    incident_id: str
    incident_details: Dict[str, Any]
    logs: List[Dict[str, Any]]
    change_records: List[Dict[str, Any]]
    metrics: List[Dict[str, Any]]
    past_incidents: List[Dict[str, Any]]
    analysis_result: Dict[str, Any]
    context_summary: str
    error_messages: List[str]
    step_status: Dict[str, str]


class LangGraphIncidentWorkflow:
    """
    LangGraph-based agentic workflow for incident analysis using multiple LLM providers.
    This workflow orchestrates data gathering and analysis steps using a state machine.
    Supports Ollama (local) and Claude (Anthropic) with LangSmith observability.
    """
    
    def __init__(self, llm_provider: Optional[LLMProvider] = None):
        self.data_dir = "/Users/raghum/Desktop/ai-projects/ai-incident-analyzer/backend/data"
        self.llm_provider = llm_provider or config.llm.provider
        
        # Initialize enhanced data collectors
        self.data_collectors = DataCollectors(self.data_dir)
        
        # Initialize LLM using factory
        try:
            self.llm = llm_factory.create_llm(self.llm_provider)
            print(f"✅ LLM initialized successfully: {self.llm_provider}")
        except Exception as e:
            print(f"❌ Warning: Could not initialize LLM ({self.llm_provider}). Error: {e}")
            self.llm = None
        
        # Create the workflow graph
        self.workflow = self._create_workflow()
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow for incident analysis"""
        
        # Define the workflow graph
        workflow = StateGraph(IncidentAnalysisState)
        
        # Add nodes for each step
        workflow.add_node("gather_incident_details", self._gather_incident_details)
        workflow.add_node("query_logs", self._query_logs)
        workflow.add_node("query_changes", self._query_changes)
        workflow.add_node("query_metrics", self._query_metrics)
        workflow.add_node("query_past_incidents", self._query_past_incidents)
        workflow.add_node("analyze_with_llm", self._analyze_with_llm)
        workflow.add_node("generate_summary", self._generate_summary)
        
        # Set entry point
        workflow.set_entry_point("gather_incident_details")
        
        # Add edges to define the flow
        workflow.add_edge("gather_incident_details", "query_logs")
        workflow.add_edge("query_logs", "query_changes")
        workflow.add_edge("query_changes", "query_metrics")
        workflow.add_edge("query_metrics", "query_past_incidents")
        workflow.add_edge("query_past_incidents", "analyze_with_llm")
        workflow.add_edge("analyze_with_llm", "generate_summary")
        workflow.add_edge("generate_summary", END)
        
        return workflow.compile()
    
    def _gather_incident_details(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 1: Gather incident details and context using enhanced data collectors"""
        incident_id = state["incident_id"]
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Gathering incident context", "message": "Extracting incident details and affected services...", "progress": 10})
        
        # Add small delay to make progress visible
        import time
        time.sleep(0.5)
        
        try:
            # Use enhanced data collector to get incident context
            incident_context = self.data_collectors.get_incident_context(incident_id)
            
            if not incident_context:
                # Fallback incident details
                incident_details = {
                    "incident_id": incident_id,
                    "timestamp": datetime.now().isoformat(),
                    "affected_services": [],
                    "severity": "Medium",
                    "description": "Incident details not found in historical data",
                    "impact_scope": 0
                }
            else:
                incident_details = incident_context
            
            state["incident_details"] = incident_details
            state["step_status"]["gather_incident_details"] = "completed"
            
            print(f"🎯 Incident context gathered: {len(incident_details.get('affected_services', []))} services affected")
            
        except Exception as e:
            error_msg = f"Error gathering incident details: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["gather_incident_details"] = "failed"
            print(error_msg)
        
        return state
    
    def _query_logs(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 2a: Query relevant logs using enhanced time-based collector"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Analyzing system logs", "message": "Correlating logs around incident timeline...", "progress": 25})
        
        import time
        time.sleep(0.3)
        
        try:
            incident_details = state["incident_details"]
            affected_services = incident_details.get("affected_services", [])
            incident_timestamp = incident_details.get("timestamp")
            
            if not incident_timestamp:
                print("⚠️ No incident timestamp available for log correlation")
                state["logs"] = []
                state["step_status"]["query_logs"] = "completed"
                return state
            
            # Use enhanced data collector with time window and service filtering
            logs = self.data_collectors.collect_logs_for_incident(
                services=affected_services,
                incident_timestamp=incident_timestamp,
                time_window_minutes=30  # 30 minutes before/after incident
            )
            
            state["logs"] = logs
            state["step_status"]["query_logs"] = "completed"
            
        except Exception as e:
            error_msg = f"Error querying logs: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["query_logs"] = "failed"
            state["logs"] = []
            print(error_msg)
        
        return state
    
    def _query_changes(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 2b: Query change control records using enhanced time-based collector"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Correlating recent changes", "message": "Analyzing deployments and configurations before incident...", "progress": 40})
        
        import time
        time.sleep(0.3)
        
        try:
            incident_details = state["incident_details"]
            affected_services = incident_details.get("affected_services", [])
            incident_timestamp = incident_details.get("timestamp")
            
            if not incident_timestamp:
                print("⚠️ No incident timestamp available for change correlation")
                state["change_records"] = []
                state["step_status"]["query_changes"] = "completed"
                return state
            
            # Use enhanced data collector with lookback time and service filtering
            changes = self.data_collectors.collect_recent_changes(
                services=affected_services,
                incident_timestamp=incident_timestamp,
                lookback_hours=48  # Look back 48 hours for relevant changes
            )
            
            state["change_records"] = changes
            state["step_status"]["query_changes"] = "completed"
            
        except Exception as e:
            error_msg = f"Error querying change records: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["query_changes"] = "failed"
            state["change_records"] = []
            print(error_msg)
        
        return state
    
    def _query_metrics(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 2c: Query relevant metrics using enhanced time-based collector"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Analyzing system metrics", "message": "Detecting anomalies and threshold breaches...", "progress": 55})
        
        import time
        time.sleep(0.3)
        
        try:
            incident_details = state["incident_details"]
            affected_services = incident_details.get("affected_services", [])
            incident_timestamp = incident_details.get("timestamp")
            
            if not incident_timestamp:
                print("⚠️ No incident timestamp available for metrics correlation")
                state["metrics"] = []
                state["step_status"]["query_metrics"] = "completed"
                return state
            
            # Use enhanced data collector with time window and anomaly detection
            metrics = self.data_collectors.collect_metrics_for_incident(
                services=affected_services,
                incident_timestamp=incident_timestamp,
                time_window_minutes=30  # 30 minutes before/after incident
            )
            
            state["metrics"] = metrics
            state["step_status"]["query_metrics"] = "completed"
            
        except Exception as e:
            error_msg = f"Error querying metrics: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["query_metrics"] = "failed"
            state["metrics"] = []
            print(error_msg)
        
        return state
    
    def _query_past_incidents(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 2d: Query similar closed incidents with resolution details"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Finding historical patterns", "message": "Searching for similar resolved incidents...", "progress": 70})
        
        import time
        time.sleep(0.4)
        
        try:
            incident_details = state["incident_details"]
            affected_services = incident_details.get("affected_services", [])
            description = incident_details.get("description", "")
            
            # Use enhanced data collector to find similar closed incidents
            past_incidents = self.data_collectors.collect_similar_past_incidents(
                services=affected_services,
                incident_description=description,
                max_results=5
            )
            
            state["past_incidents"] = past_incidents
            state["step_status"]["query_past_incidents"] = "completed"
            
        except Exception as e:
            error_msg = f"Error querying past incidents: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["query_past_incidents"] = "failed"
            state["past_incidents"] = []
            print(error_msg)
        
        return state
    
    @traceable(name="llm_analysis", project_name=config.langsmith.project if config.langsmith.enabled else None)
    def _analyze_with_llm(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 3: Analyze gathered data using LLM with observability"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Generating SRE analysis", "message": "AI performing root cause analysis and creating incident report...", "progress": 85})
        
        import time
        time.sleep(1.0)  # Longer delay for AI analysis step
        
        # Debug: Log the state data being passed to LLM
        print(f"🔍 DEBUG - State data for LLM analysis:")
        print(f"  - Incident Details: {len(str(state.get('incident_details', {})))} chars")
        print(f"  - Logs: {len(state.get('logs', []))} entries")
        print(f"  - Changes: {len(state.get('change_records', []))} records")  
        print(f"  - Metrics: {len(state.get('metrics', []))} metrics")
        print(f"  - Past Incidents: {len(state.get('past_incidents', []))} incidents")
        
        # Validate that we have meaningful data
        has_data = (
            len(state.get('logs', [])) > 0 or 
            len(state.get('change_records', [])) > 0 or 
            len(state.get('metrics', [])) > 0 or 
            len(state.get('past_incidents', [])) > 0
        )
        
        if not has_data:
            print("⚠️  WARNING: No data collected from previous steps, using fallback analysis")
            state["analysis_result"] = self._fallback_analysis_with_warning(state)
            state["step_status"]["analyze_with_llm"] = "no_data_fallback"
            return state
        
        if not self.llm:
            print("⚠️  WARNING: LLM not available, using fallback analysis")
            state["analysis_result"] = self._fallback_analysis(state)
            state["step_status"]["analyze_with_llm"] = "llm_unavailable_fallback"
            return state
        
        try:
            # Construct analysis prompt
            analysis_prompt = self._create_analysis_prompt(state)
            
            # Debug: Log prompt size and preview
            print(f"📝 Generated prompt: {len(analysis_prompt)} characters")
            print(f"📝 Prompt preview: {analysis_prompt[:500]}...")
            
            # Log analysis start metrics
            start_time = time.time()
            incident_id = state["incident_id"]
            
            # Call LLM for analysis with tracing
            response = self._invoke_llm_with_tracing(analysis_prompt, incident_id, state)
            
            print(f"🤖 LLM Response received: {len(str(response))} characters")
            print(f"🤖 Response preview: {str(response)[:200]}...")
            
            # Parse LLM response into structured format
            analysis_result = self._parse_llm_response(response, state)
            
            # Calculate and log metrics
            duration = time.time() - start_time
            self._log_analysis_metrics(incident_id, analysis_result, duration, state)
            
            state["analysis_result"] = analysis_result
            state["step_status"]["analyze_with_llm"] = "completed"
            print(f"✅ LLM analysis completed successfully in {duration:.2f}s")
            
        except Exception as e:
            error_msg = f"Error in LLM analysis: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["analyze_with_llm"] = "failed"
            # Use fallback analysis
            state["analysis_result"] = self._fallback_analysis(state)
            print(f"❌ {error_msg}")
            import traceback
            print(f"❌ Traceback: {traceback.format_exc()}")
        
        return state
    
    def _generate_summary(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Step 4: Generate final analysis summary"""
        
        if hasattr(self, 'progress_callback') and self.progress_callback:
            self.progress_callback({"step": "Finalizing report", "message": "Compiling comprehensive incident analysis...", "progress": 95})
        
        try:
            incident_details = state["incident_details"]
            analysis_result = state["analysis_result"]
            
            summary = {
                "incident_id": state["incident_id"],
                "analysis_timestamp": datetime.now().isoformat(),
                "data_sources_used": {
                    "logs_count": len(state["logs"]),
                    "changes_count": len(state["change_records"]),
                    "metrics_count": len(state["metrics"]),
                    "similar_incidents_count": len(state["past_incidents"])
                },
                "workflow_status": state["step_status"],
                "analysis_result": analysis_result,
                "supporting_context": {
                    "key_logs": state["logs"][:5],
                    "recent_changes": state["change_records"][:3],
                    "critical_metrics": [m for m in state["metrics"] if m.get('status') == 'CRITICAL'][:5]
                }
            }
            
            if state["error_messages"]:
                summary["errors"] = state["error_messages"]
            
            state["context_summary"] = json.dumps(summary, indent=2, default=self._json_serializer)
            state["step_status"]["generate_summary"] = "completed"
            
        except Exception as e:
            error_msg = f"Error generating summary: {e}"
            state["error_messages"].append(error_msg)
            state["step_status"]["generate_summary"] = "failed"
            print(error_msg)
        
        return state
    
    def _create_analysis_prompt(self, state: IncidentAnalysisState) -> str:
        """Create detailed, engineering-focused prompt for LLM analysis"""
        
        incident_details = state["incident_details"]
        logs = state["logs"]
        changes = state["change_records"]
        metrics = state["metrics"]
        past_incidents = state["past_incidents"]
        
        # Get affected services as comma-separated string
        affected_services_str = ', '.join(incident_details.get('affected_services', [])) if incident_details.get('affected_services') else 'Unknown'
        
        prompt = f"""You are a senior SRE creating a comprehensive incident report. Generate a professional incident analysis using ONLY the provided evidence data.

=== INCIDENT DATA ===
ID: {incident_details.get('incident_id', 'Unknown')}
Description: {incident_details.get('description', 'No description')}
Severity: {incident_details.get('severity', 'Unknown')}
Affected Services: {affected_services_str}
Incident Time: {incident_details.get('timestamp', 'Unknown')}
Status: {incident_details.get('status', 'Unknown')}

=== EVIDENCE COLLECTED ===
{self._format_logs_for_prompt(logs) if logs else "No relevant logs found"}

{self._format_changes_for_prompt(changes) if changes else "No recent changes found"}

{self._format_metrics_for_prompt(metrics) if metrics else "No metrics data available"}

{self._format_past_incidents_for_prompt(past_incidents) if past_incidents else "No similar past incidents found"}

Generate a professional SRE incident report in this EXACT format:

AI SRE Incident Report: Initial Triage & Analysis
INCIDENT ID: {incident_details.get('incident_id', 'Unknown')}
SEVERITY: [Assess based on evidence - Critical/High/Medium/Low]
STATUS: {incident_details.get('status', 'INVESTIGATING')}
DECLARED: {incident_details.get('timestamp', 'Unknown')}
SERVICE(S) AFFECTED: {affected_services_str}
ON-CALL ENGINEER: @incident.responder

1. Executive Summary (TL;DR)
[2-3 sentence summary of the incident impact and primary hypothesis based on evidence]

Primary Hypothesis ([High|Medium|Low] Confidence): [Root cause hypothesis based on log/metric/change correlation from evidence]

Recommended Immediate Action: [Specific action based on evidence and past incident patterns]

2. Incident Timeline (Correlated Events)
[List 4-6 key events from logs, metrics, and changes in chronological order with actual timestamps from evidence]

3. Impact Assessment
User Impact: [Based on metrics and severity from evidence]
Business Impact: [Based on affected services and severity from evidence]
Blast Radius: [Based on affected services and metrics from evidence]

4. Automated Data Analysis & Correlation

A. Metrics Analysis (The "What")
[Analyze specific metrics from evidence, reference actual threshold breaches and values]

B. Log Analysis (The "Why")
Error Pattern: [Specific log patterns from evidence]
[Reference actual log messages and timestamps from evidence]

C. Change Control Correlation
[Analyze specific changes from evidence, correlation with timing and risk levels]

D. Past Incident Correlation
[Reference similar closed incidents from evidence with their actual resolutions and duration]

5. Hypotheses (Ranked by Probability)
H1 ([High|Medium|Low] Confidence): [Primary hypothesis with evidence references]
H2 ([High|Medium|Low] Confidence): [Alternative hypothesis with evidence references]

6. Recommended Actions
Immediate Mitigation (To Restore Service)
[P1] [Specific action based on evidence and past incident resolutions]
[P2] [Verification step based on metrics to monitor]

Investigation (To Find Root Cause)
[P1] [Investigation step based on change correlation from evidence]
[P2] [Follow-up analysis based on log patterns from evidence]

CRITICAL: Base ALL analysis on the provided evidence. Reference specific timestamps, metric values, log messages, and past incident resolutions. Do NOT invent data not present in the evidence."""
        
        return prompt
    
    @traceable(
        name="incident_analysis", 
        project_name=config.langsmith.project if config.langsmith.enabled else None,
        tags=["incident-analysis", "llm-invoke"]
    )
    def _invoke_llm_with_tracing(self, prompt: str, incident_id: str, state: IncidentAnalysisState) -> str:
        """Invoke LLM with tracing and context"""
        
        print(f"🤖 Invoking {self.llm_provider} LLM for incident {incident_id}")
        
        # Handle different LLM types
        if hasattr(self.llm, 'invoke'):
            response = self.llm.invoke(prompt)
        elif hasattr(self.llm, 'predict'):
            response = self.llm.predict(prompt)
        else:
            response = str(self.llm(prompt))
        
        # Extract content from LangChain response objects
        if hasattr(response, 'content'):
            # Claude/ChatAnthropic returns AIMessage with content attribute
            response_text = response.content
        elif hasattr(response, 'text'):
            # Some LLMs return objects with text attribute
            response_text = response.text
        else:
            # Fallback to string conversion
            response_text = str(response)
        
        print(f"🔍 Response type: {type(response)}")
        print(f"🔍 Extracted text length: {len(response_text)} chars")
        
        return response_text
    
    def _log_analysis_metrics(self, incident_id: str, analysis_result: Dict, duration: float, state: IncidentAnalysisState) -> None:
        """Log analysis metrics to LangSmith"""
        
        if not config.langsmith.enabled:
            return
            
        try:
            metrics = {
                "incident_id": incident_id,
                "llm_provider": self.llm_provider,
                "analysis_duration": duration,
                "data_quality": {
                    "logs_available": len(state.get("logs", [])) > 0,
                    "changes_available": len(state.get("change_records", [])) > 0,
                    "metrics_available": len(state.get("metrics", [])) > 0,
                    "historical_data_available": len(state.get("past_incidents", [])) > 0
                },
                "analysis_completeness": {
                    "has_root_cause": bool(analysis_result.get("root_cause_hypothesis")),
                    "has_technical_findings": len(analysis_result.get("technical_findings", [])) > 0,
                    "has_immediate_actions": len(analysis_result.get("immediate_actions", [])) > 0,
                    "confidence_level": analysis_result.get("confidence_assessment", {}).get("level", "Unknown")
                },
                "token_efficiency": {
                    "prompt_estimated_tokens": len(str(analysis_result)) // 4,  # Rough estimate
                    "response_estimated_tokens": len(str(analysis_result)) // 4
                }
            }
            
            # Use LLM factory to log metrics
            llm_factory.log_analysis_metrics(incident_id, self.llm_provider, metrics)
            
        except Exception as e:
            print(f"❌ Failed to log analysis metrics: {e}")
    
    def _format_logs_for_prompt(self, logs: List[Dict]) -> str:
        """Format log entries with temporal correlation analysis"""
        if not logs:
            return "No relevant logs found"
        
        formatted = []
        error_count = 0
        warn_count = 0
        high_relevance_count = 0
        
        for log in logs[:15]:  # Show more logs for better analysis
            timestamp = log.get('timestamp', 'N/A')
            level = log.get('level', 'INFO')
            service = log.get('service', 'Unknown')
            message = log.get('message', 'No message')
            
            # Enhanced data from collectors
            time_offset = log.get('time_offset_from_incident', 0)
            temporal_relevance = log.get('temporal_relevance', 'UNKNOWN')
            
            if level in ['ERROR', 'FATAL', 'CRITICAL']:
                error_count += 1
                emoji = "🔴"
            elif level == 'WARN':
                warn_count += 1
                emoji = "🟡"
            else:
                emoji = "   "
            
            if temporal_relevance == 'HIGH':
                high_relevance_count += 1
                relevance_indicator = " [HIGH RELEVANCE]"
            elif temporal_relevance == 'MEDIUM':
                relevance_indicator = " [MEDIUM RELEVANCE]"
            else:
                relevance_indicator = ""
            
            # Format with time offset information
            offset_str = f"({time_offset:+d}s)" if time_offset != 0 else "(0s)"
            formatted.append(f"{emoji} {timestamp} {offset_str} [{level}] {service}: {message}{relevance_indicator}")
        
        summary = f"Log Summary: {error_count} errors, {warn_count} warnings, {high_relevance_count} high-relevance entries, {len(logs)} total\n"
        summary += "Time offsets show seconds relative to incident occurrence (+/- from incident time)\n"
        summary += "-" * 80 + "\n"
        
        return summary + "\n".join(formatted)
    
    def _format_changes_for_prompt(self, changes: List[Dict]) -> str:
        """Format change records with risk and temporal correlation analysis"""
        if not changes:
            return "No recent changes found"
        
        formatted = []
        high_risk_changes = 0
        high_correlation_changes = 0
        
        for change in changes[:8]:
            timestamp = change.get('timestamp', 'N/A')
            service = change.get('service', 'Unknown')
            description = change.get('description', 'No description')
            status = change.get('status', 'Unknown')
            change_type = change.get('change_type', 'Unknown')
            risk_level = change.get('risk_level', 'Unknown')
            
            # Enhanced data from collectors
            hours_before = change.get('hours_before_incident', 0)
            correlation_likelihood = change.get('correlation_likelihood', 'UNKNOWN')
            
            if risk_level == 'High':
                high_risk_changes += 1
                risk_indicator = " [HIGH RISK]"
            elif risk_level == 'Medium':
                risk_indicator = " [MEDIUM RISK]"
            else:
                risk_indicator = " [LOW RISK]"
            
            if correlation_likelihood == 'HIGH':
                high_correlation_changes += 1
                correlation_indicator = " [HIGH CORRELATION]"
            elif correlation_likelihood == 'MEDIUM':
                correlation_indicator = " [MEDIUM CORRELATION]"
            else:
                correlation_indicator = ""
            
            status_emoji = "✅" if status == "Completed" else "❌" if status == "Failed" else "🟡"
            time_info = f"(-{hours_before:.1f}h)" if hours_before > 0 else "(0h)"
            
            change_line = f"{status_emoji} {timestamp} {time_info} | {service} | {change_type} | {description}{risk_indicator}{correlation_indicator}"
            formatted.append(change_line)
        
        summary = f"Change Summary: {high_risk_changes} high-risk changes, {high_correlation_changes} high-correlation changes, {len(changes)} total\n"
        summary += "Time indicators show hours before incident occurrence\n"
        summary += "-" * 80 + "\n"
        
        return summary + "\n".join(formatted)
    
    def _format_metrics_for_prompt(self, metrics: List[Dict]) -> str:
        """Format metrics with threshold breach analysis and temporal correlation"""
        if not metrics:
            return "No relevant metrics found"
        
        formatted = []
        critical_count = 0
        warning_count = 0
        severe_breaches = 0
        
        for metric in metrics[:12]:
            service = metric.get('service', 'Unknown')
            metric_name = metric.get('metric_name', 'Unknown')
            value = metric.get('value', 'N/A')
            status = metric.get('status', 'Unknown')
            threshold = metric.get('threshold', 'N/A')
            timestamp = metric.get('timestamp', 'N/A')
            
            # Enhanced data from collectors
            time_offset = metric.get('time_offset_from_incident', 0)
            temporal_relevance = metric.get('temporal_relevance', 'UNKNOWN')
            breach_ratio = metric.get('threshold_breach_ratio', 1.0)
            severity_indicator = metric.get('severity_indicator', 'NORMAL')
            
            if status == 'CRITICAL':
                critical_count += 1
                status_emoji = "🔴"
            elif status == 'WARNING':
                warning_count += 1
                status_emoji = "🟡"
            else:
                status_emoji = "🟢"
            
            if severity_indicator == 'SEVERE':
                severe_breaches += 1
                severity_info = f" [SEVERE BREACH: {breach_ratio}x threshold]"
            elif severity_indicator == 'HIGH':
                severity_info = f" [HIGH BREACH: {breach_ratio}x threshold]"
            elif breach_ratio > 1.0:
                severity_info = f" [BREACH: {breach_ratio}x threshold]"
            else:
                severity_info = ""
            
            if temporal_relevance == 'HIGH':
                relevance_indicator = " [HIGH RELEVANCE]"
            elif temporal_relevance == 'MEDIUM':
                relevance_indicator = " [MEDIUM RELEVANCE]"
            else:
                relevance_indicator = ""
            
            # Format with time offset information
            offset_str = f"({time_offset:+d}s)" if time_offset != 0 else "(0s)"
            unit = metric.get('unit', '')
            unit_str = f" {unit}" if unit else ""
            
            metric_line = f"{status_emoji} {timestamp} {offset_str} | {service} | {metric_name}: {value}{unit_str} (threshold: {threshold}{unit_str}){severity_info}{relevance_indicator}"
            formatted.append(metric_line)
        
        summary = f"Metrics Summary: {critical_count} critical, {warning_count} warnings, {severe_breaches} severe breaches, {len(metrics)} total\n"
        summary += "Time offsets show seconds relative to incident occurrence\n"
        summary += "-" * 90 + "\n"
        
        return summary + "\n".join(formatted)
    
    def _format_past_incidents_for_prompt(self, past_incidents: List[Dict]) -> str:
        """Format closed past incidents with detailed resolution information"""
        if not past_incidents:
            return "No similar closed incidents with resolution details found"
        
        formatted = []
        high_similarity_count = 0
        
        for incident in past_incidents[:4]:  # Show up to 4 most relevant incidents
            incident_id = incident.get('incident_id', 'Unknown')
            similarity = incident.get('similarity_score', 0)
            title = incident.get('title', 'Unknown title')
            root_cause = incident.get('root_cause', 'Unknown root cause')
            resolution = incident.get('resolution', 'No resolution documented')
            resolution_steps = incident.get('resolution_steps', 'No detailed steps available')
            duration = incident.get('duration_hours', 'N/A')
            services = incident.get('services_affected', 'Unknown services')
            lessons_learned = incident.get('lessons_learned', 'No lessons documented')
            service_overlap = incident.get('service_overlap_count', 0)
            complexity = incident.get('resolution_complexity', 'UNKNOWN')
            
            if similarity > 0.3:
                high_similarity_count += 1
                similarity_indicator = " [HIGH SIMILARITY]"
            elif similarity > 0.15:
                similarity_indicator = " [MEDIUM SIMILARITY]"
            else:
                similarity_indicator = ""
            
            # Format with enhanced resolution details
            incident_block = f"""
📋 {incident_id}: {title} (Similarity: {similarity:.1%}){similarity_indicator}
   Affected Services: {services} ({service_overlap} service overlap)
   Root Cause: {root_cause}
   Resolution: {resolution}
   Detailed Steps: {resolution_steps}
   Duration: {duration}h (Complexity: {complexity})
   Lessons Learned: {lessons_learned}
"""
            formatted.append(incident_block.strip())
        
        summary = f"Historical Resolution Patterns: {len(past_incidents)} closed incidents found, {high_similarity_count} high-similarity\n"
        summary += "All incidents below are CLOSED with verified resolution details\n"
        summary += "=" * 90 + "\n"
        
        return summary + "\n" + "\n".join(formatted)
    
    def _parse_llm_response(self, response: str, state: IncidentAnalysisState) -> Dict[str, Any]:
        """Parse LLM response from SRE incident report format"""
        try:
            response_str = str(response)
            
            # For the new SRE report format, we return the full report as the main content
            # and extract key information for the legacy fields
            analysis = {
                "sre_incident_report": response_str,
                "root_cause_hypothesis": self._extract_executive_summary(response_str),
                "evidence_summary": {
                    "log_analysis": "See full SRE report for detailed log analysis",
                    "change_correlation": "See full SRE report for change correlation analysis", 
                    "metric_analysis": "See full SRE report for metrics analysis",
                    "historical_pattern": "See full SRE report for historical pattern analysis"
                },
                "technical_findings": self._extract_hypotheses(response_str),
                "immediate_actions": self._extract_immediate_actions(response_str),
                "preventive_measures": ["See full SRE report for comprehensive preventive measures"],
                "confidence_assessment": {
                    "level": self._extract_confidence_level(response_str),
                    "reasoning": "See full SRE report for detailed reasoning"
                },
                "estimated_resolution_time": "See past incident correlations in full report",
                "data_sources_used": {
                    "logs_count": len(state.get("logs", [])),
                    "changes_count": len(state.get("change_records", [])),
                    "metrics_count": len(state.get("metrics", [])),
                    "similar_incidents_count": len(state.get("past_incidents", []))
                }
            }
            
            print(f"✅ Successfully parsed LLM SRE incident report")
            return analysis
            
        except Exception as e:
            print(f"❌ Error parsing LLM response: {e}")
            print(f"📝 Raw response preview: {str(response)[:500]}...")
            return self._fallback_analysis(state)
    
    def _extract_executive_summary(self, response: str) -> str:
        """Extract executive summary from SRE report"""
        import re
        # Look for the Executive Summary section
        summary_match = re.search(r'1\.\s*Executive Summary.*?\n(.*?)(?=Primary Hypothesis|2\.)', response, re.DOTALL | re.IGNORECASE)
        if summary_match:
            return summary_match.group(1).strip()
        
        # Fallback: look for first paragraph after incident header
        lines = response.split('\n')
        for i, line in enumerate(lines):
            if 'Executive Summary' in line and i + 1 < len(lines):
                return lines[i + 1].strip()
        
        return "Executive summary not found in SRE report"
    
    def _extract_hypotheses(self, response: str) -> List[str]:
        """Extract hypotheses from SRE report"""
        import re
        hypotheses = []
        
        # Look for H1, H2 patterns
        hypothesis_matches = re.findall(r'H[12]\s*\([^)]+\):\s*([^\n]+)', response)
        for match in hypothesis_matches:
            hypotheses.append(match.strip())
        
        if not hypotheses:
            hypotheses = ["See Hypotheses section in full SRE report"]
        
        return hypotheses[:3]  # Limit to 3 findings
    
    def _extract_immediate_actions(self, response: str) -> List[str]:
        """Extract immediate actions from SRE report"""
        import re
        actions = []
        
        # Look for [P1], [P2] patterns in Immediate Mitigation section
        action_matches = re.findall(r'\[P[12]\]\s*([^\n]+)', response)
        for match in action_matches:
            actions.append(match.strip())
        
        if not actions:
            actions = ["See Recommended Actions section in full SRE report"]
        
        return actions[:3]  # Limit to 3 actions
    
    def _extract_confidence_level(self, response: str) -> str:
        """Extract confidence level from SRE report"""
        import re
        
        # Look for Primary Hypothesis confidence
        confidence_match = re.search(r'Primary Hypothesis\s*\(([^)]+)\s+Confidence\)', response, re.IGNORECASE)
        if confidence_match:
            return confidence_match.group(1).strip()
        
        # Look for H1 confidence
        h1_match = re.search(r'H1\s*\(([^)]+)\s+Confidence\)', response, re.IGNORECASE)
        if h1_match:
            return h1_match.group(1).strip()
        
        return "Medium"
    
    def _extract_analysis_from_text(self, response: str) -> Dict[str, Any]:
        """Extract analysis from unstructured text response"""
        # Simple text parsing fallback
        lines = response.split('\n')
        
        analysis = {
            "root_cause_hypothesis": "Analysis extracted from unstructured response",
            "potential_causes": ["LLM response parsing required manual extraction"],
            "suggested_actions": ["Review LLM response format", "Implement manual analysis"],
            "severity_assessment": "Unable to parse structured assessment",
            "estimated_resolution_time": "Estimate not available",
            "confidence_level": "Low - response parsing failed",
            "correlation_analysis": "Manual review required",
            "risk_factors": ["Response format inconsistency"]
        }
        
        # Try to extract key information from text
        for line in lines:
            line_lower = line.lower()
            if 'root cause' in line_lower:
                analysis["root_cause_hypothesis"] = line.strip()
            elif 'confidence' in line_lower:
                analysis["confidence_level"] = line.strip()
        
        return analysis
    
    def _fallback_analysis(self, state: IncidentAnalysisState) -> Dict[str, Any]:
        """Provide engineering-focused fallback analysis when LLM is not available"""
        incident_details = state["incident_details"]
        logs = state["logs"]
        changes = state["change_records"]
        metrics = state["metrics"]
        past_incidents = state["past_incidents"]
        
        # Evidence-based analysis
        severity = incident_details.get("severity", "Medium")
        description = incident_details.get("description", "").lower()
        services = incident_details.get("impacted_services", "").split(',')
        
        # Analyze logs for error patterns
        error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        recent_changes = [c for c in changes if c.get("status") == "Completed"]
        
        # Determine root cause based on actual evidence
        root_cause_evidence = []
        if error_logs:
            primary_error = error_logs[0]
            root_cause_evidence.append(f"Primary error in {primary_error.get('service', 'unknown service')}: {primary_error.get('message', 'unknown error')}")
        
        if recent_changes:
            recent_change = recent_changes[0]
            root_cause_evidence.append(f"Recent change deployed to {recent_change.get('service', 'unknown service')}: {recent_change.get('description', 'no description')}")
        
        if critical_metrics:
            critical_metric = critical_metrics[0]
            root_cause_evidence.append(f"Critical metric breached in {critical_metric.get('service', 'unknown service')}: {critical_metric.get('metric_name', 'unknown metric')} = {critical_metric.get('value', 'N/A')}")
        
        root_cause = " | ".join(root_cause_evidence) if root_cause_evidence else "Insufficient evidence for definitive root cause analysis"
        
        # Build evidence summary
        log_analysis = f"Found {len(error_logs)} error entries out of {len(logs)} total logs"
        if error_logs:
            log_analysis += f". Primary error pattern: {error_logs[0].get('level', 'ERROR')} in {error_logs[0].get('service', 'unknown service')}"
        
        change_correlation = f"Identified {len(recent_changes)} completed changes in timeframe"
        if recent_changes:
            change_correlation += f". Most recent: {recent_changes[0].get('service', 'unknown service')} at {recent_changes[0].get('timestamp', 'unknown time')}"
        
        metric_analysis = f"Monitoring shows {len(critical_metrics)} critical and {len([m for m in metrics if m.get('status') == 'WARNING'])} warning metrics"
        
        historical_pattern = f"Found {len(past_incidents)} similar historical incidents"
        if past_incidents:
            similar = past_incidents[0]
            historical_pattern += f". Most similar: {similar.get('incident_id', 'unknown')} with resolution: {similar.get('resolution', 'unknown resolution')[:100]}"
        
        return {
            "root_cause_hypothesis": root_cause,
            "evidence_summary": {
                "log_analysis": log_analysis,
                "change_correlation": change_correlation,
                "metric_analysis": metric_analysis,
                "historical_pattern": historical_pattern
            },
            "technical_findings": [
                f"Error pattern analysis: {len(error_logs)} critical errors identified" if error_logs else "No critical errors found in available logs",
                f"Change correlation: {len(recent_changes)} recent deployments detected" if recent_changes else "No recent changes detected in affected services",
                f"Performance impact: {len(critical_metrics)} metrics exceed critical thresholds" if critical_metrics else "No critical metric thresholds breached"
            ],
            "immediate_actions": [
                f"Investigate error logs in {error_logs[0].get('service', 'affected services')}" if error_logs else "Review system logs for error patterns",
                f"Verify recent change in {recent_changes[0].get('service', 'affected services')}" if recent_changes else "Check recent configuration changes",
                f"Monitor {critical_metrics[0].get('metric_name', 'system metrics')}" if critical_metrics else "Monitor system resource usage"
            ],
            "preventive_measures": [
                "Implement enhanced error monitoring and alerting" if error_logs else "Establish baseline monitoring",
                "Review change control process" if recent_changes else "Implement change correlation tracking"
            ],
            "confidence_assessment": {
                "level": "High" if (error_logs and recent_changes) else "Medium" if (error_logs or recent_changes) else "Low",
                "reasoning": f"Analysis based on {len(logs)} logs, {len(changes)} changes, {len(metrics)} metrics, {len(past_incidents)} historical incidents"
            },
            "estimated_resolution_time": f"2-4 hours for {severity} severity" if past_incidents else f"4-8 hours for {severity} severity"
        }
    
    def _fallback_analysis_with_warning(self, state: IncidentAnalysisState) -> Dict[str, Any]:
        """Fallback analysis when no data is collected from previous steps"""
        incident_details = state["incident_details"]
        
        return {
            "root_cause_hypothesis": "Data collection incomplete - manual investigation required",
            "evidence_summary": {
                "log_analysis": "No log data available for analysis",
                "change_correlation": "No change control data available", 
                "metric_analysis": "No metric data available for threshold analysis",
                "historical_pattern": "No historical incident data available for pattern matching"
            },
            "technical_findings": [
                "Data collection workflow did not retrieve sufficient information",
                "Log analysis could not be performed due to missing data",
                "Change correlation analysis unavailable"
            ],
            "immediate_actions": [
                "Manually review system logs for recent error patterns",
                "Check deployment and change management systems for recent activities",
                "Verify monitoring system connectivity and data availability"
            ],
            "preventive_measures": [
                "Investigate data collection system failures",
                "Ensure monitoring data sources are properly configured",
                "Implement health checks for analysis data pipelines"
            ],
            "confidence_assessment": {
                "level": "Low",
                "reasoning": "Analysis performed without supporting data - manual investigation required"
            },
            "estimated_resolution_time": "Investigation time extended due to limited automated analysis"
        }
    
    def analyze_incident(self, incident_id: str, progress_callback=None) -> Dict[str, Any]:
        """Main entry point for incident analysis"""
        print(f"Starting LangGraph workflow analysis for incident {incident_id}")
        
        # Initialize state
        initial_state: IncidentAnalysisState = {
            "incident_id": incident_id,
            "incident_details": {},
            "logs": [],
            "change_records": [],
            "metrics": [],
            "past_incidents": [],
            "analysis_result": {},
            "context_summary": "",
            "error_messages": [],
            "step_status": {}
        }
        
        # Store progress callback in the class
        self.progress_callback = progress_callback
        
        # Execute the workflow with progress tracking
        try:
            if progress_callback:
                progress_callback({"step": "initializing", "message": "Starting incident analysis workflow...", "progress": 0})
            
            final_state = self.workflow.invoke(initial_state)
            
            # Return the analysis result
            result = final_state["analysis_result"].copy()
            result.update({
                "analysis_timestamp": datetime.now().isoformat(),
                "incident_details": final_state["incident_details"],  # Include incident details for document generation
                "data_sources_used": {
                    "logs_count": len(final_state["logs"]),
                    "changes_count": len(final_state["change_records"]),
                    "metrics_count": len(final_state["metrics"]),
                    "similar_incidents_count": len(final_state["past_incidents"])
                },
                "workflow_status": final_state["step_status"],
                "supporting_context": {
                    "key_logs": final_state["logs"][:5],
                    "recent_changes": final_state["change_records"][:3],
                    "critical_metrics": [m for m in final_state["metrics"] if m.get('status') == 'CRITICAL'][:5]
                },
                "past_incidents": final_state["past_incidents"][:5]  # Include past incidents for frontend display
            })
            
            if final_state["error_messages"]:
                result["errors"] = final_state["error_messages"]
            
            # Send completion callback
            if progress_callback:
                progress_callback({"step": "completed", "message": "Analysis complete!", "progress": 100})
            
            return result
            
        except Exception as e:
            error_msg = f"Workflow execution failed: {e}"
            print(error_msg)
            return {
                "error": error_msg,
                "fallback_analysis": self._fallback_analysis(initial_state),
                "analysis_timestamp": datetime.now().isoformat()
            }
    
    def _json_serializer(self, obj):
        """Custom JSON serializer for pandas Timestamp and other non-serializable objects"""
        import pandas as pd
        if isinstance(obj, pd.Timestamp):
            return obj.isoformat()
        elif hasattr(obj, 'isoformat'):
            return obj.isoformat()
        elif hasattr(obj, '__dict__'):
            return str(obj)
        else:
            return str(obj)