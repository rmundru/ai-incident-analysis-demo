import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { incidentApi } from '../utils/api';
import IncidentDetail from '../components/IncidentDetail';

const IncidentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: incident, isLoading, error } = useQuery({
    queryKey: ['incident', id],
    queryFn: () => incidentApi.getIncident(Number(id)),
    enabled: !!id,
  });

  const updateStatusMutation = useMutation({
    mutationFn: (status: string) => 
      incidentApi.updateIncident(Number(id), { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['incident', id] });
      queryClient.invalidateQueries({ queryKey: ['incidents'] });
    },
  });

  const handleBack = () => {
    navigate('/');
  };

  const handleAnalyze = async () => {
    return await incidentApi.analyzeIncident(Number(id));
  };

  const handleDownloadRCA = async () => {
    try {
      const blob = await incidentApi.downloadRCA(Number(id));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `RCA-${incident?.incident_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download RCA:', error);
    }
  };

  const handleDownloadPostMortem = async () => {
    try {
      const blob = await incidentApi.downloadPostMortem(Number(id));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `PostMortem-${incident?.incident_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download Post-Mortem:', error);
    }
  };

  const handleUpdateStatus = (status: string) => {
    updateStatusMutation.mutate(status);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading incident details...</p>
        </div>
      </div>
    );
  }

  if (error || !incident) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-red-500 text-xl mb-4">⚠️ Incident Not Found</div>
          <p className="text-gray-600 mb-4">
            The incident you're looking for could not be found.
          </p>
          <button onClick={handleBack} className="btn-primary">
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <IncidentDetail
      incident={incident}
      onBack={handleBack}
      onAnalyze={handleAnalyze}
      onDownloadRCA={handleDownloadRCA}
      onDownloadPostMortem={handleDownloadPostMortem}
      onUpdateStatus={handleUpdateStatus}
    />
  );
};

export default IncidentDetailPage;