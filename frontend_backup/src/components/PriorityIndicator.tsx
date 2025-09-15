import React from 'react';

interface PriorityIndicatorProps {
  priority: 'Critical' | 'High' | 'Medium' | 'Low';
  showLabel?: boolean;
}

const PriorityIndicator: React.FC<PriorityIndicatorProps> = ({ priority, showLabel = false }) => {
  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical':
        return 'bg-red-500';
      case 'high':
        return 'bg-orange-500';
      case 'medium':
        return 'bg-yellow-500';
      case 'low':
        return 'bg-green-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getPriorityTextColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical':
        return 'text-red-700';
      case 'high':
        return 'text-orange-700';
      case 'medium':
        return 'text-yellow-700';
      case 'low':
        return 'text-green-700';
      default:
        return 'text-gray-700';
    }
  };

  return (
    <div className="flex items-center gap-2">
      <div className={`priority-indicator ${getPriorityColor(priority)}`} />
      {showLabel && (
        <span className={`text-sm font-medium ${getPriorityTextColor(priority)}`}>
          {priority}
        </span>
      )}
    </div>
  );
};

export default PriorityIndicator;