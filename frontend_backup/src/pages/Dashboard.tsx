import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { incidentApi } from '../utils/api';
import { Incident } from '../types/incident';
import IncidentList from '../components/IncidentList';

const Dashboard: React.FC = () => {
  const navigate = useNavigate();

  const { data, isLoading, error } = useQuery({
    queryKey: ['incidents'],
    queryFn: () => incidentApi.getIncidents(0, 100),
    refetchInterval: 30000, // Refetch every 30 seconds
  });

  const handleIncidentClick = (incident: Incident) => {
    navigate(`/incidents/${incident.id}`);
  };

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-red-500 text-xl mb-4">⚠️ Error Loading Incidents</div>
          <p className="text-gray-600 mb-4">
            Unable to connect to the incident management system.
          </p>
          <p className="text-sm text-gray-500">
            Please check if the backend server is running on http://localhost:8000
          </p>
          <button 
            onClick={() => window.location.reload()} 
            className="mt-4 btn-primary"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <IncidentList
          incidents={data?.incidents || []}
          onIncidentClick={handleIncidentClick}
          loading={isLoading}
        />
      </div>
    </div>
  );
};

export default Dashboard;