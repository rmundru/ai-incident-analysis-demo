import React from 'react';

interface StatusBadgeProps {
  status: 'Open' | 'In Progress' | 'Resolved' | 'Closed';
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const getStatusStyles = (status: string) => {
    switch (status.toLowerCase()) {
      case 'open':
        return 'bg-red-100 text-red-800';
      case 'in progress':
        return 'bg-orange-100 text-orange-800';
      case 'resolved':
        return 'bg-blue-100 text-blue-800';
      case 'closed':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <span className={`status-badge ${getStatusStyles(status)}`}>
      {status}
    </span>
  );
};

export default StatusBadge;