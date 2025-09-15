import React from 'react';
import { Clock, User, Users, Calendar } from 'lucide-react';
import { Incident } from '../types/incident';

interface IncidentCardProps {
  incident: Incident;
  onClick: () => void;
}

const IncidentCard: React.FC<IncidentCardProps> = ({ incident, onClick }) => {
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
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

  return (
    <div className="incident-card" onClick={onClick}>
      <div className="flex flex-between mb-4">
        <div className="flex flex-center flex-gap-3">
          <div className={`priority-indicator ${getPriorityColor(incident.priority)}`} />
          <div>
            <h3 className="font-semibold text-gray-900 text-xl">
              {incident.incident_id}
            </h3>
            <span className={`status-badge ${getStatusColor(incident.status)}`}>
              {incident.status}
            </span>
          </div>
        </div>
        <div className="text-sm text-gray-500">
          <div className="flex flex-center flex-gap-1">
            <Calendar className="w-4 h-4" />
            {formatDate(incident.created_at)}
          </div>
        </div>
      </div>

      <div className="mb-4">
        <h4 className="font-medium text-gray-900 mb-4">
          {incident.title}
        </h4>
        <p className="text-gray-600 text-sm line-clamp-3">
          {incident.description.substring(0, 150)}...
        </p>
      </div>

      <div className="flex flex-between text-sm text-gray-500">
        <div className="flex flex-center flex-gap-4">
          {incident.team && (
            <div className="flex flex-center flex-gap-1">
              <Users className="w-4 h-4" />
              <span>{incident.team.name}</span>
            </div>
          )}
          {incident.assignee && (
            <div className="flex flex-center flex-gap-1">
              <User className="w-4 h-4" />
              <span>{incident.assignee}</span>
            </div>
          )}
        </div>
        
        <div className="flex flex-center flex-gap-1">
          <Clock className="w-4 h-4" />
          <span>Updated {formatDate(incident.updated_at)}</span>
        </div>
      </div>
    </div>
  );
};

export default IncidentCard;