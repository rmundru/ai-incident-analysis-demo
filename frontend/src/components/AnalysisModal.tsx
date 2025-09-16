import React, { useState } from 'react';
import { X, Brain, Clock, AlertTriangle, Lightbulb, History, Shield, ExternalLink } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { AIAnalysisResult } from '../types/incident';
import { incidentApi } from '../utils/api';

interface AnalysisModalProps {
  isOpen: boolean;
  onClose: () => void;
  incidentId: number;
  incidentTitle: string;
}

const AnalysisModal: React.FC<AnalysisModalProps> = ({
  isOpen,
  onClose,
  incidentId,
  incidentTitle
}) => {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<AIAnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState({ step: '', message: '', progress: 0 });
  const [eventSource, setEventSource] = useState<EventSource | null>(null);

  React.useEffect(() => {
    if (isOpen) {
      startAnalysis();
    } else {
      // Reset state when modal closes
      setResults(null);
      setError(null);
      setLoading(false);
      setProgress({ step: '', message: '', progress: 0 });
      if (eventSource) {
        eventSource.close();
        setEventSource(null);
      }
    }
  }, [isOpen, incidentId]);

  const startAnalysis = async () => {
    setLoading(true);
    setError(null);
    setResults(null);
    setProgress({ step: 'initializing', message: 'Starting analysis...', progress: 0 });

    try {
      // First check for cached analysis
      try {
        const cachedResult = await incidentApi.getCachedAnalysis(incidentId);
        if (cachedResult) {
          setResults({ ...cachedResult, _cached: true });
          setLoading(false);
          setProgress({ step: 'completed', message: 'Cached analysis loaded!', progress: 100 });
          return;
        }
      } catch (cacheErr: any) {
        // If no cached analysis exists (404), continue to generate new analysis
        if (cacheErr.response?.status !== 404) {
          console.error('Error fetching cached analysis:', cacheErr);
        }
      }
      
      // Show progress indicators
      setProgress({ step: 'analyzing', message: 'AI analyzing incident data...', progress: 50 });
      
      // Generate new analysis using the working non-streaming API
      const result = await incidentApi.analyzeIncident(incidentId, false);
      setResults({ ...result, _cached: false });
      setLoading(false);
      setProgress({ step: 'completed', message: 'Analysis complete!', progress: 100 });
      
    } catch (err: any) {
      console.error('Analysis error:', err);
      let errorMessage = 'Failed to start analysis. Please try again.';
      
      if (err.response?.status === 408) {
        errorMessage = 'Analysis timeout - please try again.';
      } else if (err.response?.status === 500) {
        errorMessage = 'Analysis service temporarily unavailable.';
      } else if (err.message?.includes('timeout') || err.code === 'NETWORK_ERROR') {
        errorMessage = 'Network timeout - please check your connection.';
      }
      
      setError(errorMessage);
      setLoading(false);
      setProgress({ step: 'error', message: 'Analysis failed', progress: 0 });
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} style={{maxWidth: '90vw', width: '1200px', maxHeight: '90vh'}}>
        <div className="modal-header">
          <div className="flex flex-between flex-center">
            <div>
              <h2 className="text-xl font-semibold text-primary flex flex-center flex-gap-2">
                <Brain className="w-5 h-5" />
                AI Incident Analysis
              </h2>
              <p className="text-sm text-secondary mt-1">
                Analysis for: {incidentTitle}
              </p>
            </div>
            <button
              onClick={onClose}
              className="btn btn-ghost btn-sm"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        <div className="modal-body" style={{maxHeight: 'calc(90vh - 180px)', overflowY: 'auto'}}>
          {loading && (
            <div className="progress-container text-center p-8">
              <div className="mb-6">
                {/* Progress Bar */}
                <div className="w-full bg-gray-200 rounded-full h-2.5 mb-4">
                  <div 
                    className="bg-blue-600 h-2.5 rounded-full transition-all duration-300 ease-out" 
                    style={{ width: `${progress.progress}%` }}
                  ></div>
                </div>
                
                {/* Progress Text */}
                <div className="text-gray-700 font-medium mb-2">{progress.message}</div>
                <div className="text-sm text-gray-500">
                  Step: {progress.step.replace('_', ' ')} ({progress.progress}%)
                </div>
                
                {/* Workflow Steps Indicator */}
                <div className="mt-6 flex justify-center space-x-2">
                  {['gather_incident_details', 'query_logs', 'query_changes', 'query_metrics', 'query_past_incidents', 'analyze_with_llm', 'generate_summary'].map((step, index) => (
                    <div 
                      key={step}
                      className={`w-3 h-3 rounded-full transition-colors duration-200 ${
                        progress.step === step ? 'bg-blue-600 animate-pulse' :
                        progress.progress > (index + 1) * 14 ? 'bg-green-500' : 'bg-gray-300'
                      }`}
                      title={step.replace('_', ' ')}
                    ></div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {error && (
            <div className="text-center p-8">
              <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
              <div className="text-red-600 font-medium mb-2">Analysis Failed</div>
              <div className="text-gray-600 mb-4">{error}</div>
              <button onClick={startAnalysis} className="btn-primary">
                Try Again
              </button>
            </div>
          )}

          {results && (
            <div className="analysis-results">
              {/* SRE Incident Report - Full Report Display */}
              {results.sre_incident_report && (
                <div className="card mb-4">
                  <div style={{
                    padding: 'var(--space-3) var(--space-4)',
                    borderBottom: '1px solid var(--color-border-default)',
                    background: 'var(--color-white)',
                    marginBottom: 'var(--space-4)'
                  }}>
                    <div className="flex flex-between flex-center">
                      <h3 className="text-lg font-semibold flex flex-center flex-gap-2" style={{marginBottom: '8px'}}>
                        🚨 SRE Incident Report
                      </h3>
                      <div className="flex flex-center flex-gap-3">
                        {(results as any)?._cached && (
                          <span className="status-badge status-resolved">
                            📋 Cached
                          </span>
                        )}
                        <span className={`status-badge status-${
                          results.confidence_assessment.level === 'High' ? 'resolved' :
                          results.confidence_assessment.level === 'Medium' ? 'in-progress' :
                          'open'
                        }`}>
                          {results.confidence_assessment.level} Confidence
                        </span>
                        <button 
                          onClick={() => window.open(`/incidents/${incidentId}/analysis`, '_blank')}
                          className="btn btn-primary btn-sm flex-center flex-gap-1"
                        >
                          <ExternalLink className="w-3 h-3" />
                          Full Report
                        </button>
                      </div>
                    </div>
                  </div>
                  <div style={{
                    padding: 'var(--space-4)',
                    background: 'var(--color-white)',
                    maxHeight: '600px',
                    overflowY: 'auto'
                  }}>
                    <div style={{
                      width: '100%',
                      lineHeight: '1.6',
                      fontSize: '14px',
                      color: 'var(--color-text-primary)'
                    }}>
                      <ReactMarkdown 
                        components={{
                          h1: ({children}) => (
                            <h1 style={{
                              fontSize: '24px',
                              fontWeight: 'bold',
                              color: 'var(--color-text-primary)',
                              marginBottom: '24px',
                              marginTop: '0',
                              paddingBottom: '12px',
                              borderBottom: '2px solid var(--color-border-default)',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </h1>
                          ),
                          h2: ({children}) => (
                            <h2 style={{
                              fontSize: '20px',
                              fontWeight: '600',
                              color: 'var(--color-text-primary)',
                              marginBottom: '16px',
                              marginTop: '32px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </h2>
                          ),
                          h3: ({children}) => (
                            <h3 style={{
                              fontSize: '18px',
                              fontWeight: '500',
                              color: 'var(--color-text-secondary)',
                              marginBottom: '12px',
                              marginTop: '24px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </h3>
                          ),
                          h4: ({children}) => (
                            <h4 style={{
                              fontSize: '16px',
                              fontWeight: '500',
                              color: 'var(--color-text-secondary)',
                              marginBottom: '8px',
                              marginTop: '16px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </h4>
                          ),
                          p: ({children}) => (
                            <p style={{
                              color: 'var(--color-text-primary)',
                              marginBottom: '16px',
                              lineHeight: '1.6',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </p>
                          ),
                          strong: ({children}) => (
                            <strong style={{fontWeight: '600', color: 'var(--color-text-primary)'}}>
                              {children}
                            </strong>
                          ),
                          ul: ({children}) => (
                            <ul style={{
                              listStyle: 'disc',
                              listStylePosition: 'inside',
                              marginBottom: '24px',
                              paddingLeft: '16px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </ul>
                          ),
                          ol: ({children}) => (
                            <ol style={{
                              listStyle: 'decimal',
                              listStylePosition: 'inside',
                              marginBottom: '24px',
                              paddingLeft: '16px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </ol>
                          ),
                          li: ({children}) => (
                            <li style={{
                              color: 'var(--color-text-primary)',
                              marginBottom: '4px',
                              lineHeight: '1.6',
                              width: '100%'
                            }}>
                              {children}
                            </li>
                          ),
                          code: ({children}) => (
                            <code style={{
                              backgroundColor: 'var(--color-bg-card)',
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '13px',
                              fontFamily: 'monospace',
                              border: '1px solid var(--color-border-default)'
                            }}>
                              {children}
                            </code>
                          ),
                          pre: ({children}) => (
                            <pre style={{
                              backgroundColor: 'var(--color-bg-card)',
                              padding: '16px',
                              borderRadius: '8px',
                              overflow: 'auto',
                              fontSize: '13px',
                              border: '1px solid var(--color-border-default)',
                              marginTop: '16px',
                              marginBottom: '16px',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </pre>
                          ),
                          blockquote: ({children}) => (
                            <blockquote style={{
                              borderLeft: '4px solid var(--color-primary)',
                              paddingLeft: '16px',
                              paddingTop: '8px',
                              paddingBottom: '8px',
                              marginTop: '16px',
                              marginBottom: '16px',
                              backgroundColor: 'var(--color-bg-subtle)',
                              borderRadius: '0 8px 8px 0',
                              width: '100%',
                              display: 'block',
                              clear: 'both'
                            }}>
                              {children}
                            </blockquote>
                          ),
                          table: ({children}) => (
                            <div style={{overflowX: 'auto', marginTop: '24px', marginBottom: '24px', width: '100%', clear: 'both'}}>
                              <table className="table">{children}</table>
                            </div>
                          )
                        }}
                      >
                        {results.sre_incident_report}
                      </ReactMarkdown>
                    </div>
                  </div>
                </div>
              )}
              
              {/* Legacy Analysis - Only show if no SRE report */}
              {!results.sre_incident_report && (
                <>
                  {/* Summary Card */}
                  <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6 shadow-sm">
                    <div className="flex items-start justify-between mb-4">
                      <h3 className="text-lg font-semibold text-gray-900">Root Cause Analysis</h3>
                      <div className="flex items-center space-x-2">
                        {(results as any)?._cached && (
                          <div className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs font-medium">
                            📋 Cached
                          </div>
                        )}
                        <div className={`px-3 py-1 rounded-full text-sm font-medium ${
                          results.confidence_assessment.level === 'High' ? 'bg-green-100 text-green-800' :
                          results.confidence_assessment.level === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {results.confidence_assessment.level} Confidence
                        </div>
                      </div>
                    </div>
                    <p className="text-gray-700 leading-relaxed">{results.root_cause_hypothesis}</p>
                    <div className="mt-4 flex items-center text-sm text-gray-500">
                      <Clock className="w-4 h-4 mr-1" />
                      Estimated Resolution: {results.estimated_resolution_time}
                    </div>
                  </div>

                  {/* Key Findings */}
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                    {/* Technical Findings */}
                    <div className="bg-white border border-gray-200 rounded-lg p-5 shadow-sm">
                      <div className="flex items-center mb-3">
                        <AlertTriangle className="w-5 h-5 text-red-500 mr-2" />
                        <h4 className="font-medium text-gray-900">Key Findings</h4>
                      </div>
                      <ul className="space-y-2">
                        {results.technical_findings.map((finding, index) => (
                          <li key={index} className="flex items-start">
                            <div className="w-2 h-2 bg-red-400 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                            <span className="text-sm text-gray-700">{finding}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Immediate Actions */}
                    <div className="bg-white border border-gray-200 rounded-lg p-5 shadow-sm">
                      <div className="flex items-center mb-3">
                        <Lightbulb className="w-5 h-5 text-amber-500 mr-2" />
                        <h4 className="font-medium text-gray-900">Immediate Actions</h4>
                      </div>
                      <ul className="space-y-2">
                        {results.immediate_actions.map((action, index) => (
                          <li key={index} className="flex items-start">
                            <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                            <span className="text-sm text-gray-700">{action}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Historical Context */}
                  {results.past_incidents && results.past_incidents.length > 0 && (
                    <div className="bg-white border border-gray-200 rounded-lg p-5 shadow-sm mb-6">
                      <div className="flex items-center mb-4">
                        <History className="w-5 h-5 text-blue-500 mr-2" />
                        <h4 className="font-medium text-gray-900">Similar Past Incidents</h4>
                        <span className="ml-2 text-sm text-gray-500">({results.past_incidents.length} found)</span>
                      </div>
                      <div className="space-y-3">
                        {results.past_incidents.slice(0, 3).map((incident, index) => (
                          <div key={index} className="border border-gray-100 rounded-lg p-4 hover:bg-gray-50 transition-colors">
                            <div className="flex items-start justify-between mb-2">
                              <div className="flex items-center">
                                <span className="font-medium text-gray-900 mr-3">{incident.incident_id}</span>
                                <div className={`px-2 py-1 rounded text-xs font-medium ${
                                  incident.similarity_score >= 3 ? 'bg-red-100 text-red-800' :
                                  incident.similarity_score >= 2 ? 'bg-yellow-100 text-yellow-800' :
                                  'bg-green-100 text-green-800'
                                }`}>
                                  {incident.similarity_score}/5 match
                                </div>
                              </div>
                              <span className="text-sm text-gray-500">{incident.duration_hours}h</span>
                            </div>
                            <p className="text-sm text-gray-700 mb-2">{incident.root_cause}</p>
                            <p className="text-sm text-gray-600 italic">Resolution: {incident.resolution}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              )}

              {/* Prevention & Follow-up */}
              <div className="bg-white border border-gray-200 rounded-lg p-5 shadow-sm">
                <div className="flex items-center mb-3">
                  <Shield className="w-5 h-5 text-green-500 mr-2" />
                  <h4 className="font-medium text-gray-900">Prevention Strategy</h4>
                </div>
                <div className="space-y-2">
                  {results.preventive_measures.map((measure, index) => (
                    <div key={index} className="flex items-start">
                      <div className="w-2 h-2 bg-green-400 rounded-full mt-2 mr-3 flex-shrink-0"></div>
                      <span className="text-sm text-gray-700">{measure}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="modal-footer">
          <div className="flex flex-between flex-center w-full">
            <div>
              {results && (results as any)?._cached && (
                <button 
                  onClick={async () => {
                    setResults(null);
                    setProgress({ step: 'initializing', message: 'Regenerating analysis...', progress: 0 });
                    setLoading(true);
                    setError(null);
                    
                    try {
                      setProgress({ step: 'analyzing', message: 'AI regenerating analysis...', progress: 50 });
                      
                      // Force regenerate using non-streaming API
                      const result = await incidentApi.analyzeIncident(incidentId, true);
                      setResults({ ...result, _cached: false });
                      setLoading(false);
                      setProgress({ step: 'completed', message: 'Fresh analysis complete!', progress: 100 });
                    } catch (err: any) {
                      console.error('Regeneration error:', err);
                      setError('Failed to regenerate analysis. Please try again.');
                      setLoading(false);
                      setProgress({ step: 'error', message: 'Regeneration failed', progress: 0 });
                    }
                  }}
                  className="btn btn-primary btn-sm flex-center flex-gap-1"
                  disabled={loading}
                >
                  🔄 Regenerate Analysis
                </button>
              )}
            </div>
            <button onClick={onClose} className="btn btn-secondary btn-md">
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisModal;