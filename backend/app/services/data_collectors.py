"""
Enhanced Data Collection Tools for Incident Analysis
Wraps CSV files with intelligent time-based and service-based filtering
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import os
from pathlib import Path

class DataCollectors:
    """Enhanced data collectors with time-window and service-based filtering"""
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            # Default to data directory relative to this file
            current_dir = Path(__file__).parent.parent.parent
            self.data_dir = current_dir / "data"
        else:
            self.data_dir = Path(data_dir)
    
    def collect_logs_for_incident(
        self, 
        services: List[str], 
        incident_timestamp: str, 
        time_window_minutes: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Collect logs for specified services within time window around incident
        
        Args:
            services: List of service names to filter for
            incident_timestamp: ISO timestamp of incident occurrence  
            time_window_minutes: Minutes before/after incident to collect logs
        
        Returns:
            List of log entries with temporal and service correlation
        """
        try:
            # Load logs data
            logs_df = pd.read_csv(self.data_dir / "logs.csv")
            
            # Parse incident timestamp
            incident_time = pd.to_datetime(incident_timestamp)
            
            # Calculate time window
            start_time = incident_time - timedelta(minutes=time_window_minutes)
            end_time = incident_time + timedelta(minutes=time_window_minutes)
            
            # Convert log timestamps
            logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'])
            
            # Filter by time window
            time_filtered = logs_df[
                (logs_df['timestamp'] >= start_time) & 
                (logs_df['timestamp'] <= end_time)
            ]
            
            # Filter by services (if specified)
            if services:
                service_filtered = time_filtered[
                    time_filtered['service'].isin(services)
                ]
            else:
                service_filtered = time_filtered
            
            # Prioritize ERROR/FATAL logs
            error_logs = service_filtered[
                service_filtered['level'].isin(['ERROR', 'FATAL', 'CRITICAL'])
            ]
            warn_logs = service_filtered[
                service_filtered['level'] == 'WARN'
            ]
            info_logs = service_filtered[
                service_filtered['level'] == 'INFO'
            ]
            
            # Combine with priority (errors first)
            prioritized_logs = pd.concat([error_logs, warn_logs, info_logs])
            
            # Add time correlation metadata
            result_logs = []
            for _, log in prioritized_logs.iterrows():
                log_dict = log.to_dict()
                
                # Add temporal correlation info
                time_diff = (pd.to_datetime(log['timestamp']) - incident_time).total_seconds()
                log_dict['time_offset_from_incident'] = int(time_diff)
                log_dict['temporal_relevance'] = self._calculate_temporal_relevance(time_diff, time_window_minutes)
                
                result_logs.append(log_dict)
            
            print(f"📋 Collected {len(result_logs)} logs for services {services} within {time_window_minutes}min window")
            print(f"   - {len(error_logs)} ERROR/FATAL logs")
            print(f"   - {len(warn_logs)} WARNING logs") 
            print(f"   - {len(info_logs)} INFO logs")
            
            return result_logs[:50]  # Limit to 50 most relevant logs
            
        except Exception as e:
            print(f"❌ Error collecting logs: {e}")
            return []
    
    def collect_metrics_for_incident(
        self,
        services: List[str],
        incident_timestamp: str,
        time_window_minutes: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Collect metrics for specified services showing anomalies around incident time
        
        Args:
            services: List of service names to collect metrics for
            incident_timestamp: ISO timestamp of incident occurrence
            time_window_minutes: Minutes before/after incident to collect metrics
        
        Returns:
            List of metrics with anomaly detection and threshold analysis
        """
        try:
            # Load metrics data
            metrics_df = pd.read_csv(self.data_dir / "metrics.csv")
            
            # Parse incident timestamp
            incident_time = pd.to_datetime(incident_timestamp)
            
            # Calculate time window
            start_time = incident_time - timedelta(minutes=time_window_minutes)
            end_time = incident_time + timedelta(minutes=time_window_minutes)
            
            # Convert metric timestamps
            metrics_df['timestamp'] = pd.to_datetime(metrics_df['timestamp'])
            
            # Filter by time window
            time_filtered = metrics_df[
                (metrics_df['timestamp'] >= start_time) & 
                (metrics_df['timestamp'] <= end_time)
            ]
            
            # Filter by services (if specified)
            if services:
                service_filtered = time_filtered[
                    time_filtered['service'].isin(services)
                ]
            else:
                service_filtered = time_filtered
            
            # Prioritize CRITICAL and WARNING metrics
            critical_metrics = service_filtered[service_filtered['status'] == 'CRITICAL']
            warning_metrics = service_filtered[service_filtered['status'] == 'WARNING']
            normal_metrics = service_filtered[service_filtered['status'] == 'OK']
            
            # Combine with priority
            prioritized_metrics = pd.concat([critical_metrics, warning_metrics, normal_metrics])
            
            # Add analysis metadata
            result_metrics = []
            for _, metric in prioritized_metrics.iterrows():
                metric_dict = metric.to_dict()
                
                # Add temporal correlation
                time_diff = (pd.to_datetime(metric['timestamp']) - incident_time).total_seconds()
                metric_dict['time_offset_from_incident'] = int(time_diff)
                metric_dict['temporal_relevance'] = self._calculate_temporal_relevance(time_diff, time_window_minutes)
                
                # Add threshold analysis
                if pd.notna(metric['threshold']) and pd.notna(metric['value']):
                    threshold_ratio = float(metric['value']) / float(metric['threshold'])
                    metric_dict['threshold_breach_ratio'] = round(threshold_ratio, 2)
                    metric_dict['severity_indicator'] = self._calculate_severity_indicator(threshold_ratio)
                
                result_metrics.append(metric_dict)
            
            print(f"📊 Collected {len(result_metrics)} metrics for services {services} within {time_window_minutes}min window")
            print(f"   - {len(critical_metrics)} CRITICAL metrics")
            print(f"   - {len(warning_metrics)} WARNING metrics")
            
            return result_metrics[:30]  # Limit to 30 most relevant metrics
            
        except Exception as e:
            print(f"❌ Error collecting metrics: {e}")
            return []
    
    def collect_recent_changes(
        self,
        services: List[str],
        incident_timestamp: str, 
        lookback_hours: int = 48
    ) -> List[Dict[str, Any]]:
        """
        Collect recent changes deployed before incident that could be correlated
        
        Args:
            services: List of service names to check for changes
            incident_timestamp: ISO timestamp of incident occurrence
            lookback_hours: Hours before incident to look for changes
        
        Returns:
            List of changes with risk assessment and temporal correlation
        """
        try:
            # Load change records
            changes_df = pd.read_csv(self.data_dir / "change_control.csv")
            
            # Parse incident timestamp  
            incident_time = pd.to_datetime(incident_timestamp)
            
            # Calculate lookback window
            lookback_start = incident_time - timedelta(hours=lookback_hours)
            
            # Convert change timestamps
            changes_df['timestamp'] = pd.to_datetime(changes_df['timestamp'])
            
            # Filter by time window (changes before incident)
            time_filtered = changes_df[
                (changes_df['timestamp'] >= lookback_start) & 
                (changes_df['timestamp'] <= incident_time)
            ]
            
            # Filter by services (if specified)
            if services:
                service_filtered = time_filtered[
                    time_filtered['service'].isin(services)
                ]
            else:
                service_filtered = time_filtered
            
            # Sort by risk level and recency
            risk_priority = {'High': 3, 'Medium': 2, 'Low': 1}
            service_filtered['risk_score'] = service_filtered['risk_level'].map(risk_priority)
            service_filtered = service_filtered.sort_values(['risk_score', 'timestamp'], ascending=[False, False])
            
            # Add correlation analysis
            result_changes = []
            for _, change in service_filtered.iterrows():
                change_dict = change.to_dict()
                
                # Add temporal correlation
                time_diff = (incident_time - pd.to_datetime(change['timestamp'])).total_seconds()
                change_dict['hours_before_incident'] = round(time_diff / 3600, 1)
                change_dict['correlation_likelihood'] = self._calculate_change_correlation(time_diff, change['risk_level'])
                
                result_changes.append(change_dict)
            
            print(f"🔄 Collected {len(result_changes)} recent changes for services {services} within {lookback_hours}h lookback")
            
            return result_changes[:10]  # Limit to 10 most relevant changes
            
        except Exception as e:
            print(f"❌ Error collecting changes: {e}")
            return []
    
    def get_incident_context(self, incident_id: str) -> Dict[str, Any]:
        """
        Extract incident context including affected services, timestamp, and impact
        
        Args:
            incident_id: The incident identifier
            
        Returns:
            Dictionary with parsed incident context for data collection
        """
        try:
            # Load incident details
            incidents_df = pd.read_csv(self.data_dir / "incident_details.csv")
            
            # Find the specific incident
            incident_row = incidents_df[incidents_df['incident_id'] == incident_id]
            
            if incident_row.empty:
                print(f"⚠️ Incident {incident_id} not found")
                return {}
            
            incident = incident_row.iloc[0]
            
            # Parse affected services
            services_str = incident.get('affected_services', '')
            if pd.isna(services_str) or services_str == '':
                affected_services = []
            else:
                affected_services = [s.strip() for s in services_str.split(',') if s.strip()]
            
            context = {
                'incident_id': incident_id,
                'timestamp': incident.get('incident_time'),
                'affected_services': affected_services,
                'severity': incident.get('severity'),
                'description': incident.get('description'),
                'impact_scope': len(affected_services)
            }
            
            print(f"🎯 Incident context: {affected_services} services affected at {context['timestamp']}")
            
            return context
            
        except Exception as e:
            print(f"❌ Error getting incident context: {e}")
            return {}
    
    def _calculate_temporal_relevance(self, time_diff_seconds: float, window_minutes: int) -> str:
        """Calculate how temporally relevant a log/metric is to the incident"""
        window_seconds = window_minutes * 60
        abs_diff = abs(time_diff_seconds)
        
        if abs_diff <= window_seconds * 0.1:  # Within 10% of window
            return "HIGH"
        elif abs_diff <= window_seconds * 0.5:  # Within 50% of window  
            return "MEDIUM"
        else:
            return "LOW"
    
    def _calculate_severity_indicator(self, threshold_ratio: float) -> str:
        """Calculate severity based on how much threshold is breached"""
        if threshold_ratio >= 2.0:
            return "SEVERE"
        elif threshold_ratio >= 1.5:
            return "HIGH"
        elif threshold_ratio >= 1.0:
            return "MODERATE"
        else:
            return "NORMAL"
    
    def _calculate_change_correlation(self, time_diff_seconds: float, risk_level: str) -> str:
        """Calculate likelihood that a change correlates with incident"""
        hours_diff = time_diff_seconds / 3600
        
        # Recent high-risk changes are more likely to correlate
        if risk_level == "High" and hours_diff <= 24:
            return "HIGH"
        elif risk_level == "Medium" and hours_diff <= 12:
            return "MEDIUM"
        elif hours_diff <= 6:  # Any change within 6 hours
            return "MEDIUM"
        else:
            return "LOW"
    
    def collect_similar_past_incidents(
        self,
        services: List[str],
        incident_description: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Collect similar closed incidents with resolution details for pattern analysis
        
        Args:
            services: List of affected service names
            incident_description: Current incident description for similarity matching
            max_results: Maximum number of past incidents to return
        
        Returns:
            List of closed incidents with detailed resolution information
        """
        try:
            # Load past incidents data
            incidents_df = pd.read_csv(self.data_dir / "past_incidents.csv")
            
            # Filter only closed incidents with resolution details
            closed_incidents = incidents_df[incidents_df['status'] == 'Closed'].copy()
            
            if closed_incidents.empty:
                print("📚 No closed incidents found for pattern analysis")
                return []
            
            # Calculate similarity scores based on affected services
            similar_incidents = []
            
            for _, incident in closed_incidents.iterrows():
                incident_dict = incident.to_dict()
                
                # Parse affected services from the past incident
                past_services = incident_dict.get('services_affected', '')
                if pd.isna(past_services):
                    past_services_list = []
                else:
                    past_services_list = [s.strip() for s in past_services.split(',') if s.strip()]
                
                # Calculate service overlap similarity
                if services and past_services_list:
                    service_overlap = len(set(services) & set(past_services_list))
                    total_services = len(set(services) | set(past_services_list))
                    similarity_score = service_overlap / total_services if total_services > 0 else 0
                else:
                    similarity_score = 0
                
                # Add keyword similarity (simple approach for demo)
                description_keywords = set(incident_description.lower().split())
                past_title_keywords = set(incident_dict.get('title', '').lower().split())
                past_cause_keywords = set(incident_dict.get('root_cause', '').lower().split())
                
                keyword_overlap = len(description_keywords & (past_title_keywords | past_cause_keywords))
                keyword_similarity = keyword_overlap / len(description_keywords) if description_keywords else 0
                
                # Combined similarity score (weighted: 70% service, 30% keywords)
                combined_similarity = (similarity_score * 0.7) + (keyword_similarity * 0.3)
                
                # Add enhanced metadata for analysis
                incident_dict['similarity_score'] = round(combined_similarity, 3)
                incident_dict['service_overlap_count'] = len(set(services) & set(past_services_list)) if services else 0
                incident_dict['keyword_matches'] = keyword_overlap
                incident_dict['resolution_complexity'] = self._assess_resolution_complexity(incident_dict)
                
                similar_incidents.append(incident_dict)
            
            # Sort by similarity score and return top results
            similar_incidents.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            # Filter incidents with meaningful similarity (>0.1) and return top results
            relevant_incidents = [inc for inc in similar_incidents if inc['similarity_score'] > 0.1][:max_results]
            
            print(f"📚 Found {len(relevant_incidents)} similar closed incidents with resolution details")
            for inc in relevant_incidents[:3]:
                print(f"   - {inc['incident_id']}: {inc['similarity_score']:.1%} similarity, {inc['duration_hours']}h resolution")
            
            return relevant_incidents
            
        except Exception as e:
            print(f"❌ Error collecting past incidents: {e}")
            return []
    
    def _assess_resolution_complexity(self, incident: Dict[str, Any]) -> str:
        """Assess the complexity of the incident resolution"""
        duration = incident.get('duration_hours', 0)
        resolution_steps = incident.get('resolution_steps', '')
        
        if duration > 8:
            return "HIGH"
        elif duration > 3:
            return "MEDIUM"
        else:
            return "LOW"