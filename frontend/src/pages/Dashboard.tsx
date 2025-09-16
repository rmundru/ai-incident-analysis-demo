import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { incidentApi } from '../utils/api';
import IncidentTable from '../components/IncidentTable';

const Dashboard: React.FC = () => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['incidents'],
    queryFn: () => incidentApi.getIncidents(0, 100),
    refetchInterval: 30000,
  });

  if (error) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '500px'}}>
          <div className="card-body">
            <div className="text-critical text-2xl mb-3">⚠️ Error Loading Incidents</div>
            <p className="text-secondary mb-3">
              Unable to connect to the incident management system.
            </p>
            <p className="text-muted text-sm mb-4">
              Please check if the backend server is running on http://localhost:8001
            </p>
            <button 
              onClick={() => window.location.reload()} 
              className="btn btn-primary btn-md"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '400px'}}>
          <div className="card-body">
            <div className="loading-spinner mx-auto mb-3"></div>
            <p className="text-secondary">Loading incidents...</p>
          </div>
        </div>
      </div>
    );
  }

  const incidents = data?.incidents || [];

  return (
    <div className="min-h-screen bg-bg-subtle">
      <div className="p-4">
        {/* Header */}
        <div className="card mb-6">
          <div className="card-body">
            <h1 className="text-4xl font-bold text-primary mb-1">
              IncidentHub Pro Dashboard
            </h1>
            <p className="text-secondary">Monitor and manage incidents across your infrastructure</p>
          </div>
        </div>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          <div className="card">
            <div className="card-body">
              <div className="flex flex-between flex-center">
                <div>
                  <div className="text-3xl font-bold text-critical mb-1">
                    {incidents.filter(i => i.status === 'Open').length}
                  </div>
                  <div className="text-sm font-medium text-secondary">Open Incidents</div>
                </div>
                <div className="priority-indicator priority-critical" style={{width: '32px', height: '32px'}}>
                  <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body">
              <div className="flex flex-between flex-center">
                <div>
                  <div className="text-3xl font-bold text-medium mb-1">
                    {incidents.filter(i => i.status === 'In Progress').length}
                  </div>
                  <div className="text-sm font-medium text-secondary">In-Progress</div>
                </div>
                <div className="priority-indicator priority-medium" style={{width: '32px', height: '32px'}}>
                  <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body">
              <div className="flex flex-between flex-center">
                <div>
                  <div className="text-3xl font-bold text-primary mb-1">
                    {incidents.filter(i => i.status === 'Resolved').length}
                  </div>
                  <div className="text-sm font-medium text-secondary">Resolved</div>
                </div>
                <div className="priority-indicator priority-low" style={{width: '32px', height: '32px'}}>
                  <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="card-body">
              <div className="flex flex-between flex-center">
                <div>
                  <div className="text-3xl font-bold text-low mb-1">
                    {incidents.filter(i => i.status === 'Closed').length}
                  </div>
                  <div className="text-sm font-medium text-secondary">Closed</div>
                </div>
                <div className="priority-indicator priority-low" style={{width: '32px', height: '32px'}}>
                  <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                  </svg>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        {/* Incidents Table */}

        <IncidentTable incidents={incidents} loading={isLoading} />
      </div>
    </div>
  );
};

export default Dashboard;