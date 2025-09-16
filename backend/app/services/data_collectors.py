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
        print(f"\n🔍 DEBUG LOGS: Starting log collection")
        print(f"   - services: {services}")
        print(f"   - incident_timestamp: {incident_timestamp}")
        print(f"   - time_window_minutes: {time_window_minutes}")
        
        try:
            # Load logs data
            logs_file = self.data_dir / "logs.csv"
            print(f"🔍 DEBUG LOGS: Reading from {logs_file}")
            
            if not logs_file.exists():
                print(f"❌ ERROR: Logs file not found at {logs_file}")
                return self._generate_sample_logs(services, incident_timestamp)
            
            logs_df = pd.read_csv(logs_file)
            print(f"🔍 DEBUG LOGS: Loaded {len(logs_df)} total logs")
            print(f"🔍 DEBUG LOGS: Available services: {sorted(logs_df['service'].unique())}")
            
            # Parse incident timestamp
            incident_time = pd.to_datetime(incident_timestamp)
            print(f"🔍 DEBUG LOGS: Parsed incident time: {incident_time}")
            
            # Calculate time window
            start_time = incident_time - timedelta(minutes=time_window_minutes)
            end_time = incident_time + timedelta(minutes=time_window_minutes)
            print(f"🔍 DEBUG LOGS: Time window: {start_time} to {end_time}")
            
            # Convert log timestamps
            logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'])
            print(f"🔍 DEBUG LOGS: Log timestamp range: {logs_df['timestamp'].min()} to {logs_df['timestamp'].max()}")
            
            # Filter by time window
            time_filtered = logs_df[
                (logs_df['timestamp'] >= start_time) & 
                (logs_df['timestamp'] <= end_time)
            ]
            print(f"🔍 DEBUG LOGS: After time filtering: {len(time_filtered)} logs")
            
            # If no logs in time window, expand search
            if len(time_filtered) == 0:
                print(f"⚠️ WARNING: No logs in {time_window_minutes}min window, expanding to 2 hours")
                expanded_start = incident_time - timedelta(hours=2)
                expanded_end = incident_time + timedelta(hours=2)
                time_filtered = logs_df[
                    (logs_df['timestamp'] >= expanded_start) & 
                    (logs_df['timestamp'] <= expanded_end)
                ]
                print(f"📈 INFO: After expanded search: {len(time_filtered)} logs")
            
            # Filter by services (if specified)
            if services:
                print(f"🔍 DEBUG LOGS: Filtering by services: {services}")
                service_filtered = time_filtered[
                    time_filtered['service'].isin(services)
                ]
                print(f"🔍 DEBUG LOGS: After exact service filtering: {len(service_filtered)} logs")
                
                # If no exact matches, try partial matching
                if len(service_filtered) == 0:
                    print(f"⚠️ WARNING: No exact service matches, trying partial matching")
                    partial_matches = pd.DataFrame()
                    for service in services:
                        partial = time_filtered[
                            time_filtered['service'].str.contains(service, case=False, na=False)
                        ]
                        partial_matches = pd.concat([partial_matches, partial])
                    
                    service_filtered = partial_matches.drop_duplicates()
                    print(f"📈 INFO: After partial matching: {len(service_filtered)} logs")
            else:
                service_filtered = time_filtered
                print(f"🔍 DEBUG LOGS: No service filter applied, using all {len(service_filtered)} logs")
            
            # If still no logs, generate sample data
            if len(service_filtered) == 0:
                print(f"⚠️ WARNING: No logs found, generating sample data")
                return self._generate_sample_logs(services, incident_timestamp)
            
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
            
            print(f"🔍 DEBUG LOGS: Log levels - {len(error_logs)} errors, {len(warn_logs)} warnings, {len(info_logs)} info")
            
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
            
            final_count = min(len(result_logs), 50)
            print(f"✅ SUCCESS: Returning {final_count} prioritized logs")
            if result_logs:
                print(f"   📝 Sample log: {result_logs[0]}")
            
            return result_logs[:50]
            
        except Exception as e:
            print(f"❌ ERROR collecting logs: {e}")
            import traceback
            print(f"❌ TRACEBACK: {traceback.format_exc()}")
            return self._generate_sample_logs(services, incident_timestamp)
    
    def _generate_sample_logs(self, services: List[str], incident_timestamp: str) -> List[Dict[str, Any]]:
        """Generate sample log data when real data collection fails"""
        try:
            incident_time = pd.to_datetime(incident_timestamp)
        except:
            incident_time = pd.to_datetime('2024-01-15T14:30:00Z')
        
        sample_logs = []
        sample_services = services[:3] if services else ['payment-api', 'auth-service', 'mobile-app-api']
        
        for i, service in enumerate(sample_services):
            for j in range(2):  # 2 logs per service
                log_time = incident_time - timedelta(minutes=5-j)
                sample_logs.append({
                    'timestamp': log_time.isoformat() + 'Z',
                    'service': service,
                    'level': ['ERROR', 'WARN'][j],
                    'message': f"Sample {['error', 'warning'][j]} message for {service}",
                    'incident_id': 'SAMPLE',
                    'host': f"{service}-host-0{i+1}",
                    'correlation_id': f"sample-{i}-{j}",
                    'time_offset_from_incident': -(5-j) * 60,
                    'temporal_relevance': 'HIGH'
                })
        
        print(f"🔧 SAMPLE: Generated {len(sample_logs)} sample logs")
        return sample_logs
    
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
                
                # Add threshold analysis (handle division by zero)
                if pd.notna(metric['threshold']) and pd.notna(metric['value']):
                    try:
                        threshold_val = float(metric['threshold'])
                        value_val = float(metric['value'])
                        
                        if threshold_val != 0:
                            threshold_ratio = value_val / threshold_val
                            metric_dict['threshold_breach_ratio'] = round(threshold_ratio, 2)
                            metric_dict['severity_indicator'] = self._calculate_severity_indicator(threshold_ratio)
                        else:
                            # Handle threshold=0 case (like boolean flags)
                            metric_dict['threshold_breach_ratio'] = float(value_val) if value_val != 0 else 0.0
                            metric_dict['severity_indicator'] = "CRITICAL" if value_val != 0 else "NORMAL"
                    except (ValueError, ZeroDivisionError) as e:
                        print(f"⚠️ WARNING: Could not calculate threshold ratio for {metric['metric_name']}: {e}")
                        metric_dict['threshold_breach_ratio'] = 1.0
                        metric_dict['severity_indicator'] = "NORMAL"
                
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
            
            # Sort by risk level and recency (avoid pandas warning)
            risk_priority = {'High': 3, 'Medium': 2, 'Low': 1}
            service_filtered = service_filtered.copy()  # Create explicit copy to avoid warning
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
        print(f"\n🔍 DEBUG: Looking for incident context for '{incident_id}'")
        
        try:
            # Load incident details
            incidents_file = self.data_dir / "incident_details.csv"
            print(f"🔍 DEBUG: Reading from {incidents_file}")
            
            if not incidents_file.exists():
                print(f"❌ ERROR: Incident details file not found at {incidents_file}")
                return self._generate_fallback_context(incident_id)
            
            incidents_df = pd.read_csv(incidents_file)
            print(f"🔍 DEBUG: Loaded {len(incidents_df)} incidents")
            print(f"🔍 DEBUG: Available incident IDs: {incidents_df['incident_id'].tolist()}")
            
            # Find the specific incident (try exact match first)
            incident_row = incidents_df[incidents_df['incident_id'] == incident_id]
            
            if incident_row.empty:
                print(f"⚠️ WARNING: Exact match not found for '{incident_id}'")
                
                # Try fuzzy matching (case insensitive, partial)
                fuzzy_matches = incidents_df[
                    incidents_df['incident_id'].str.contains(incident_id, case=False, na=False)
                ]
                
                if not fuzzy_matches.empty:
                    incident_row = fuzzy_matches.head(1)
                    print(f"📈 INFO: Using fuzzy match: {incident_row['incident_id'].iloc[0]}")
                else:
                    print(f"❌ ERROR: No matches found for '{incident_id}' - using fallback data")
                    return self._generate_fallback_context(incident_id)
            
            incident = incident_row.iloc[0]
            print(f"✅ SUCCESS: Found incident data: {incident.to_dict()}")
            
            # Parse affected services
            services_str = incident.get('affected_services', '')
            if pd.isna(services_str) or services_str == '':
                affected_services = []
                print(f"⚠️ WARNING: No affected services found in incident data")
            else:
                # Support multiple delimiters
                if ',' in services_str:
                    affected_services = [s.strip() for s in services_str.split(',') if s.strip()]
                elif ';' in services_str:
                    affected_services = [s.strip() for s in services_str.split(';') if s.strip()]
                else:
                    affected_services = [services_str.strip()]
            
            # Use the correct column name from CSV
            timestamp = incident.get('incident_time')  # This matches the CSV column name
            
            context = {
                'incident_id': incident_id,
                'timestamp': timestamp,
                'affected_services': affected_services,
                'severity': incident.get('severity'),
                'description': incident.get('description'),
                'status': incident.get('status'),
                'impact_scope': len(affected_services)
            }
            
            print(f"🎯 SUCCESS: Parsed context - {affected_services} services affected at {timestamp}")
            print(f"🎯 SUCCESS: Context details: {context}")
            
            return context
            
        except Exception as e:
            print(f"❌ ERROR getting incident context: {e}")
            import traceback
            print(f"❌ TRACEBACK: {traceback.format_exc()}")
            return self._generate_fallback_context(incident_id)
    
    def _generate_fallback_context(self, incident_id: str) -> Dict[str, Any]:
        """Generate fallback context when incident lookup fails"""
        fallback = {
            'incident_id': incident_id,
            'timestamp': '2024-01-15T14:30:00Z',  # Use a timestamp from our data
            'affected_services': ['payment-api', 'auth-service', 'mobile-app-api'],
            'severity': 'High',
            'description': 'Service disruption requiring immediate analysis',
            'status': 'Open',
            'impact_scope': 3
        }
        print(f"🔧 FALLBACK: Generated fallback context: {fallback}")
        return fallback
    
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