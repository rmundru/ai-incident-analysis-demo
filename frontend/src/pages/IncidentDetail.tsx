import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { 
  ArrowLeft, 
  Download, 
  Brain, 
  Edit, 
  AlertTriangle,
  Eye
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

  const formatStatus = (status: string) => {
    switch (status.toLowerCase()) {
      case 'in progress': return 'In-Progress';
      default: return status;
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
      a.download = `RCA-${incident?.incident_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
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
      a.download = `PostMortem-${incident?.incident_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      alert('Failed to download Post-Mortem document. Please try again.');
    }
  };

  const handleDownloadSREAnalysis = async () => {
    try {
      const blob = await incidentApi.downloadSREAnalysis(Number(id));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `SRE-Analysis-${incident?.incident_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      alert('Failed to download SRE Analysis document. Please try again.');
    }
  };


  if (isLoading) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '400px'}}>
          <div className="card-body">
            <div className="loading-spinner mx-auto mb-3"></div>
            <p className="text-secondary">Loading incident details...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !incident) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '500px'}}>
          <div className="card-body">
            <div className="text-critical text-xl mb-3">⚠️ Incident Not Found</div>
            <p className="text-secondary mb-4">
              The incident you're looking for could not be found.
            </p>
            <button onClick={handleBack} className="btn btn-primary btn-md">
              Back to Dashboard
            </button>
          </div>
        </div>
      </div>
    );
  }

  const canAnalyze = incident.status === 'Open' || incident.status === 'In Progress';
  const canDownloadDocuments = incident.status === 'Closed';

  return (
    <div className="min-h-screen bg-bg-subtle">
      <div className="p-4">
        {/* Back Button */}
        <div className="mb-4">
          <button
            onClick={handleBack}
            className="btn btn-ghost btn-sm flex-center flex-gap-1"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Incident List
          </button>
        </div>

        {/* Header */}
        <div className="card mb-4">
          <div className="card-header">
            <div className="flex flex-between flex-center">
              <div className="flex-1 mr-6">
                <h1 className="text-4xl font-bold text-primary mb-2">
                  {incident.incident_id}
                </h1>
                <div className="flex flex-center flex-gap-3">
                  <span className={`status-badge ${getStatusColor(incident.status)}`}>
                    {formatStatus(incident.status)}
                  </span>
                  <div className="flex flex-center flex-gap-1">
                    <div className={`priority-indicator ${getPriorityColor(incident.priority)}`} />
                    <span className="font-medium text-secondary">{incident.priority} Priority</span>
                  </div>
                </div>
              </div>
              
              {/* Action Buttons */}
              <div className="flex flex-center flex-gap-2">
                {canAnalyze && (
                  <button
                    onClick={() => setShowAnalysisModal(true)}
                    className="btn btn-primary btn-md flex items-center gap-2"
                  >
                    <Brain className="w-4 h-4" />
                    Analyze Incident
                  </button>
                )}
                
                <button
                  onClick={handleViewAnalysis}
                  className="btn btn-secondary btn-sm flex-center flex-gap-1"
                >
                  <Eye className="w-4 h-4" />
                  View Analysis
                </button>
                
                <button
                  onClick={handleDownloadSREAnalysis}
                  className="btn btn-secondary btn-sm flex-center flex-gap-1"
                >
                  <Download className="w-4 h-4" />
                  SRE Analysis
                </button>
                
                {canDownloadDocuments && (
                  <>
                    <button
                      onClick={handleDownloadRCA}
                      className="btn btn-secondary btn-sm flex-center flex-gap-1"
                    >
                      <Download className="w-4 h-4" />
                      RCA
                    </button>
                    <button
                      onClick={handleDownloadPostMortem}
                      className="btn btn-secondary btn-sm flex-center flex-gap-1"
                    >
                      <Download className="w-4 h-4" />
                      Post-Mortem
                    </button>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Content - Professional Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Main Content */}
          <div className="lg:col-span-2">
            <div className="card">
              <div className="card-header">
                <h3 className="text-xl font-semibold">Incident Details</h3>
              </div>
              <div className="card-body">
                <div className="mb-6">
                  <h4 className="text-lg font-medium text-secondary mb-2">Title</h4>
                  <p className="text-primary font-medium">{incident.title}</p>
                </div>
                
                <div className="mb-6">
                  <h4 className="text-lg font-medium text-secondary mb-2">Description</h4>
                  <p className="text-primary leading-relaxed whitespace-pre-wrap">{incident.description}</p>
                </div>

                {incident.impact_assessment && (
                  <div className="mb-6">
                    <h4 className="text-lg font-medium text-secondary mb-2 flex flex-center flex-gap-2">
                      <AlertTriangle className="w-5 h-5 text-high" />
                      Impact Assessment
                    </h4>
                    <p className="text-primary leading-relaxed">{incident.impact_assessment}</p>
                  </div>
                )}

                {incident.resolution_steps && (
                  <div>
                    <h4 className="text-lg font-medium text-secondary mb-2">Resolution Steps</h4>
                    <p className="text-primary leading-relaxed whitespace-pre-wrap">{incident.resolution_steps}</p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Sidebar - Technical Details */}
          <div>
            <div className="card">
              <div className="card-header">
                <h3 className="text-lg font-semibold">Technical Details</h3>
              </div>
              <div className="card-body">
                <table className="w-full">
                  <tbody>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Incident ID</td>
                      <td className="py-2 text-sm text-primary text-right">{incident.incident_id}</td>
                    </tr>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Status</td>
                      <td className="py-2 text-right">
                        <span className={`status-badge ${getStatusColor(incident.status)}`}>
                          {formatStatus(incident.status)}
                        </span>
                      </td>
                    </tr>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Priority</td>
                      <td className="py-2 text-right">
                        <span className={`priority-badge ${getPriorityColor(incident.priority)}`}>
                          {incident.priority}
                        </span>
                      </td>
                    </tr>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Team</td>
                      <td className="py-2 text-sm text-primary text-right">{incident.team?.name || 'Unassigned'}</td>
                    </tr>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Assignee</td>
                      <td className="py-2 text-sm text-primary text-right">{incident.assignee || 'Unassigned'}</td>
                    </tr>
                    <tr className="border-b border-border-default">
                      <td className="py-2 text-sm font-medium text-secondary">Created</td>
                      <td className="py-2 text-sm text-primary text-right">{formatDate(incident.created_at)}</td>
                    </tr>
                    <tr>
                      <td className="py-2 text-sm font-medium text-secondary">Last Updated</td>
                      <td className="py-2 text-sm text-primary text-right">{formatDate(incident.updated_at)}</td>
                    </tr>
                  </tbody>
                </table>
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