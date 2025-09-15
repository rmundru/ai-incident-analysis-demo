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

export interface AIAnalysisResult {
  potential_causes: string[];
  suggested_actions: string[];
  severity_assessment: string;
  estimated_resolution_time: string;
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