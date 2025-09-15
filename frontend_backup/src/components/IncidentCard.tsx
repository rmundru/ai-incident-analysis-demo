import React from 'react';
import { Clock, User, Users, Calendar } from 'lucide-react';
import { Incident } from '../types/incident';
import StatusBadge from './StatusBadge';
import PriorityIndicator from './PriorityIndicator';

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

  const truncateText = (text: string, maxLength: number) => {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
  };

  return (
    <div
      className="incident-card p-6 cursor-pointer"
      onClick={onClick}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <PriorityIndicator priority={incident.priority} />
          <div>
            <h3 className="font-semibold text-gray-900 text-lg">
              {incident.incident_id}
            </h3>
            <StatusBadge status={incident.status} />
          </div>
        </div>
        <div className="text-sm text-gray-500 text-right">
          <div className="flex items-center gap-1">
            <Calendar className="w-4 h-4" />
            {formatDate(incident.created_at)}
          </div>
        </div>
      </div>

      {/* Title and Description */}
      <div className="mb-4">
        <h4 className="font-medium text-gray-900 mb-2 line-clamp-2">
          {incident.title}
        </h4>
        <p className="text-gray-600 text-sm line-clamp-3">
          {truncateText(incident.description, 150)}
        </p>
      </div>

      {/* Assignment Info */}
      <div className="flex items-center justify-between text-sm text-gray-500">
        <div className="flex items-center gap-4">
          {incident.team && (
            <div className="flex items-center gap-1">
              <Users className="w-4 h-4" />
              <span>{incident.team.name}</span>
            </div>
          )}
          {incident.assignee && (
            <div className="flex items-center gap-1">
              <User className="w-4 h-4" />
              <span>{incident.assignee}</span>
            </div>
          )}
        </div>
        
        <div className="flex items-center gap-1">
          <Clock className="w-4 h-4" />
          <span>Updated {formatDate(incident.updated_at)}</span>
        </div>
      </div>

      {/* Affected Systems */}
      {incident.affected_systems && (
        <div className="mt-3 pt-3 border-t border-gray-100">
          <p className="text-xs text-gray-500 mb-1">Affected Systems:</p>
          <p className="text-sm text-gray-700">
            {truncateText(incident.affected_systems, 100)}
          </p>
        </div>
      )}
    </div>
  );
};

export default IncidentCard;