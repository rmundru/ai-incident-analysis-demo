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
        Analyze incident using gathered context data and return SRE format analysis
        """
        # Simulate processing time
        time.sleep(2)
        
        incident_details = context.get("incident_details", {})
        logs = context.get("logs", [])
        changes = context.get("change_records", [])
        metrics = context.get("metrics", [])
        past_incidents = context.get("similar_past_incidents", [])
        
        # Generate SRE format analysis based on the data
        sre_report = self._generate_sre_incident_report(
            incident_details, logs, changes, metrics, past_incidents
        )
        
        # Also generate legacy format for backward compatibility
        legacy_analysis = self._generate_contextual_analysis(
            incident_details, logs, changes, metrics, past_incidents
        )
        
        # Combine both formats
        analysis = legacy_analysis.copy()
        analysis["sre_incident_report"] = sre_report
        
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
        
        # Analyze error patterns in logs first (most direct evidence)
        error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
        if error_logs:
            primary_error = error_logs[0]
            error_message = primary_error.get("message", "").lower()
            error_service = primary_error.get("service", "unknown service")
            
            # Connection pool issues
            if "connection pool exhausted" in error_message or "unable to acquire connection" in error_message:
                return f"Connection pool exhaustion in {error_service}. Log evidence shows '{primary_error.get('message', 'No message')}' indicating the database connection pool reached maximum capacity, preventing new requests from being processed."
            
            # Circuit breaker patterns
            elif "circuit breaker" in error_message:
                return f"Circuit breaker activation in {error_service} due to cascading failures. The service automatically opened the circuit breaker to prevent further damage, indicating upstream dependency issues or resource saturation."
            
            # Timeout patterns
            elif "timeout" in error_message:
                return f"Service timeout failures in {error_service}. Log analysis reveals '{primary_error.get('message', 'No message')}' suggesting either resource contention, slow queries, or network connectivity issues."
            
            # Service unavailability
            elif "unreachable" in error_message or "unavailable" in error_message:
                return f"Service dependency failure in {error_service}. The logs indicate '{primary_error.get('message', 'No message')}' showing cascading failures due to upstream service unavailability."
        
        # Check for recent high-risk changes that correlate
        high_risk_changes = [c for c in changes if c.get('risk_level', '').lower() == 'high']
        if high_risk_changes:
            recent_change = high_risk_changes[0]
            change_service = recent_change.get('service', 'unknown service')
            change_desc = recent_change.get("description", "")
            
            # Check if change service matches affected services
            if change_service.lower() in services:
                return f"Recent high-risk change to {change_service} introduced the failure. The modification '{change_desc}' was applied at {recent_change.get('timestamp', 'unknown time')} and correlates temporally with the incident onset."
        
        # Analyze critical metrics for resource exhaustion
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        if critical_metrics:
            metric = critical_metrics[0]
            metric_name = metric.get("metric_name", "unknown")
            service = metric.get("service", "unknown service")
            value = metric.get("value", "unknown")
            threshold = metric.get("threshold", "unknown")
            
            if "memory" in metric_name.lower():
                return f"Memory exhaustion in {service} reached critical levels ({value} exceeding threshold of {threshold}). This caused garbage collection pressure and eventual service degradation affecting dependent systems."
            elif "cpu" in metric_name.lower():
                return f"CPU saturation in {service} reached critical levels ({value} exceeding threshold of {threshold}). High CPU utilization caused request queuing and timeout cascades."
            elif "connection" in metric_name.lower():
                return f"Connection pool saturation in {service} with {value} active connections exceeding threshold of {threshold}. This prevented new requests from acquiring database connections."
        
        # Pattern matching on incident description as fallback
        if "payment" in description and "503" in description:
            return "Payment processing failure with HTTP 503 errors suggests database connection pool exhaustion or payment gateway connectivity issues based on typical failure patterns."
        elif "database" in description and "connection" in description:
            return "Database connectivity issues likely caused by connection pool exhaustion, network partitioning, or database server resource constraints."
        elif "ssl" in description and "certificate" in description:
            return "SSL certificate expiration causing connection failures. Automated certificate renewal mechanisms failed or were not properly configured."
        elif "search" in description and ("elasticsearch" in description or "index" in description):
            return "Search service degradation due to index corruption, cluster health issues, or resource exhaustion affecting query performance."
        else:
            # Use the actual incident description if no specific patterns match
            return f"Based on incident details: {incident.get('description', 'No description available')}. Root cause requires detailed investigation of the specific failure patterns and affected service dependencies."
    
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
    
    def _generate_sre_incident_report(self, incident: Dict, logs: List, changes: List, 
                                    metrics: List, past_incidents: List) -> str:
        """Generate comprehensive SRE incident report format"""
        
        incident_id = incident.get("incident_id", "Unknown")
        severity = incident.get("severity", "Medium")
        services = incident.get("impacted_services", "Unknown")
        description = incident.get("description", "No description available")
        timestamp = incident.get("timestamp", "Unknown")
        
        # Analyze root cause based on available data
        root_cause = self._determine_root_cause(incident, logs, changes, metrics)
        confidence = "High" if (logs and changes) else "Medium" if (logs or changes) else "Low"
        
        # Generate evidence analysis
        log_analysis = self._analyze_logs_for_sre(logs)
        change_analysis = self._analyze_changes_for_sre(changes)
        metrics_analysis = self._analyze_metrics_for_sre(metrics)
        historical_analysis = self._analyze_historical_for_sre(past_incidents)
        
        # Generate immediate actions
        immediate_actions = self._generate_immediate_actions_sre(severity, root_cause, services)
        
        # Generate risk assessment
        risk_assessment = self._assess_recurrence_risk(logs, changes, metrics)
        
        sre_report = f"""# SRE Incident Analysis Report

**Incident ID:** {incident_id}  
**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}  
**Severity:** {severity}  
**Affected Services:** {services}

## 1. Executive Summary

{description} The incident impacted {services} and has been classified as {severity} severity. Analysis indicates {root_cause[:100]}{"..." if len(root_cause) > 100 else ""}

## Primary Hypothesis ({confidence} Confidence)

{root_cause}

## Detailed Analysis

### H1 ({confidence} Confidence): {self._extract_primary_hypothesis(root_cause)}

**Evidence Supporting H1:**
{self._format_evidence_for_h1(logs, changes, metrics)}

**Analysis:** {self._analyze_primary_hypothesis(logs, changes, metrics)}

### H2 (Medium Confidence): Secondary Contributing Factors

**Evidence Supporting H2:**
{self._format_evidence_for_h2(logs, changes, metrics)}

**Analysis:** {self._analyze_secondary_factors(incident, logs, changes)}

## Evidence Analysis

### Log Analysis
{log_analysis}

### Change Correlation Analysis
{change_analysis}

### Metrics Analysis
{metrics_analysis}

### Historical Pattern Analysis
{historical_analysis}

## Immediate Mitigation

{immediate_actions}

## Past Incident Correlations

{self._format_past_incident_correlations(past_incidents)}

## Recommended Actions

### Short-term (0-30 days):
{self._generate_short_term_actions(severity, root_cause)}

### Long-term (30+ days):
{self._generate_long_term_actions(incident, metrics)}

## Risk Assessment

**Recurrence Likelihood:** {risk_assessment["likelihood"]}  
**Business Impact:** {self._assess_business_impact(incident, metrics)}

### Risk Factors:
{self._format_risk_factors(incident, metrics)}

## Confidence Assessment

**Overall Confidence:** {confidence}  
**Reasoning:** Analysis based on {len(logs)} log entries, {len(changes)} recent changes, {len(metrics)} metrics, and {len(past_incidents)} historical incidents. {self._explain_confidence_reasoning(logs, changes, metrics, past_incidents)}

---

**Report prepared by:** SRE Incident Analysis System  
**Next review date:** {(datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')}"""

        return sre_report
    
    def _analyze_logs_for_sre(self, logs: List) -> str:
        """Analyze logs for SRE report format"""
        if not logs:
            return "No critical logs available for analysis. Consider enhancing log collection and retention policies."
        
        error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
        warning_logs = [log for log in logs if log.get("level") == "WARN"]
        
        if error_logs:
            # Group errors by service and message pattern
            error_by_service = {}
            for log in error_logs:
                service = log.get('service', 'unknown')
                if service not in error_by_service:
                    error_by_service[service] = []
                error_by_service[service].append(log)
            
            analysis = f"Critical error patterns detected across {len(error_by_service)} services:\n\n"
            
            for service, service_logs in error_by_service.items():
                analysis += f"**{service}**: {len(service_logs)} critical errors\n"
                # Show the most recent critical error
                latest_error = service_logs[0]
                analysis += f"- {latest_error.get('level', 'ERROR')}: {latest_error.get('message', 'No message')}\n"
                analysis += f"- Timestamp: {latest_error.get('timestamp', 'Unknown')}\n"
                analysis += f"- Host: {latest_error.get('host', 'Unknown')}\n\n"
            
            if warning_logs:
                analysis += f"**Warning indicators**: {len(warning_logs)} warning-level entries detected, suggesting cascading effects or early warning signs.\n"
                # Include key warning that might be related
                for warning in warning_logs[:2]:
                    analysis += f"- {warning.get('service', 'unknown')}: {warning.get('message', 'No message')[:100]}\n"
            
            return analysis
        else:
            return f"Analyzed {len(logs)} log entries. No critical errors found, but {len(warning_logs)} warnings detected suggesting potential performance degradation or configuration issues."
    
    def _analyze_changes_for_sre(self, changes: List) -> str:
        """Analyze changes for SRE report format"""
        if not changes:
            return "No recent changes detected in the incident timeframe. This suggests the incident may be caused by external factors, resource exhaustion, or gradual system degradation."
        
        # Group changes by risk level and service
        high_risk_changes = [c for c in changes if c.get('risk_level', '').lower() == 'high']
        medium_risk_changes = [c for c in changes if c.get('risk_level', '').lower() == 'medium']
        
        analysis = f"Change correlation analysis identified {len(changes)} modifications in the incident timeframe:\n\n"
        
        if high_risk_changes:
            analysis += f"**High-risk changes ({len(high_risk_changes)}):**\n"
            for change in high_risk_changes[:3]:  # Show top 3 high risk
                analysis += f"- **{change.get('service', 'unknown')}**: {change.get('change_type', 'Unknown')} - {change.get('description', 'No description')[:150]}\n"
                analysis += f"  - Applied: {change.get('timestamp', 'Unknown time')}\n"
                analysis += f"  - Risk Level: {change.get('risk_level', 'Unknown')}\n\n"
        
        if medium_risk_changes:
            analysis += f"**Medium-risk changes ({len(medium_risk_changes)}):**\n"
            for change in medium_risk_changes[:2]:  # Show top 2 medium risk
                analysis += f"- **{change.get('service', 'unknown')}**: {change.get('change_type', 'Unknown')} - {change.get('description', 'No description')[:100]}\n"
        
        # Temporal correlation analysis
        analysis += f"\n**Temporal correlation**: Changes detected within incident window suggest potential causal relationship requiring investigation."
        
        return analysis
    
    def _analyze_metrics_for_sre(self, metrics: List) -> str:
        """Analyze metrics for SRE report format"""
        if not metrics:
            return "No anomalous metrics detected. Consider implementing additional monitoring coverage for the affected services."
        
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        warning_metrics = [m for m in metrics if m.get("status") == "WARNING"]
        
        analysis = f"Metrics analysis covering {len(metrics)} data points:\n\n"
        
        if critical_metrics:
            analysis += f"**Critical threshold breaches ({len(critical_metrics)}):**\n"
            # Group by service for better organization
            metrics_by_service = {}
            for metric in critical_metrics:
                service = metric.get('service', 'unknown')
                if service not in metrics_by_service:
                    metrics_by_service[service] = []
                metrics_by_service[service].append(metric)
            
            for service, service_metrics in metrics_by_service.items():
                analysis += f"- **{service}**:\n"
                for metric in service_metrics[:3]:  # Limit to 3 per service
                    analysis += f"  - {metric.get('metric_name', 'unknown')}: {metric.get('value', 'N/A')} (threshold: {metric.get('threshold', 'N/A')})\n"
                analysis += "\n"
        
        if warning_metrics:
            analysis += f"**Warning-level indicators ({len(warning_metrics)}):**\n"
            for metric in warning_metrics[:5]:  # Show top 5 warnings
                analysis += f"- {metric.get('service', 'unknown')}.{metric.get('metric_name', 'unknown')}: {metric.get('value', 'N/A')} (approaching threshold: {metric.get('threshold', 'N/A')})\n"
            analysis += "\n"
        
        if not critical_metrics and not warning_metrics:
            analysis += "**All metrics within normal parameters**, suggesting the incident is likely caused by:\n"
            analysis += "- Application-layer issues (code bugs, logic errors)\n"
            analysis += "- Configuration problems (timeouts, connection settings)\n"
            analysis += "- External dependency failures\n"
        
        return analysis
    
    def _analyze_historical_for_sre(self, past_incidents: List) -> str:
        """Analyze historical patterns for SRE report format"""
        if not past_incidents:
            return "No similar historical incidents found for pattern matching. This appears to be a novel failure mode requiring fresh investigation approaches."
        
        similar = past_incidents[0]
        return f"Found {len(past_incidents)} similar incidents. Most relevant: {similar.get('incident_id', 'unknown')} (Duration: {similar.get('duration_hours', 'N/A')}h). Root cause: {similar.get('root_cause', 'unknown')[:150]}. Resolution: {similar.get('resolution', 'unknown')[:150]}"
    
    def _extract_primary_hypothesis(self, root_cause: str) -> str:
        """Extract primary hypothesis title from root cause"""
        # Take first sentence or first 100 characters
        first_sentence = root_cause.split('.')[0] if '.' in root_cause else root_cause
        return first_sentence[:100] + ("..." if len(first_sentence) > 100 else "")
    
    def _format_evidence_for_h1(self, logs: List, changes: List, metrics: List) -> str:
        """Format evidence supporting primary hypothesis"""
        evidence = []
        
        if logs:
            error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
            if error_logs:
                evidence.append(f"- Log evidence: {len(error_logs)} critical errors indicating system failures")
        
        if changes:
            evidence.append(f"- Change correlation: Recent {changes[0].get('change_type', 'change')} to {changes[0].get('service', 'service')} within incident timeframe")
        
        if metrics:
            critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
            if critical_metrics:
                evidence.append(f"- Metric evidence: {critical_metrics[0].get('metric_name', 'metric')} threshold breach in {critical_metrics[0].get('service', 'service')}")
        
        return "\n".join(evidence) if evidence else "- Limited direct evidence available, hypothesis based on incident patterns"
    
    def _analyze_primary_hypothesis(self, logs: List, changes: List, metrics: List) -> str:
        """Analyze primary hypothesis with evidence"""
        analysis_parts = []
        
        if logs:
            error_logs = [log for log in logs if log.get("level") in ["ERROR", "FATAL", "CRITICAL"]]
            if error_logs:
                analysis_parts.append(f"Log analysis reveals {len(error_logs)} critical errors, indicating system-level failures.")
        
        if changes:
            analysis_parts.append(f"Temporal correlation with recent {changes[0].get('change_type', 'change')} suggests causal relationship.")
        
        if metrics:
            critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
            if critical_metrics:
                analysis_parts.append(f"Performance metrics confirm system degradation with {critical_metrics[0].get('metric_name', 'metric')} exceeding critical thresholds.")
        
        return " ".join(analysis_parts) if analysis_parts else "Analysis based on incident characteristics and system behavior patterns."
    
    def _format_evidence_for_h2(self, logs: List, changes: List, metrics: List) -> str:
        """Format evidence supporting secondary hypothesis"""
        evidence = []
        
        if changes and len(changes) > 1:
            evidence.append(f"- Additional changes: {len(changes)-1} other modifications in timeframe")
        
        warning_metrics = [m for m in metrics if m.get("status") == "WARNING"]
        if warning_metrics:
            evidence.append(f"- Warning indicators: {len(warning_metrics)} metrics approaching thresholds")
        
        if logs:
            warning_logs = [log for log in logs if log.get("level") == "WARNING"]
            if warning_logs:
                evidence.append(f"- Warning patterns: {len(warning_logs)} warning-level log entries")
        
        return "\n".join(evidence) if evidence else "- Secondary factors require additional investigation"
    
    def _analyze_secondary_factors(self, incident: Dict, logs: List, changes: List) -> str:
        """Analyze secondary contributing factors"""
        factors = []
        
        services = incident.get("impacted_services", "").split(',')
        if len(services) > 2:
            factors.append("Multi-service impact suggests cascading failure or shared dependency issues.")
        
        if changes and len(changes) > 1:
            factors.append("Multiple recent changes increase complexity and potential interaction effects.")
        
        if logs:
            warning_logs = [log for log in logs if log.get("level") == "WARNING"]
            if warning_logs:
                factors.append("Warning-level indicators suggest gradual system degradation contributing to incident.")
        
        return " ".join(factors) if factors else "Secondary contributing factors require deeper investigation to identify."
    
    def _generate_immediate_actions_sre(self, severity: str, root_cause: str, services: str) -> str:
        """Generate immediate actions in SRE format"""
        p1_actions = []
        p2_actions = []
        
        # P1 actions based on severity
        if severity.lower() == "critical":
            p1_actions.extend([
                "Activate incident response team and establish communication bridge",
                "Implement emergency traffic routing to healthy instances"
            ])
        
        # P1 actions based on root cause
        if "connection pool" in root_cause.lower():
            p1_actions.append("Increase database connection pool size immediately")
        elif "memory" in root_cause.lower():
            p1_actions.append("Restart affected services to clear memory pressure")
        elif "deployment" in root_cause.lower():
            p1_actions.append("Execute emergency rollback to previous stable version")
        else:
            p1_actions.append("Investigate and mitigate primary root cause")
        
        # P2 actions
        p2_actions.extend([
            "Implement enhanced monitoring for affected services",
            "Document incident timeline and communication log",
            "Verify system stability and performance metrics"
        ])
        
        p1_text = "\n".join(f"- {action}" for action in p1_actions)
        p2_text = "\n".join(f"- {action}" for action in p2_actions)
        
        return f"""**[P1] Critical Actions (0-30 minutes):**
{p1_text}

**[P2] Stabilization Actions (30-60 minutes):**
{p2_text}"""
    
    def _format_past_incident_correlations(self, past_incidents: List) -> str:
        """Format past incident correlations"""
        if not past_incidents:
            return "No historical correlations identified - this appears to be a novel failure pattern requiring fresh investigation approaches."
        
        correlations = []
        for incident in past_incidents[:2]:
            incident_id = incident.get('incident_id', 'Unknown')
            root_cause = incident.get('root_cause', 'Unknown')
            resolution = incident.get('resolution', 'Unknown')
            duration = incident.get('duration_hours', 'N/A')
            
            correlations.append(f"**{incident_id}** (Duration: {duration}h)")
            correlations.append(f"- Root Cause: {root_cause}")
            correlations.append(f"- Resolution: {resolution}")
            correlations.append("")
        
        return "\n".join(correlations)
    
    def _generate_short_term_actions(self, severity: str, root_cause: str) -> str:
        """Generate short-term actions"""
        actions = [
            "- Implement comprehensive monitoring for early detection of similar issues",
            "- Review and update incident response procedures based on this event",
            "- Conduct technical review of affected systems and configurations"
        ]
        
        if "connection" in root_cause.lower():
            actions.append("- Optimize connection pooling and timeout configurations")
        if "memory" in root_cause.lower():
            actions.append("- Implement memory usage monitoring and automated alerts")
        if "deployment" in root_cause.lower():
            actions.append("- Enhance deployment validation and rollback procedures")
        
        return "\n".join(actions)
    
    def _generate_long_term_actions(self, incident: Dict, metrics: List) -> str:
        """Generate long-term actions"""
        actions = [
            "- Conduct architectural review to eliminate single points of failure",
            "- Implement chaos engineering practices to improve system resilience",
            "- Enhance automated testing and deployment validation"
        ]
        
        services = incident.get("impacted_services", "").split(',')
        if len(services) > 2:
            actions.append("- Review service dependencies and implement circuit breakers")
        
        critical_metrics = [m for m in metrics if m.get("status") == "CRITICAL"]
        if critical_metrics:
            actions.append("- Implement predictive alerting based on metric trends")
        
        return "\n".join(actions)
    
    def _assess_recurrence_risk(self, logs: List, changes: List, metrics: List) -> Dict[str, str]:
        """Assess risk of incident recurrence"""
        risk_score = 0
        
        if not logs:
            risk_score += 1  # No logs means limited visibility
        if changes:
            risk_score += 1  # Recent changes increase risk
        if metrics and len([m for m in metrics if m.get("status") == "CRITICAL"]) > 1:
            risk_score += 1  # Multiple critical metrics
        
        if risk_score >= 2:
            likelihood = "High"
        elif risk_score == 1:
            likelihood = "Medium"
        else:
            likelihood = "Low"
        
        return {"likelihood": likelihood}
    
    def _assess_business_impact(self, incident: Dict, metrics: List) -> str:
        """Assess business impact"""
        severity = incident.get("severity", "Medium")
        affected_users = incident.get("affected_users", 0)
        revenue_impact = incident.get("revenue_impact", 0)
        
        impact_parts = [f"{severity} severity incident"]
        
        if affected_users > 0:
            impact_parts.append(f"{affected_users:,} users affected")
        
        if revenue_impact > 0:
            impact_parts.append(f"${revenue_impact:,} estimated revenue impact")
        
        return ". ".join(impact_parts)
    
    def _format_risk_factors(self, incident: Dict, metrics: List) -> str:
        """Format risk factors"""
        risks = []
        
        services = incident.get("impacted_services", "").split(',')
        if len(services) > 2:
            risks.append("- Cross-service dependencies create cascading failure risk")
        
        warning_metrics = [m for m in metrics if m.get("status") == "WARNING"]
        if warning_metrics:
            risks.append(f"- {len(warning_metrics)} systems showing warning-level performance")
        
        if "timeout" in incident.get("description", "").lower():
            risks.append("- Timeout issues suggest underlying resource or network problems")
        
        return "\n".join(risks) if risks else "- Standard operational risks apply"
    
    def _explain_confidence_reasoning(self, logs: List, changes: List, metrics: List, past_incidents: List) -> str:
        """Explain confidence reasoning"""
        evidence_count = sum([bool(logs), bool(changes), bool(metrics), bool(past_incidents)])
        
        if evidence_count >= 3:
            return "Strong evidence correlation across multiple data sources provides high confidence in analysis."
        elif evidence_count == 2:
            return "Moderate evidence correlation provides reasonable confidence, additional investigation recommended."
        else:
            return "Limited evidence available, confidence is low and manual investigation is strongly recommended."
    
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