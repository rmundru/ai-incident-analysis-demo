#!/bin/bash

echo "Starting IncidentHub Pro Frontend..."

# Navigate to frontend directory
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install --legacy-peer-deps
fi

# Start the React development server
echo "Starting React development server on http://localhost:3000"
npm start