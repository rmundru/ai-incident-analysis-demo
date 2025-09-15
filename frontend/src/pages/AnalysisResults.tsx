import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { 
  ArrowLeft, 
  Brain, 
  CheckCircle, 
  AlertTriangle, 
  Clock, 
  Target,
  TrendingUp,
  FileText,
  Database,
  Activity,
  Settings
} from 'lucide-react';
import { incidentApi } from '../utils/api';

const AnalysisResults: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data: incident, isLoading: incidentLoading } = useQuery({
    queryKey: ['incident', id],
    queryFn: () => incidentApi.getIncident(Number(id)),
    enabled: !!id,
  });

  const { data: analysis, isLoading: analysisLoading, error } = useQuery({
    queryKey: ['analysis', id],
    queryFn: () => incidentApi.analyzeIncident(Number(id)),
    enabled: !!id,
  });

  const handleBack = () => {
    navigate(`/incidents/${id}`);
  };

  if (incidentLoading || analysisLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="spinner mx-auto mb-4"></div>
          <p className="text-gray-600">Running AI analysis...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <AlertTriangle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-800 mb-2">Analysis Failed</h2>
          <p className="text-gray-600 mb-4">Unable to generate analysis for this incident.</p>
          <button onClick={handleBack} className="btn btn-primary">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Incident
          </button>
        </div>
      </div>
    );
  }

  if (!analysis || !incident) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-800 mb-2">No Analysis Available</h2>
          <p className="text-gray-600 mb-4">Analysis has not been generated for this incident.</p>
          <button onClick={handleBack} className="btn btn-primary">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Incident
          </button>
        </div>
      </div>
    );
  }

  const getConfidenceColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'high': return 'text-green-600 bg-green-50 border-green-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-red-600 bg-red-50 border-red-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical': return 'text-red-600 bg-red-50 border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-green-600 bg-green-50 border-green-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="py-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <button
                  onClick={handleBack}
                  className="flex items-center text-gray-600 hover:text-gray-900 transition-colors mr-4"
                >
                  <ArrowLeft className="w-5 h-5 mr-2" />
                  Back to Incident
                </button>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900 flex items-center">
                    <Brain className="w-8 h-8 mr-3 text-blue-600" />
                    AI Analysis Results
                  </h1>
                  <p className="text-gray-600 mt-1">
                    {incident.incident_id}: {incident.title}
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getPriorityColor(incident.priority)}`}>
                  {incident.priority} Priority
                </span>
                <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getConfidenceColor(analysis.confidence_assessment?.level || 'medium')}`}>
                  {analysis.confidence_assessment?.level || 'Medium'} Confidence
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Main Analysis Column */}
          <div className="lg:col-span-2 space-y-6">
            
            {/* Root Cause Hypothesis */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <Target className="w-6 h-6 text-red-600 mr-3" />
                <h2 className="text-xl font-semibold text-gray-900">Root Cause Hypothesis</h2>
              </div>
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-gray-800 leading-relaxed">
                  {analysis.root_cause_hypothesis}
                </p>
              </div>
            </div>

            {/* Evidence Summary */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <Database className="w-6 h-6 text-blue-600 mr-3" />
                <h2 className="text-xl font-semibold text-gray-900">Evidence Summary</h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h3 className="font-semibold text-blue-900 mb-2">Log Analysis</h3>
                  <p className="text-blue-800 text-sm">
                    {analysis.evidence_summary?.log_analysis || 'No log analysis available'}
                  </p>
                </div>
                <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                  <h3 className="font-semibold text-purple-900 mb-2">Change Correlation</h3>
                  <p className="text-purple-800 text-sm">
                    {analysis.evidence_summary?.change_correlation || 'No change correlation available'}
                  </p>
                </div>
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h3 className="font-semibold text-green-900 mb-2">Metric Analysis</h3>
                  <p className="text-green-800 text-sm">
                    {analysis.evidence_summary?.metric_analysis || 'No metric analysis available'}
                  </p>
                </div>
                <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
                  <h3 className="font-semibold text-orange-900 mb-2">Historical Pattern</h3>
                  <p className="text-orange-800 text-sm">
                    {analysis.evidence_summary?.historical_pattern || 'No historical pattern analysis'}
                  </p>
                </div>
              </div>
            </div>

            {/* Technical Findings */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <Settings className="w-6 h-6 text-gray-600 mr-3" />
                <h2 className="text-xl font-semibold text-gray-900">Technical Findings</h2>
              </div>
              <div className="space-y-3">
                {analysis.technical_findings?.map((finding, index) => (
                  <div key={index} className="flex items-start">
                    <CheckCircle className="w-5 h-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" />
                    <p className="text-gray-700">{finding}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Immediate Actions */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <AlertTriangle className="w-6 h-6 text-red-600 mr-3" />
                <h2 className="text-xl font-semibold text-gray-900">Immediate Actions</h2>
              </div>
              <div className="space-y-3">
                {analysis.immediate_actions?.map((action, index) => (
                  <div key={index} className="flex items-start">
                    <div className="w-6 h-6 bg-red-100 text-red-600 rounded-full flex items-center justify-center text-sm font-semibold mr-3 mt-0.5 flex-shrink-0">
                      {index + 1}
                    </div>
                    <p className="text-gray-700">{action}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Preventive Measures */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <TrendingUp className="w-6 h-6 text-blue-600 mr-3" />
                <h2 className="text-xl font-semibold text-gray-900">Preventive Measures</h2>
              </div>
              <div className="space-y-3">
                {analysis.preventive_measures?.map((measure, index) => (
                  <div key={index} className="flex items-start">
                    <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-semibold mr-3 mt-0.5 flex-shrink-0">
                      {index + 1}
                    </div>
                    <p className="text-gray-700">{measure}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            
            {/* Analysis Metadata */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <Activity className="w-6 h-6 text-green-600 mr-3" />
                <h3 className="text-lg font-semibold text-gray-900">Analysis Info</h3>
              </div>
              <div className="space-y-3">
                <div>
                  <dt className="text-sm font-medium text-gray-500">Confidence Level</dt>
                  <dd className={`mt-1 text-sm font-semibold ${analysis.confidence_assessment?.level === 'High' ? 'text-green-600' : analysis.confidence_assessment?.level === 'Medium' ? 'text-yellow-600' : 'text-red-600'}`}>
                    {analysis.confidence_assessment?.level || 'Medium'}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Estimated Resolution Time</dt>
                  <dd className="mt-1 text-sm text-gray-900 flex items-center">
                    <Clock className="w-4 h-4 mr-1" />
                    {analysis.estimated_resolution_time || 'Not specified'}
                  </dd>
                </div>
                {analysis.data_sources_used && (
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Data Sources</dt>
                    <dd className="mt-1 text-sm text-gray-600">
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        <div>Logs: {analysis.data_sources_used.logs_count || 0}</div>
                        <div>Changes: {analysis.data_sources_used.changes_count || 0}</div>
                        <div>Metrics: {analysis.data_sources_used.metrics_count || 0}</div>
                        <div>Past Incidents: {analysis.data_sources_used.similar_incidents_count || 0}</div>
                      </div>
                    </dd>
                  </div>
                )}
              </div>
            </div>

            {/* Confidence Assessment */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center mb-4">
                <Brain className="w-6 h-6 text-purple-600 mr-3" />
                <h3 className="text-lg font-semibold text-gray-900">Confidence Assessment</h3>
              </div>
              <div className="space-y-3">
                <div className={`p-3 rounded-lg border ${getConfidenceColor(analysis.confidence_assessment?.level || 'medium')}`}>
                  <div className="font-semibold text-sm mb-1">
                    {analysis.confidence_assessment?.level || 'Medium'} Confidence
                  </div>
                  <p className="text-sm">
                    {analysis.confidence_assessment?.reasoning || 'No confidence reasoning provided'}
                  </p>
                </div>
              </div>
            </div>

            {/* Similar Past Incidents */}
            {analysis.past_incidents && analysis.past_incidents.length > 0 && (
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <div className="flex items-center mb-4">
                  <FileText className="w-6 h-6 text-indigo-600 mr-3" />
                  <h3 className="text-lg font-semibold text-gray-900">Similar Past Incidents</h3>
                </div>
                <div className="space-y-3">
                  {analysis.past_incidents.slice(0, 3).map((incident, index) => (
                    <div key={index} className="p-3 bg-indigo-50 border border-indigo-200 rounded-lg">
                      <div className="font-semibold text-sm text-indigo-900 mb-1">
                        {incident.incident_id} (Score: {incident.similarity_score})
                      </div>
                      <p className="text-xs text-indigo-700 mb-1">
                        <strong>Cause:</strong> {incident.root_cause}
                      </p>
                      <p className="text-xs text-indigo-700">
                        <strong>Resolution:</strong> {incident.resolution}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisResults;