import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Filter } from 'lucide-react';
import { Incident } from '../types/incident';
import IncidentRow from './IncidentRow';
import { incidentApi } from '../utils/api';

interface IncidentTableProps {
  incidents: Incident[];
  loading?: boolean;
}

const IncidentTable: React.FC<IncidentTableProps> = ({ incidents, loading = false }) => {
  const navigate = useNavigate();
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [priorityFilter, setPriorityFilter] = useState<string>('all');

  const filteredIncidents = incidents.filter(incident => {
    const matchesSearch = 
      incident.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      incident.incident_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      incident.description.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesStatus = statusFilter === 'all' || incident.status === statusFilter;
    const matchesPriority = priorityFilter === 'all' || incident.priority === priorityFilter;
    
    return matchesSearch && matchesStatus && matchesPriority;
  });

  const handleRowClick = (incident: Incident) => {
    navigate(`/incidents/${incident.id}`);
  };

  if (loading) {
    return (
      <div className="table-container">
        <div className="p-8 text-center">
          <div className="loading-spinner mx-auto mb-4"></div>
          <p className="text-gray-600">Loading incidents...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      {/* Header with search and filters */}
      <div className="card-header">
        <div className="flex justify-between items-center mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-1">All Incidents</h2>
            <p className="text-sm text-gray-500">
              {filteredIncidents.length} of {incidents.length} incidents
            </p>
          </div>
          <div className="flex flex-center flex-gap-2">
            <div className="status-badge status-resolved">
              Total: {incidents.length}
            </div>
            <div className="status-badge status-open">
              Open: {incidents.filter(i => i.status === 'Open').length}
            </div>
            <div className="status-badge status-in-progress">
              In Progress: {incidents.filter(i => i.status === 'In Progress').length}
            </div>
            <div className="status-badge status-resolved">
              Resolved: {incidents.filter(i => i.status === 'Resolved').length}
            </div>
            <div className="status-badge status-closed">
              Closed: {incidents.filter(i => i.status === 'Closed').length}
            </div>
          </div>
        </div>
        
        {/* Search and Filters */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 min-w-0 input-group">
            <Search className="input-icon w-4 h-4" />
            <input
              type="text"
              placeholder="Search incidents..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="form-input"
            />
          </div>

          <div className="flex gap-3">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="form-select min-w-0"
              style={{ minWidth: '140px' }}
            >
              <option value="all">All Statuses</option>
              <option value="Open">Open</option>
              <option value="In Progress">In Progress</option>
              <option value="Resolved">Resolved</option>
              <option value="Closed">Closed</option>
            </select>

            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="form-select min-w-0"
              style={{ minWidth: '140px' }}
            >
              <option value="all">All Priorities</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="table">
          <thead className="bg-gray-50">
            <tr>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Incident ID
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Title & Description
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Priority
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Team & Assignee
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Created / Updated
              </th>
              <th className="p-4 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                View Details
              </th>
            </tr>
          </thead>
          <tbody>
            {filteredIncidents.length === 0 ? (
              <tr>
                <td colSpan={7} className="p-8 text-center">
                  <Filter className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No incidents found</h3>
                  <p className="text-gray-600">Try adjusting your search or filter criteria.</p>
                </td>
              </tr>
            ) : (
              filteredIncidents.map((incident) => (
                <IncidentRow
                  key={incident.id}
                  incident={incident}
                  onRowClick={() => handleRowClick(incident)}
                />
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default IncidentTable;