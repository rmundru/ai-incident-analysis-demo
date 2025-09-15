import React, { useState } from 'react';
import { 
  ArrowLeft, 
  Download, 
  Brain, 
  Edit, 
  MessageSquare, 
  Users, 
  User, 
  Clock, 
  Calendar,
  Server,
  AlertTriangle,
  CheckCircle
} from 'lucide-react';
import { Incident, AIAnalysisResult } from '../types/incident';
import StatusBadge from './StatusBadge';
import PriorityIndicator from './PriorityIndicator';

interface IncidentDetailProps {
  incident: Incident;
  onBack: () => void;
  onAnalyze: () => Promise<AIAnalysisResult>;
  onDownloadRCA: () => void;
  onDownloadPostMortem: () => void;
  onUpdateStatus: (status: string) => void;
}

const IncidentDetail: React.FC<IncidentDetailProps> = ({
  incident,
  onBack,
  onAnalyze,
  onDownloadRCA,
  onDownloadPostMortem,
  onUpdateStatus
}) => {
  const [analysisResult, setAnalysisResult] = useState<AIAnalysisResult | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      const result = await onAnalyze();
      setAnalysisResult(result);
      setShowAnalysis(true);
    } catch (error) {
      console.error('Analysis failed:', error);
    } finally {
      setAnalyzing(false);
    }
  };

  const canAnalyze = incident.status === 'Open' || incident.status === 'In Progress';
  const canDownloadDocuments = incident.status === 'Closed';

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Dashboard
          </button>

          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="flex items-center gap-4">
              <PriorityIndicator priority={incident.priority} showLabel />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">
                  {incident.incident_id}
                </h1>
                <div className="flex items-center gap-2 mt-1">
                  <StatusBadge status={incident.status} />
                  <span className="text-gray-500">•</span>
                  <span className="text-sm text-gray-600">
                    Created {formatDate(incident.created_at)}
                  </span>
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex flex-wrap gap-2">
              {canAnalyze && (
                <button
                  onClick={handleAnalyze}
                  disabled={analyzing}
                  className="btn-primary flex items-center gap-2"
                >
                  <Brain className="w-4 h-4" />
                  {analyzing ? 'Analyzing...' : 'Incident Analyzer'}
                </button>
              )}
              
              {canDownloadDocuments && (
                <>
                  <button
                    onClick={onDownloadRCA}
                    className="btn-secondary flex items-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    RCA Document
                  </button>
                  <button
                    onClick={onDownloadPostMortem}
                    className="btn-secondary flex items-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    Post-Mortem
                  </button>
                </>
              )}
              
              <button className="btn-secondary flex items-center gap-2">
                <Edit className="w-4 h-4" />
                Edit
              </button>
              <button className="btn-secondary flex items-center gap-2">
                <MessageSquare className="w-4 h-4" />
                Add Comment
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Title and Description */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                {incident.title}
              </h2>
              <p className="text-gray-700 whitespace-pre-wrap">
                {incident.description}
              </p>
            </div>

            {/* AI Analysis Results */}
            {showAnalysis && analysisResult && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <Brain className="w-5 h-5 text-blue-600" />
                  <h3 className="text-lg font-semibold text-gray-900">
                    AI Analysis Results
                  </h3>
                </div>

                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Severity Assessment</h4>
                    <p className="text-gray-700">{analysisResult.severity_assessment}</p>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Estimated Resolution Time</h4>
                    <p className="text-gray-700">{analysisResult.estimated_resolution_time}</p>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Potential Causes</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {analysisResult.potential_causes.map((cause, index) => (
                        <li key={index} className="text-gray-700">{cause}</li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Suggested Actions</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {analysisResult.suggested_actions.map((action, index) => (
                        <li key={index} className="text-gray-700">{action}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {/* Timeline */}
            {incident.updates && incident.updates.length > 0 && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Timeline
                </h3>
                <div className="space-y-4">
                  {incident.updates.map((update, index) => (
                    <div key={update.id} className="flex gap-4">
                      <div className="flex-shrink-0">
                        <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                          <MessageSquare className="w-4 h-4 text-blue-600" />
                        </div>
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="font-medium text-gray-900">{update.user}</span>
                          <span className="text-sm text-gray-500">
                            {formatDate(update.timestamp)}
                          </span>
                        </div>
                        <p className="text-gray-700">{update.update_text}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Resolution Steps */}
            {incident.resolution_steps && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <CheckCircle className="w-5 h-5 text-green-600" />
                  <h3 className="text-lg font-semibold text-gray-900">
                    Resolution Steps
                  </h3>
                </div>
                <p className="text-gray-700 whitespace-pre-wrap">
                  {incident.resolution_steps}
                </p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Details Card */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Details</h3>
              <div className="space-y-4">
                <div className="flex items-center gap-3">
                  <Users className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">Assigned Team</p>
                    <p className="font-medium text-gray-900">
                      {incident.team?.name || 'Unassigned'}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <User className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">Assignee</p>
                    <p className="font-medium text-gray-900">
                      {incident.assignee || 'Unassigned'}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <Calendar className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">Created</p>
                    <p className="font-medium text-gray-900">
                      {formatDate(incident.created_at)}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <Clock className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="text-sm text-gray-600">Last Updated</p>
                    <p className="font-medium text-gray-900">
                      {formatDate(incident.updated_at)}
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Affected Systems */}
            {incident.affected_systems && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <Server className="w-5 h-5 text-gray-400" />
                  <h3 className="text-lg font-semibold text-gray-900">
                    Affected Systems
                  </h3>
                </div>
                <p className="text-gray-700">{incident.affected_systems}</p>
              </div>
            )}

            {/* Impact Assessment */}
            {incident.impact_assessment && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <AlertTriangle className="w-5 h-5 text-orange-500" />
                  <h3 className="text-lg font-semibold text-gray-900">
                    Impact Assessment
                  </h3>
                </div>
                <p className="text-gray-700">{incident.impact_assessment}</p>
              </div>
            )}

            {/* Status Change */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Change Status</h3>
              <div className="space-y-2">
                {['Open', 'In Progress', 'Resolved', 'Closed'].map((status) => (
                  <button
                    key={status}
                    onClick={() => onUpdateStatus(status)}
                    disabled={incident.status === status}
                    className={`w-full text-left px-3 py-2 rounded-md text-sm transition-colors ${
                      incident.status === status
                        ? 'bg-blue-50 text-blue-700 cursor-not-allowed'
                        : 'hover:bg-gray-50 text-gray-700'
                    }`}
                  >
                    {status}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default IncidentDetail;