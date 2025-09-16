import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import ReactMarkdown from 'react-markdown';
import { 
  ArrowLeft, 
  Brain, 
  AlertTriangle, 
  Target,
  Settings,
  Zap,
  BarChart3,
  Activity,
  Download,
  RefreshCw,
  Gauge,
  AlertCircle,
  FileText
} from 'lucide-react';
import { incidentApi } from '../utils/api';

const AnalysisResults: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [isAnimating, setIsAnimating] = useState(false);

  const { data: incident, isLoading: incidentLoading } = useQuery({
    queryKey: ['incident', id],
    queryFn: () => incidentApi.getIncident(Number(id)),
    enabled: !!id,
  });

  const { data: analysis, isLoading: analysisLoading, error, refetch: refetchAnalysis } = useQuery({
    queryKey: ['analysis', id],
    queryFn: async () => {
      try {
        const cached = await incidentApi.getCachedAnalysis(Number(id));
        if (cached) {
          return { ...cached, _cached: true };
        }
      } catch (err: any) {
        if (err.response?.status !== 404) {
          console.error('Error fetching cached analysis:', err);
        }
      }
      return null;
    },
    enabled: !!id,
    staleTime: 5 * 60 * 1000,
    gcTime: 10 * 60 * 1000,
  });

  const handleBack = () => {
    navigate(`/incidents/${id}`);
  };

  const refreshAnalysis = async () => {
    setIsAnimating(true);
    try {
      await incidentApi.analyzeIncident(Number(id), true);
      await refetchAnalysis();
    } catch (error: any) {
      console.error('Error refreshing analysis:', error);
      let errorMessage = 'Failed to refresh analysis. Please try again.';
      if (error.response?.status === 408) {
        errorMessage = 'Analysis timeout - the AI took too long to respond. Please try again.';
      } else if (error.response?.status === 500) {
        errorMessage = 'Analysis service is temporarily unavailable. Please try again in a few minutes.';
      }
      alert(errorMessage);
    } finally {
      setTimeout(() => setIsAnimating(false), 2000);
    }
  };

  if (incidentLoading || analysisLoading) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '400px'}}>
          <div className="card-body">
            <div className="flex-center mb-3">
              <div className="loading-spinner"></div>
            </div>
            <h3 className="text-xl font-semibold text-primary mb-2">🧠 AI Analysis in Progress</h3>
            <p className="text-secondary">Processing incident data with advanced algorithms...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '500px'}}>
          <div className="card-body">
            <div className="flex-center mb-4">
              <AlertTriangle className="w-12 h-12 text-critical" />
            </div>
            <h2 className="text-2xl font-bold text-primary mb-2">⚠️ Analysis Failed</h2>
            <p className="text-secondary mb-6">Unable to generate AI analysis for this incident.</p>
            <div className="space-y-3">
              <button onClick={refreshAnalysis} className="btn btn-primary w-full flex-center flex-gap-2">
                <RefreshCw className="w-4 h-4" />
                Retry Analysis
              </button>
              <button onClick={handleBack} className="btn btn-secondary w-full flex-center flex-gap-2">
                <ArrowLeft className="w-4 h-4" />
                Back to Incident
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!analysis || !incident) {
    return (
      <div className="min-h-screen bg-bg-subtle flex-center">
        <div className="card text-center" style={{maxWidth: '500px'}}>
          <div className="card-body">
            <div className="flex-center mb-4">
              <FileText className="w-12 h-12 text-muted" />
            </div>
            <h2 className="text-2xl font-bold text-primary mb-2">🔍 No Analysis Available</h2>
            <p className="text-secondary mb-6">Analysis has not been generated for this incident yet.</p>
            <button onClick={handleBack} className="btn btn-primary w-full flex-center flex-gap-2">
              <ArrowLeft className="w-4 h-4" />
              Back to Incident
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-bg-subtle">
      <div className="p-4">
        {/* Header */}
        <div className="card mb-4">
          <div className="card-body">
            <div className="flex flex-between flex-center">
              <div className="flex flex-center flex-gap-3">
                <button onClick={handleBack} className="btn btn-ghost btn-sm flex-center flex-gap-1">
                  <ArrowLeft className="w-4 h-4" />
                  Back to Incident
                </button>
                <div>
                  <h1 className="text-3xl font-bold text-primary flex-center flex-gap-2 mb-1">
                    <Brain className={`w-7 h-7 ${isAnimating ? 'loading-spinner' : ''}`} />
                    AI Analysis Results
                  </h1>
                  <p className="text-secondary flex-center flex-gap-2">
                    <span className="status-badge status-open">{incident.incident_id}</span>
                    {incident.title}
                  </p>
                </div>
              </div>
              <div className="flex flex-center flex-gap-2">
                <button onClick={refreshAnalysis} className="btn btn-secondary btn-sm flex-center flex-gap-1">
                  <RefreshCw className={`w-4 h-4 ${isAnimating ? 'animate-spin' : ''}`} />
                  Refresh
                </button>
                <span className={`priority-badge priority-${incident.priority?.toLowerCase() || 'medium'}`}>
                  {incident.priority} Priority
                </span>
                <span className={`status-badge status-${(analysis.confidence_assessment?.level || 'medium').toLowerCase()}`}>
                  <Gauge className="w-4 h-4" />
                  {analysis.confidence_assessment?.level || 'Medium'} Confidence
                </span>
                {analysis._cached && (
                  <span className="status-badge status-resolved">📋 Cached</span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Analysis Content */}
        <div className="space-y-4">
          {/* Quick Actions Bar */}
          <div className="card">
            <div className="card-body">
              <div className="flex flex-between flex-center">
                <div>
                  <h3 className="font-semibold text-primary">Analysis Actions</h3>
                  <p className="text-secondary text-sm">Download reports or regenerate analysis</p>
                </div>
                <div className="flex flex-center flex-gap-2">
                  <button
                    onClick={async () => {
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
                        alert('Failed to download SRE Analysis. Please try again.');
                      }
                    }}
                    className="btn btn-secondary btn-sm flex-center flex-gap-1"
                  >
                    <Download className="w-4 h-4" />
                    Download PDF
                  </button>
                  <button
                    onClick={refreshAnalysis}
                    disabled={isAnimating}
                    className="btn btn-primary btn-sm flex-center flex-gap-1"
                  >
                    <RefreshCw className={`w-4 h-4 ${isAnimating ? 'animate-spin' : ''}`} />
                    {isAnimating ? 'Analyzing...' : 'Re-analyze'}
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Main Analysis Content - Simplified Full-Width Layout */}
          {analysis.sre_incident_report ? (
            <div style={{
              background: 'var(--color-white)',
              border: '1px solid var(--color-border-default)',
              borderRadius: 'var(--radius-md)',
              boxShadow: 'var(--shadow-default)',
              width: '100%',
              overflow: 'hidden'
            }}>
              {/* Header */}
              <div style={{
                padding: 'var(--space-3) var(--space-4)',
                borderBottom: '1px solid var(--color-border-default)',
                background: 'var(--color-white)'
              }}>
                <div className="flex flex-between flex-center">
                  <div>
                    <h2 className="text-xl font-semibold flex flex-center flex-gap-2">
                      <AlertCircle className="w-5 h-5 text-critical" />
                      SRE Incident Report
                    </h2>
                    <p className="text-secondary text-sm mt-1">AI-Generated Analysis & Response Plan</p>
                  </div>
                  <div className="flex flex-center flex-gap-2">
                    {analysis._cached && (
                      <span className="status-badge status-resolved">📋 Cached</span>
                    )}
                    <span className={`status-badge status-${(analysis.confidence_assessment?.level || 'medium').toLowerCase()}`}>
                      <Gauge className="w-4 h-4" />
                      {analysis.confidence_assessment?.level || 'Medium'} Confidence
                    </span>
                  </div>
                </div>
              </div>
              
              {/* Content */}
              <div style={{
                padding: 'var(--space-4)',
                background: 'var(--color-white)',
                width: '100%',
                maxHeight: '70vh',
                overflowY: 'auto'
              }}>
                <div style={{
                  width: '100%',
                  lineHeight: '1.8',
                  fontSize: '16px',
                  color: 'var(--color-text-primary)'
                }}>
                  <ReactMarkdown 
                    components={{
                      h1: ({children}) => (
                        <h1 style={{
                          fontSize: '28px',
                          fontWeight: 'bold',
                          color: 'var(--color-text-primary)',
                          marginBottom: '24px',
                          marginTop: '0',
                          paddingBottom: '12px',
                          borderBottom: '2px solid var(--color-border-default)',
                          width: '100%',
                          display: 'flow-root', // Modern BFC creation
                          contain: 'layout style' // Prevents layout interference
                        }}>
                          {children}
                        </h1>
                      ),
                      h2: ({children}) => (
                        <h2 style={{
                          fontSize: '24px',
                          fontWeight: '600',
                          color: 'var(--color-text-primary)',
                          marginBottom: '16px',
                          marginTop: '32px',
                          width: '100%',
                          display: 'flow-root',
                          contain: 'layout style'
                        }}>
                          {children}
                        </h2>
                      ),
                      h3: ({children}) => (
                        <h3 style={{
                          fontSize: '20px',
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
                          fontSize: '18px',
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
                          lineHeight: '1.7',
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
                          fontSize: '14px',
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
                          fontSize: '14px',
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
                    {analysis.sre_incident_report}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          ) : (
            /* Legacy Analysis Display */
            <div className="space-y-4">
              {/* Root Cause Card */}
              <div className="card">
                <div className="card-header">
                  <h3 className="text-xl font-semibold flex flex-center flex-gap-2">
                    <Target className="w-6 h-6 text-critical" />
                    Root Cause Analysis
                  </h3>
                </div>
                <div className="card-body">
                  <p className="text-primary leading-relaxed">
                    {analysis.root_cause_hypothesis || "No analysis available"}
                  </p>
                </div>
              </div>

              {/* Technical Findings Card */}
              <div className="card">
                <div className="card-header">
                  <h3 className="text-lg font-semibold flex flex-center flex-gap-2">
                    <Settings className="w-5 h-5" />
                    Technical Findings
                  </h3>
                </div>
                <div className="card-body">
                  <div className="space-y-3">
                    {analysis.technical_findings?.map((finding, index) => (
                      <div key={index} className="flex items-start flex-gap-2">
                        <div className="priority-indicator priority-medium mt-1 flex-shrink-0"></div>
                        <span className="text-primary text-sm">{finding}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Immediate Actions Card */}
              <div className="card">
                <div className="card-header">
                  <h3 className="text-xl font-semibold flex flex-center flex-gap-2">
                    <Zap className="w-6 h-6 text-high" />
                    Immediate Actions
                  </h3>
                </div>
                <div className="card-body">
                  <div className="space-y-3">
                    {analysis.immediate_actions?.map((action, index) => (
                      <div key={index} className="flex items-start flex-gap-2 p-3 bg-bg-subtle rounded border-l-4 border-high">
                        <div className="priority-indicator priority-high mt-1 flex-shrink-0"></div>
                        <span className="text-primary text-sm leading-relaxed">{action}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Analysis Summary */}
          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold flex flex-center flex-gap-2">
                <BarChart3 className="w-5 h-5" />
                Analysis Summary
              </h3>
            </div>
            <div className="card-body">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-primary">
                    {analysis.confidence_assessment?.level || 'Medium'}
                  </div>
                  <div className="text-sm text-secondary">Confidence Level</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-primary">{incident.priority}</div>
                  <div className="text-sm text-secondary">Priority</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-primary">
                    {analysis.estimated_resolution_time || 'Unknown'}
                  </div>
                  <div className="text-sm text-secondary">Est. Resolution</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-primary">{incident.status}</div>
                  <div className="text-sm text-secondary">Status</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisResults;