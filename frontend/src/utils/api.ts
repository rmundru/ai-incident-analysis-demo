import axios from 'axios';
import { Incident, IncidentList, Team, AIAnalysisResult, CreateIncidentData, UpdateIncidentData } from '../types/incident';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const incidentApi = {
  // Get all incidents
  getIncidents: async (skip = 0, limit = 20): Promise<IncidentList> => {
    const response = await api.get(`/api/incidents?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  // Get single incident
  getIncident: async (id: number): Promise<Incident> => {
    const response = await api.get(`/api/incidents/${id}`);
    return response.data;
  },

  // Create incident
  createIncident: async (data: CreateIncidentData): Promise<Incident> => {
    const response = await api.post('/api/incidents', data);
    return response.data;
  },

  // Update incident
  updateIncident: async (id: number, data: UpdateIncidentData): Promise<Incident> => {
    const response = await api.put(`/api/incidents/${id}`, data);
    return response.data;
  },

  // Analyze incident
  analyzeIncident: async (id: number): Promise<AIAnalysisResult> => {
    const response = await api.post(`/api/incidents/${id}/analyze`);
    return response.data;
  },

  // Stream incident analysis with progress
  analyzeIncidentStream: (id: number, onProgress: (data: any) => void, onComplete: (result: AIAnalysisResult) => void, onError: (error: string) => void) => {
    const eventSource = new EventSource(`${API_BASE_URL}/api/incidents/${id}/analyze-stream`);
    
    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        if (data.type === 'result') {
          onComplete(data.data);
          eventSource.close();
        } else if (data.type === 'error') {
          onError(data.data);
          eventSource.close();
        } else {
          // Progress update
          onProgress(data);
        }
      } catch (error) {
        onError('Failed to parse progress data');
        eventSource.close();
      }
    };
    
    eventSource.onerror = () => {
      onError('Connection error during analysis');
      eventSource.close();
    };
    
    return eventSource;
  },

  // Add update to incident
  addUpdate: async (id: number, updateText: string, user: string) => {
    const response = await api.post(`/api/incidents/${id}/updates`, null, {
      params: { update_text: updateText, user }
    });
    return response.data;
  },

  // Download RCA document
  downloadRCA: async (id: number): Promise<Blob> => {
    const response = await api.get(`/api/incidents/${id}/rca`, {
      responseType: 'blob'
    });
    return response.data;
  },

  // Download Post-Mortem document
  downloadPostMortem: async (id: number): Promise<Blob> => {
    const response = await api.get(`/api/incidents/${id}/postmortem`, {
      responseType: 'blob'
    });
    return response.data;
  }
};

export const teamsApi = {
  // Get all teams
  getTeams: async (): Promise<Team[]> => {
    const response = await api.get('/api/teams');
    return response.data;
  }
};

export default api;