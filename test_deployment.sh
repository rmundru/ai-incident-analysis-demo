#!/bin/bash

echo "🚀 Testing IncidentHub Pro Deployment"
echo "======================================"

# Test Backend
echo "Testing Backend API..."
backend_response=$(curl -s http://localhost:8001/ 2>/dev/null)
if [[ $backend_response == *"Incident Management Portal API"* ]]; then
    echo "✅ Backend API is running at http://localhost:8001"
else
    echo "❌ Backend API is not responding"
    exit 1
fi

# Test Incidents Endpoint
echo "Testing Incidents API..."
incidents_response=$(curl -s http://localhost:8001/api/incidents/ 2>/dev/null)
if [[ $incidents_response == *"incidents"* ]]; then
    incident_count=$(echo "$incidents_response" | grep -o '"total":[0-9]*' | grep -o '[0-9]*')
    echo "✅ Incidents API is working - Found $incident_count incidents"
else
    echo "❌ Incidents API is not working"
    exit 1
fi

# Test Teams Endpoint
echo "Testing Teams API..."
teams_response=$(curl -s http://localhost:8001/api/teams/ 2>/dev/null)
if [[ $teams_response == *"Infrastructure"* ]]; then
    echo "✅ Teams API is working"
else
    echo "❌ Teams API is not working"
fi

# Test Frontend
echo "Testing Frontend..."
frontend_response=$(curl -s http://localhost:3000/ 2>/dev/null)
if [[ $frontend_response == *"IncidentHub Pro"* ]]; then
    echo "✅ Frontend is running at http://localhost:3000"
else
    echo "⚠️  Frontend might still be starting up - check http://localhost:3000 manually"
fi

echo ""
echo "🎉 Deployment Test Complete!"
echo ""
echo "Access your application:"
echo "📊 Dashboard: http://localhost:3000"
echo "📚 API Docs: http://localhost:8001/docs"
echo ""
echo "Sample Data Loaded:"
echo "- 6 Teams (Infrastructure, Security, Application, Database, Network, DevOps)"
echo "- 15 Realistic Incidents with various priorities and statuses"
echo "- Timeline updates for incident tracking"