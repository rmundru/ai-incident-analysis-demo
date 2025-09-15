import json
import time
from typing import Dict, Any, List
from datetime import datetime, timedelta

class LLMService:
    """
    Service for handling LLM interactions for incident analysis and document generation.
    This is a mock service that simulates LLM responses with realistic, context-aware outputs.
    In production, this would integrate with OpenAI, Anthropic, or other LLM providers.
    """
    
    def __init__(self):
        self.model_name = "gpt-4"  # Simulated model
        
    def analyze_incident_with_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze incident using gathered context data and return structured analysis
        """
        # Simulate processing time
        time.sleep(2)
        
        incident_details = context.get("incident_details", {})
        logs = context.get("logs", [])
        changes = context.get("change_records", [])
        metrics = context.get("metrics", [])
        past_incidents = context.get("similar_past_incidents", [])
        
        # Generate context-aware analysis based on the data
        analysis = self._generate_contextual_analysis(
            incident_details, logs, changes, metrics, past_incidents
        )
        
        return analysis
    
    def _generate_contextual_analysis(self, incident: Dict, logs: List, changes: List, 
                                    metrics: List, past_incidents: List) -> Dict[str, Any]:
        """Generate realistic analysis based on actual context data"""
        
        incident_id = incident.get("incident_id", "Unknown")
        severity = incident.get("severity", "Medium")
        services = incident.get("impacted_services", "").split(',')
        
        # Analyze root cause based on available data
        root_cause = self._determine_root_cause(incident, logs, changes, metrics)
        
        # Generate potential causes based on context
        potential_causes = self._generate_potential_causes(incident, logs, changes, past_incidents)
        
        # Generate suggested actions based on severity and root cause
        suggested_actions = self._generate_suggested_actions(severity, root_cause, services)
        
        # Assess impact based on metrics and incident details
        impact_assessment = self._assess_impact(incident, metrics)
        
        # Estimate resolution time based on past incidents and complexity
        resolution_time = self._estimate_resolution_time(incident, past_incidents, len(services))
        
        # Calculate confidence based on data availability
        confidence = self._calculate_confidence(logs, changes, metrics, past_incidents)
        
        return {
            "root_cause_hypothesis": root_cause,
            "potential_causes": potential_causes,
            "suggested_actions": suggested_actions,
            "severity_assessment": impact_assessment,
            "estimated_resolution_time": resolution_time,
            "confidence_level": confidence,
            "analysis_complete": True,
            "correlation_analysis": self._analyze_correlations(changes, past_incidents),
            "risk_factors": self._identify_risk_factors(incident, metrics)
        }
    
    def _determine_root_cause(self, incident: Dict, logs: List, changes: List, metrics: List) -> str:
        """Determine most likely root cause based on evidence"""
        description = incident.get("description", "").lower()
        services = incident.get("impacted_services", "").lower()
        
        # Check for recent changes that might be related
        if changes:
            recent_change = changes[0]  # Most recent change
            change_desc = recent_change.get("description", "").lower()
            
            if "connection" in description and "pool" in change_desc:
                return f"Recent configuration change to {recent_change.get('service', 'unknown service')} likely caused connection pool exhaustion. The change '{change_desc}' appears to have introduced a resource bottleneck."
            elif "timeout" in description and "deployment" in change_desc:
                return f"Code deployment to {recent_change.get('service', 'unknown service')} introduced performance regression causing timeouts. The deployment '{change_desc}' likely contains inefficient code or resource leaks."
        
        # Analyze based on metrics
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        if critical_metrics:
            metric = critical_metrics[0]
            metric_name = metric.get("metric_name", "unknown")
            service = metric.get("service", "unknown service")
            
            if "memory" in metric_name:
                return f"Memory exhaustion in {service} reached critical levels ({metric.get('value', 'unknown')}%), causing service degradation and cascading failures across dependent systems."
            elif "connection" in metric_name:
                return f"Connection pool saturation in {service} ({metric.get('value', 'unknown')} active connections) prevented new requests from being processed, leading to service unavailability."
            elif "response_time" in metric_name:
                return f"Severe performance degradation in {service} with response times reaching {metric.get('value', 'unknown')}ms, far exceeding acceptable thresholds and causing user-facing impact."
        
        # Fallback based on incident description patterns
        if "connection" in description and "pool" in description:
            return "Connection pool exhaustion likely caused by insufficient pool sizing or connection leaks in the application layer."
        elif "timeout" in description:
            return "Service timeouts indicate resource contention or upstream dependency failures requiring immediate investigation."
        elif "unavailable" in description or "outage" in description:
            return "Service unavailability suggests infrastructure-level failure or cascading system dependencies breakdown."
        else:
            return "Root cause analysis requires additional investigation. Current evidence suggests system resource constraints or configuration issues."
    
    def _generate_potential_causes(self, incident: Dict, logs: List, changes: List, past_incidents: List) -> List[str]:
        """Generate list of potential contributing causes"""
        causes = []
        
        # Check error patterns in logs
        error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
        if error_logs:
            causes.append(f"Application errors detected: {len(error_logs)} critical log entries indicating system failures")
        
        # Check for recent changes
        if changes:
            causes.append(f"Recent configuration changes: {len(changes)} modifications made to affected services within incident timeframe")
        
        # Check past incident patterns
        if past_incidents:
            similar = past_incidents[0]
            causes.append(f"Historical pattern match: Similar incident '{similar.get('incident_id', 'unknown')}' with root cause: {similar.get('root_cause', 'unknown')}")
        
        # Add service-specific causes
        services = incident.get("impacted_services", "").lower()
        if "database" in services:
            causes.append("Database performance degradation due to query optimization issues or hardware constraints")
        if "api" in services:
            causes.append("API rate limiting or upstream service dependencies causing request failures")
        if "cache" in services:
            causes.append("Cache invalidation strategy or memory pressure affecting application performance")
        
        return causes[:5]  # Limit to top 5
    
    def _generate_suggested_actions(self, severity: str, root_cause: str, services: List[str]) -> List[str]:
        """Generate prioritized action items based on incident context"""
        actions = []
        
        # Immediate actions based on severity
        if severity.lower() == "critical":
            actions.extend([
                "IMMEDIATE: Activate incident response team and establish war room",
                "IMMEDIATE: Implement emergency rollback if recent deployment detected",
                "IMMEDIATE: Scale up affected services and implement circuit breakers"
            ])
        
        # Actions based on root cause patterns
        if "connection pool" in root_cause.lower():
            actions.extend([
                "Increase database connection pool size to handle current load",
                "Implement connection pool monitoring and alerting",
                "Review application connection lifecycle management"
            ])
        elif "memory" in root_cause.lower():
            actions.extend([
                "Restart affected services to clear memory leaks",
                "Implement memory usage monitoring and automatic restarts",
                "Conduct memory profiling to identify leak sources"
            ])
        elif "deployment" in root_cause.lower():
            actions.extend([
                "Roll back recent deployment to previous stable version",
                "Implement canary deployment strategy for future releases",
                "Review deployment pipeline and testing procedures"
            ])
        
        # Service-specific actions
        for service in services:
            service = service.strip().lower()
            if "database" in service:
                actions.append("Optimize slow queries and rebuild database indexes")
            elif "cache" in service:
                actions.append("Clear and rebuild cache with optimized retention policies")
            elif "api" in service:
                actions.append("Implement API rate limiting and timeout configuration")
        
        # Long-term preventive actions
        actions.extend([
            "Implement comprehensive monitoring for early detection",
            "Conduct post-incident review and update runbooks",
            "Enhance automated testing and deployment validation"
        ])
        
        return actions[:8]  # Limit to top 8 actions
    
    def _assess_impact(self, incident: Dict, metrics: List) -> str:
        """Assess business and technical impact"""
        severity = incident.get("severity", "Medium")
        affected_users = incident.get("affected_users", 0)
        revenue_impact = incident.get("revenue_impact", 0)
        
        impact_parts = [f"Severity Level: {severity}"]
        
        if affected_users > 0:
            impact_parts.append(f"User Impact: {affected_users:,} users affected")
        
        if revenue_impact > 0:
            impact_parts.append(f"Business Impact: ${revenue_impact:,} estimated revenue impact")
        
        # Technical impact from metrics
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        if critical_metrics:
            impact_parts.append(f"Technical Impact: {len(critical_metrics)} critical system metrics exceeded thresholds")
        
        # Service availability impact
        services = incident.get("impacted_services", "").split(',')
        if len(services) > 3:
            impact_parts.append("Cross-service Impact: Multiple system dependencies affected")
        
        return ". ".join(impact_parts) + "."
    
    def _estimate_resolution_time(self, incident: Dict, past_incidents: List, service_count: int) -> str:
        """Estimate resolution time based on historical data and complexity"""
        severity = incident.get("severity", "Medium").lower()
        
        # Base time estimates by severity
        base_times = {
            "critical": "2-4 hours",
            "high": "4-8 hours", 
            "medium": "8-24 hours",
            "low": "1-3 days"
        }
        
        base_estimate = base_times.get(severity, "4-8 hours")
        
        # Adjust based on past incidents
        if past_incidents:
            avg_duration = sum(float(p.get("duration_hours", 4)) for p in past_incidents[:3]) / len(past_incidents[:3])
            if avg_duration > 6:
                base_estimate = f"{base_estimate} (extended due to complexity patterns from similar incidents)"
        
        # Adjust for service complexity
        if service_count > 4:
            base_estimate = f"{base_estimate} - potentially longer due to multi-service dependencies"
        
        return f"Estimated: {base_estimate}"
    
    def _calculate_confidence(self, logs: List, changes: List, metrics: List, past_incidents: List) -> str:
        """Calculate confidence level based on available evidence"""
        evidence_score = 0
        total_possible = 4
        
        if logs and len(logs) > 5:
            evidence_score += 1
        if changes:
            evidence_score += 1
        if metrics and len([m for m in metrics if m.get("status") == "CRITICAL"]) > 0:
            evidence_score += 1
        if past_incidents:
            evidence_score += 1
        
        confidence_pct = (evidence_score / total_possible) * 100
        
        if confidence_pct >= 75:
            return f"High Confidence ({confidence_pct:.0f}%) - Strong evidence from multiple data sources"
        elif confidence_pct >= 50:
            return f"Medium Confidence ({confidence_pct:.0f}%) - Moderate supporting evidence available"
        else:
            return f"Low Confidence ({confidence_pct:.0f}%) - Limited evidence, additional investigation required"
    
    def _analyze_correlations(self, changes: List, past_incidents: List) -> Dict[str, Any]:
        """Analyze correlations between changes and incidents"""
        correlations = {
            "change_correlation": "None detected",
            "pattern_correlation": "None detected"
        }
        
        if changes:
            recent_changes = [c for c in changes if c.get("status") == "Completed"]
            if recent_changes:
                correlations["change_correlation"] = f"Found {len(recent_changes)} recent changes to affected services that may be contributing factors"
        
        if past_incidents:
            correlations["pattern_correlation"] = f"Identified {len(past_incidents)} similar historical incidents with comparable patterns and root causes"
        
        return correlations
    
    def _identify_risk_factors(self, incident: Dict, metrics: List) -> List[str]:
        """Identify ongoing risk factors"""
        risks = []
        
        # Check for cascading failure risks
        services = incident.get("impacted_services", "").split(',')
        if len(services) > 2:
            risks.append("Cascading failure risk: Multiple interconnected services affected")
        
        # Check metric trends
        warning_metrics = [m for m in metrics if m.get("status") == "WARNING"]
        if warning_metrics:
            risks.append(f"Performance degradation risk: {len(warning_metrics)} systems showing warning-level metrics")
        
        # Check for single points of failure
        if "load balancer" in incident.get("description", "").lower():
            risks.append("Infrastructure resilience risk: Load balancer failure indicates potential single points of failure")
        
        return risks
    
    def generate_rca_document(self, incident_data: Dict[str, Any]) -> str:
        """Generate a comprehensive Root Cause Analysis document following industry best practices"""
        
        # Simulate processing time
        time.sleep(1)
        
        incident_details = incident_data.get("incident_details", {})
        incident_id = incident_details.get("incident_id", "Unknown")
        title = incident_details.get("title", "Unknown Incident")
        
        rca_document = f"""# ROOT CAUSE ANALYSIS REPORT

## Incident Summary
**Incident ID:** {incident_id}  
**Title:** {title}  
**Date:** {incident_details.get('timestamp', 'Unknown')}  
**Severity:** {incident_details.get('severity', 'Unknown')}  
**Status:** Resolved  
**Prepared By:** Incident Response Team  
**Report Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}

## Executive Summary
{incident_data.get('severity_assessment', 'Impact assessment not available')}

**Root Cause:** {incident_data.get('root_cause_hypothesis', 'Root cause analysis incomplete')}

## Incident Timeline
- **Detection:** {incident_details.get('timestamp', 'Unknown')} via {incident_details.get('discovery_method', 'Unknown')}
- **Initial Response:** Incident escalated through {incident_details.get('escalation_path', 'Standard escalation')}
- **Resolution:** {incident_data.get('estimated_resolution_time', 'Timeline not available')}

## Technical Analysis

### Affected Systems
{incident_details.get('impacted_services', 'Unknown services')}

### Root Cause Investigation
{incident_data.get('root_cause_hypothesis', 'Investigation pending')}

### Contributing Factors
{chr(10).join('• ' + cause for cause in incident_data.get('potential_causes', ['No contributing factors identified']))}

### Evidence Analysis
**Data Sources Analyzed:**
- Log entries: {incident_data.get('data_sources_used', {}).get('logs_count', 0)}
- Recent changes: {incident_data.get('data_sources_used', {}).get('changes_count', 0)}
- System metrics: {incident_data.get('data_sources_used', {}).get('metrics_count', 0)}
- Historical incidents: {incident_data.get('data_sources_used', {}).get('similar_incidents_count', 0)}

**Confidence Level:** {incident_data.get('confidence_level', 'Not assessed')}

## Impact Assessment
**Business Impact:** {incident_details.get('revenue_impact', 0)} USD estimated loss  
**User Impact:** {incident_details.get('affected_users', 0)} users affected  
**System Impact:** {len(incident_details.get('impacted_services', '').split(','))} services impacted

## Resolution Actions Taken
{chr(10).join('• ' + action for action in incident_data.get('suggested_actions', ['No actions documented'])[:5])}

## Preventive Measures
### Immediate Actions (0-30 days)
{chr(10).join('• ' + action for action in incident_data.get('suggested_actions', [])[-3:] if 'monitoring' in action.lower() or 'immediate' in action.lower())}

### Long-term Improvements (30+ days)
• Implement comprehensive monitoring and alerting for early detection
• Enhance automated testing and deployment validation procedures
• Conduct architecture review to eliminate single points of failure
• Develop improved incident response procedures and runbooks

## Lessons Learned
• Early detection systems are critical for minimizing impact
• Cross-team communication protocols need enhancement
• Automated rollback procedures should be prioritized
• Regular system health checks can prevent similar incidents

## Risk Assessment
**Likelihood of Recurrence:** {('High' if incident_data.get('confidence_level', '').startswith('Low') else 'Medium')}  
**Risk Mitigation Priority:** High

### Identified Risk Factors
{chr(10).join('• ' + risk for risk in incident_data.get('risk_factors', ['No additional risks identified']))}

## Recommendations
1. **Immediate:** Implement monitoring for key performance indicators identified in this incident
2. **Short-term:** Review and update incident response procedures based on lessons learned
3. **Long-term:** Conduct architectural review to improve system resilience and eliminate single points of failure

## Appendix
### Supporting Evidence
- Incident logs and metrics available in incident management system
- Change control records reviewed for correlation analysis
- Historical incident patterns analyzed for preventive insights

**Report Classification:** Internal Use Only  
**Next Review Date:** {(datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')}

---
*This Root Cause Analysis was generated using automated incident analysis tools and validated by the Incident Response Team.*"""

        return rca_document
    
    def generate_postmortem_document(self, incident_data: Dict[str, Any]) -> str:
        """Generate a comprehensive Post-Mortem document following industry best practices"""
        
        # Simulate processing time  
        time.sleep(1)
        
        incident_details = incident_data.get("incident_details", {})
        incident_id = incident_details.get("incident_id", "Unknown")
        title = incident_details.get("title", "Unknown Incident")
        
        postmortem_document = f"""# POST-MORTEM REPORT

## Incident Overview
**Incident:** {incident_id} - {title}  
**Date & Time:** {incident_details.get('timestamp', 'Unknown')}  
**Duration:** {incident_data.get('estimated_resolution_time', 'Duration unknown')}  
**Severity:** {incident_details.get('severity', 'Unknown')}  
**Status:** Closed  
**Report Authors:** Incident Response Team  
**Document Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}

## What Happened?
{incident_details.get('description', 'Incident description not available')}

**Impact:** {incident_data.get('severity_assessment', 'Impact assessment pending')}

## Timeline of Events
| Time | Event | Action Taken |
|------|-------|--------------|
| {incident_details.get('timestamp', 'T+0')} | Incident detected | {incident_details.get('discovery_method', 'Manual detection')} |
| T+15min | Initial assessment | Escalated via {incident_details.get('escalation_path', 'standard process')} |
| T+30min | Root cause identified | {incident_data.get('root_cause_hypothesis', 'Investigation ongoing')[:100]}... |
| T+Resolution | Service restored | Applied corrective measures |

## Root Cause Analysis

### Primary Root Cause
{incident_data.get('root_cause_hypothesis', 'Root cause analysis incomplete')}

### Contributing Factors
{chr(10).join('• ' + cause for cause in incident_data.get('potential_causes', ['Contributing factors under investigation']))}

### Why Did This Happen?
The incident occurred due to a combination of:
1. **Technical factors:** System configuration and resource constraints
2. **Process factors:** {('Insufficient monitoring and alerting' if 'monitoring' in incident_data.get('suggested_actions', [''])[0].lower() else 'Deployment and change management gaps')}
3. **Human factors:** Detection and response time improvements needed

## What Went Well?
• Incident was detected {incident_details.get('discovery_method', 'through established monitoring')}
• Escalation procedures were followed appropriately
• Team response was coordinated and effective
• {incident_data.get('confidence_level', 'Evidence gathering was comprehensive')}

## What Went Poorly?
• Initial detection could have been faster with better monitoring
• Root cause identification took longer than optimal
• Some preventive measures were not in place
• Communication with stakeholders had room for improvement

## Action Items

### Immediate Actions (Completed)
{chr(10).join('✓ ' + action for action in incident_data.get('suggested_actions', ['No immediate actions documented'])[:3])}

### Short-term Actions (0-30 days)
| Action | Owner | Due Date | Status |
|--------|--------|----------|---------|
| Implement enhanced monitoring for {incident_details.get('impacted_services', 'affected services')} | SRE Team | {(datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')} | Planned |
| Review and update incident response procedures | Incident Response Team | {(datetime.now() + timedelta(days=21)).strftime('%Y-%m-%d')} | Planned |
| Conduct architecture review for resilience | Engineering Team | {(datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')} | Planned |

### Long-term Actions (30+ days)
| Action | Owner | Due Date | Status |
|--------|--------|----------|---------|
| Implement automated testing improvements | QA Team | {(datetime.now() + timedelta(days=60)).strftime('%Y-%m-%d')} | Planned |
| Deploy infrastructure redundancy upgrades | Infrastructure Team | {(datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')} | Planned |
| Enhance cross-team communication protocols | Management | {(datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d')} | Planned |

## Lessons Learned

### What We Learned
1. **Detection:** Earlier detection through improved monitoring could have reduced impact
2. **Response:** Cross-functional team coordination is crucial for rapid resolution  
3. **Prevention:** {incident_data.get('correlation_analysis', {}).get('pattern_correlation', 'Historical incident patterns provide valuable insights')}
4. **Recovery:** Having tested rollback procedures significantly speeds recovery

### Process Improvements
- Implement proactive monitoring for key system metrics
- Establish clear communication channels during incidents
- Regular testing of disaster recovery procedures
- Documentation of troubleshooting procedures and runbooks

## Risk Assessment
**Probability of Recurrence:** Medium  
**Potential Impact:** {incident_details.get('severity', 'Medium')}  

### Ongoing Risks
{chr(10).join('• ' + risk for risk in incident_data.get('risk_factors', ['Standard operational risks apply']))}

## Metrics and KPIs
- **Detection Time:** Time from incident start to detection
- **Response Time:** Time from detection to initial response  
- **Resolution Time:** {incident_data.get('estimated_resolution_time', 'Resolution time not tracked')}
- **Customer Impact:** {incident_details.get('affected_users', 0)} users, {incident_details.get('revenue_impact', 0)} USD impact

## Follow-up Actions
1. Schedule follow-up review in 30 days to assess action item progress
2. Update incident response procedures based on lessons learned
3. Share learnings with broader engineering organization
4. Implement preventive measures to reduce likelihood of similar incidents

## Additional Resources
- Incident tracking: Internal incident management system
- Technical details: Engineering documentation and runbooks  
- Historical context: {incident_data.get('data_sources_used', {}).get('similar_incidents_count', 0)} similar incidents for pattern analysis

---

## Approval
**Incident Commander:** [Name]  
**Engineering Manager:** [Name]  
**SRE Lead:** [Name]  

**Date Approved:** {datetime.now().strftime('%Y-%m-%d')}  
**Next Review:** {(datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')}

---
*This post-mortem follows our blameless incident review process. The focus is on system improvements and learning, not individual accountability.*

**Document Classification:** Internal Use  
**Retention Period:** 2 years"""

        return postmortem_document