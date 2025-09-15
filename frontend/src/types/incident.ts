export interface Team {
  id: number;
  name: string;
  description?: string;
}

export interface IncidentUpdate {
  id: number;
  update_text: string;
  user: string;
  timestamp: string;
}

export interface Incident {
  id: number;
  incident_id: string;
  title: string;
  description: string;
  status: 'Open' | 'In Progress' | 'Resolved' | 'Closed';
  priority: 'Critical' | 'High' | 'Medium' | 'Low';
  assigned_team_id?: number;
  assignee?: string;
  affected_systems?: string;
  impact_assessment?: string;
  resolution_steps?: string;
  created_at: string;
  updated_at: string;
  team?: Team;
  updates: IncidentUpdate[];
}

export interface IncidentList {
  incidents: Incident[];
  total: number;
  page: number;
  per_page: number;
}

export interface EvidenceSummary {
  log_analysis: string;
  change_correlation: string;
  metric_analysis: string;
  historical_pattern: string;
}

export interface ConfidenceAssessment {
  level: string;
  reasoning: string;
}

export interface PastIncident {
  incident_id: string;
  similarity_score: number;
  services_affected: string;
  root_cause: string;
  resolution: string;
  duration_hours: number;
}

export interface DataSourcesUsed {
  logs_count: number;
  changes_count: number;
  metrics_count: number;
  similar_incidents_count: number;
}

export interface AIAnalysisResult {
  root_cause_hypothesis: string;
  evidence_summary: EvidenceSummary;
  technical_findings: string[];
  immediate_actions: string[];
  preventive_measures: string[];
  confidence_assessment: ConfidenceAssessment;
  estimated_resolution_time: string;
  past_incidents?: PastIncident[];
  data_sources_used?: DataSourcesUsed;
  _cached?: boolean;
  
  // New SRE report format
  sre_incident_report?: string;
  
  // Legacy fields for backward compatibility
  potential_causes?: string[];
  suggested_actions?: string[];
  severity_assessment?: string;
}

export interface CreateIncidentData {
  title: string;
  description: string;
  priority: string;
  assigned_team_id?: number;
  assignee?: string;
  affected_systems?: string;
  impact_assessment?: string;
}

export interface UpdateIncidentData {
  status?: 'Open' | 'In Progress' | 'Resolved' | 'Closed';
  title?: string;
  description?: string;
  priority?: 'Critical' | 'High' | 'Medium' | 'Low';
  assignee?: string;
  affected_systems?: string;
  impact_assessment?: string;
  resolution_steps?: string;
}