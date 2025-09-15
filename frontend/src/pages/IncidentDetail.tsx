import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { 
  ArrowLeft, 
  Download, 
  Brain, 
  Edit, 
  AlertTriangle
} from 'lucide-react';
import { incidentApi } from '../utils/api';
import AnalysisModal from '../components/AnalysisModal';

const IncidentDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [showAnalysisModal, setShowAnalysisModal] = useState(false);

  const { data: incident, isLoading, error } = useQuery({
    queryKey: ['incident', id],
    queryFn: () => incidentApi.getIncident(Number(id)),
    enabled: !!id,
  });

  // Removed status change functionality - this is now read-only

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical': return 'priority-critical';
      case 'high': return 'priority-high';
      case 'medium': return 'priority-medium';
      case 'low': return 'priority-low';
      default: return 'priority-medium';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'open': return 'status-open';
      case 'in progress': return 'status-in-progress';
      case 'resolved': return 'status-resolved';
      case 'closed': return 'status-closed';
      default: return 'status-open';
    }
  };

  const handleBack = () => {
    navigate('/');
  };

  const handleViewAnalysis = () => {
    navigate(`/incidents/${id}/analysis`);
  };

  const handleDownloadRCA = async () => {
    try {
      const blob = await incidentApi.downloadRCA(Number(id));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `RCA-${incident?.incident_id}.txt`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert('Failed to download RCA document. Please try again.');
    }
  };

  const handleDownloadPostMortem = async () => {
    try {
      const blob = await incidentApi.downloadPostMortem(Number(id));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `PostMortem-${incident?.incident_id}.txt`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert('Failed to download Post-Mortem document. Please try again.');
    }
  };


  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-center">
        <div className="text-center">
          <div className="spinner mx-auto mb-4"></div>
          <p className="text-gray-600">Loading incident details...</p>
        </div>
      </div>
    );
  }

  if (error || !incident) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-center">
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

  const canAnalyze = incident.status === 'Open' || incident.status === 'In Progress';
  const canDownloadDocuments = incident.status === 'Closed';

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        {/* Back Button */}
        <div className="mb-6">
          <button
            onClick={handleBack}
            className="btn-secondary flex flex-center flex-gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Incident List
          </button>
        </div>

        {/* Header */}
        <div className="bg-white rounded-lg border border-gray-200 mb-6">
          <div className="p-6 border-b border-gray-200">
            <div className="flex flex-between flex-center">
              <div>
                <h1 className="text-2xl font-bold text-gray-900 mb-2">
                  {incident.incident_id}
                </h1>
                <div className="flex flex-center flex-gap-4">
                  <span className={`status-badge ${getStatusColor(incident.status)}`}>
                    {incident.status}
                  </span>
                  <div className="flex flex-center flex-gap-2">
                    <div className={`priority-indicator ${getPriorityColor(incident.priority)}`} />
                    <span className="font-medium text-gray-700">{incident.priority}</span>
                  </div>
                </div>
              </div>
              
              {/* Action Buttons */}
              <div className="flex flex-gap-2">
                {canAnalyze && (
                  <button
                    onClick={() => setShowAnalysisModal(true)}
                    className="btn-primary flex flex-center flex-gap-2"
                  >
                    <Brain className="w-4 h-4" />
                    Analyze Incident
                  </button>
                )}
                
                <button
                  onClick={handleViewAnalysis}
                  className="btn-primary flex flex-center flex-gap-2 bg-blue-600 hover:bg-blue-700"
                >
                  <Brain className="w-4 h-4" />
                  View Analysis
                </button>
                
                {canDownloadDocuments && (
                  <>
                    <button
                      onClick={handleDownloadRCA}
                      className="btn-secondary flex flex-center flex-gap-2"
                    >
                      <Download className="w-4 h-4" />
                      Download RCA
                    </button>
                    <button
                      onClick={handleDownloadPostMortem}
                      className="btn-secondary flex flex-center flex-gap-2"
                    >
                      <Download className="w-4 h-4" />
                      Download Post-Mortem
                    </button>
                  </>
                )}
                
                <button className="btn-secondary flex flex-center flex-gap-2">
                  <Edit className="w-4 h-4" />
                  Edit
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Title and Description */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Incident Title
              </h3>
              <p className="text-xl text-gray-900 font-medium mb-4">
                {incident.title}
              </p>
              
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Description
              </h3>
              <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                {incident.description}
              </p>
            </div>

            {/* Impact Assessment */}
            {incident.impact_assessment && (
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <div className="flex flex-center flex-gap-2 mb-4">
                  <AlertTriangle className="w-5 h-5 text-orange-500" />
                  <h3 className="text-lg font-semibold text-gray-900">
                    Impact Assessment
                  </h3>
                </div>
                <p className="text-gray-700 leading-relaxed">
                  {incident.impact_assessment}
                </p>
              </div>
            )}

            {/* Resolution Steps */}
            {incident.resolution_steps && (
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Resolution Steps
                </h3>
                <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                  {incident.resolution_steps}
                </p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Details Card */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Details</h3>
              <div className="space-y-4">
                <div className="info-row">
                  <span className="info-label">Incident ID:</span>
                  <span className="info-value">{incident.incident_id}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Status:</span>
                  <span className="info-value">{incident.status}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Priority:</span>
                  <span className="info-value">{incident.priority}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Team:</span>
                  <span className="info-value">{incident.team?.name || 'Unassigned'}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Assignee:</span>
                  <span className="info-value">{incident.assignee || 'Unassigned'}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Created:</span>
                  <span className="info-value">{formatDate(incident.created_at)}</span>
                </div>
                <div className="info-row">
                  <span className="info-label">Last Updated:</span>
                  <span className="info-value">{formatDate(incident.updated_at)}</span>
                </div>
              </div>
            </div>

          </div>
        </div>
      </div>

      {/* Analysis Modal */}
      <AnalysisModal
        isOpen={showAnalysisModal}
        onClose={() => setShowAnalysisModal(false)}
        incidentId={incident.id}
        incidentTitle={incident.title}
      />
    </div>
  );
};

export default IncidentDetail;