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

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading incidents...</p>
        </div>
      </div>
    );
  }

  const incidents = data?.incidents || [];

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            IncidentHub Pro Dashboard
          </h1>
          
          {/* Stats */}
          <div className="grid-4 mb-8">
            <div className="bg-white p-4 rounded-lg border border-gray-200">
              <div className="text-2xl font-bold text-red-600">
                {incidents.filter(i => i.status === 'Open').length}
              </div>
              <div className="text-sm text-gray-600">Open</div>
            </div>
            <div className="bg-white p-4 rounded-lg border border-gray-200">
              <div className="text-2xl font-bold text-orange-600">
                {incidents.filter(i => i.status === 'In Progress').length}
              </div>
              <div className="text-sm text-gray-600">In Progress</div>
            </div>
            <div className="bg-white p-4 rounded-lg border border-gray-200">
              <div className="text-2xl font-bold text-red-500">
                {incidents.filter(i => i.priority === 'Critical').length}
              </div>
              <div className="text-sm text-gray-600">Critical</div>
            </div>
            <div className="bg-white p-4 rounded-lg border border-gray-200">
              <div className="text-2xl font-bold text-green-600">
                {incidents.filter(i => i.status === 'Closed').length}
              </div>
              <div className="text-sm text-gray-600">Closed</div>
            </div>
          </div>

          <p className="text-sm text-gray-600">
            Showing {incidents.length} incidents
          </p>
        </div>

        <IncidentTable incidents={incidents} loading={isLoading} />
      </div>
    </div>
  );
};

export default Dashboard;