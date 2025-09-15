import axios from 'axios';
import { Incident, IncidentList, Team, AIAnalysisResult, CreateIncidentData } from '../types/incident';

const API_BASE_URL = 'http://localhost:8001';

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
  updateIncident: async (id: number, data: Partial<Incident>): Promise<Incident> => {
    const response = await api.put(`/api/incidents/${id}`, data);
    return response.data;
  },

  // Analyze incident
  analyzeIncident: async (id: number): Promise<AIAnalysisResult> => {
    const response = await api.post(`/api/incidents/${id}/analyze`);
    return response.data;
  },

  // Download RCA document
  downloadRCA: async (id: number): Promise<Blob> => {
    const response = await api.get(`/api/incidents/${id}/rca-document`, {
      responseType: 'blob'
    });
    return response.data;
  },

  // Download Post-Mortem document
  downloadPostMortem: async (id: number): Promise<Blob> => {
    const response = await api.get(`/api/incidents/${id}/postmortem-document`, {
      responseType: 'blob'
    });
    return response.data;
  },

  // Add update to incident
  addUpdate: async (id: number, updateText: string, user: string) => {
    const response = await api.post(`/api/incidents/${id}/updates`, null, {
      params: { update_text: updateText, user }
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