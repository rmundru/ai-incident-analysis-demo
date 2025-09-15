from pydantic import BaseModel
from typing import List
import random
import time

class AIAnalysisResult(BaseModel):
    potential_causes: List[str]
    suggested_actions: List[str]
    severity_assessment: str
    estimated_resolution_time: str

def analyze_incident_ai(incident):
    """Mock AI analysis function"""
    time.sleep(2)  # Simulate processing time
    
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