import axios from 'axios';
import { Incident, IncidentList, Team, AIAnalysisResult, CreateIncidentData, UpdateIncidentData } from '../types/incident';

const API_BASE_URL = 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 second timeout for API calls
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
  analyzeIncident: async (id: number, forceRegenerate: boolean = false): Promise<AIAnalysisResult> => {
    try {
      const response = await api.post(`/api/incidents/${id}/analyze`, null, {
        params: { force_regenerate: forceRegenerate },
        timeout: 120000, // 2 minute timeout for analysis calls
      });
      return response.data;
    } catch (error: any) {
      console.error('Analysis API error:', error);
      // Add more detailed error information
      if (error.response) {
        console.error('Response status:', error.response.status);
        console.error('Response data:', error.response.data);
      } else if (error.request) {
        console.error('No response received:', error.request);
      } else {
        console.error('Request setup error:', error.message);
      }
      throw error;
    }
  },

  // Get cached analysis result (faster, no LLM call)
  getCachedAnalysis: async (id: number): Promise<AIAnalysisResult | null> => {
    try {
      const response = await api.get(`/api/incidents/${id}/analysis`);
      return response.data;
    } catch (error: any) {
      if (error.response?.status === 404) {
        return null; // No cached analysis found
      }
      throw error;
    }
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
    
    eventSource.onerror = (event) => {
      console.error('EventSource error:', event);
      console.error('EventSource readyState:', eventSource.readyState);
      
      let errorMessage = 'Connection error during analysis';
      
      // Provide more specific error based on readyState
      switch (eventSource.readyState) {
        case EventSource.CONNECTING:
          errorMessage = 'Failed to connect to analysis stream';
          break;
        case EventSource.CLOSED:
          errorMessage = 'Analysis stream connection closed unexpectedly';
          break;
        default:
          errorMessage = 'Analysis stream connection error';
      }
      
      onError(errorMessage);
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
  },

  // Download SRE Analysis document
  downloadSREAnalysis: async (id: number): Promise<Blob> => {
    const response = await api.get(`/api/incidents/${id}/sre-analysis`, {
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