import React from 'react';
import { Clock, User, Users, Calendar, Brain, Download } from 'lucide-react';
import { Incident } from '../types/incident';

interface IncidentRowProps {
  incident: Incident;
  onRowClick: () => void;
}

const IncidentRow: React.FC<IncidentRowProps> = ({ 
  incident, 
  onRowClick
}) => {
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

  const formatStatus = (status: string) => {
    switch (status.toLowerCase()) {
      case 'in progress': return 'In-Progress';
      default: return status;
    }
  };

  return (
    <tr className="incident-row border-b border-gray-200 hover:bg-gray-50" onClick={onRowClick}>
      <td className="p-4">
        <div className="flex flex-center flex-gap-2">
          <div className={`priority-indicator ${getPriorityColor(incident.priority)}`} />
          <span className="font-medium text-gray-900">{incident.incident_id}</span>
        </div>
      </td>
      
      <td className="p-4">
        <div className="max-w-xs">
          <h4 className="font-medium text-gray-900 mb-1">{incident.title}</h4>
          <p className="text-sm text-gray-600 line-clamp-2">
            {incident.description.substring(0, 100)}...
          </p>
        </div>
      </td>
      
      <td className="p-4">
        <span className={`status-badge ${getStatusColor(incident.status)}`}>
          {formatStatus(incident.status)}
        </span>
      </td>
      
      <td className="p-4">
        <span className={`text-sm font-medium ${
          incident.priority === 'Critical' ? 'text-red-600' :
          incident.priority === 'High' ? 'text-orange-600' :
          incident.priority === 'Medium' ? 'text-yellow-600' :
          'text-green-600'
        }`}>
          {incident.priority}
        </span>
      </td>
      
      <td className="p-4">
        <div className="text-sm">
          <div className="text-gray-900">{incident.team?.name || 'Unassigned'}</div>
          <div className="text-gray-500">{incident.assignee || 'No assignee'}</div>
        </div>
      </td>
      
      <td className="p-4 text-sm text-gray-500">
        <div>{formatDate(incident.created_at)}</div>
        <div>Updated: {formatDate(incident.updated_at)}</div>
      </td>
      
      <td className="p-4">
        <div className="text-sm text-gray-500">
          Click row to view details
        </div>
      </td>
    </tr>
  );
};

export default IncidentRow;