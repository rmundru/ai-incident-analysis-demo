#!/bin/bash

echo "Starting IncidentHub Pro Backend..."

# Navigate to backend directory
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if database exists, if not, seed it
if [ ! -f "incidents.db" ]; then
    echo "Database not found. Seeding with sample data..."
    python -m app.seed_data
fi

# Start the FastAPI server
echo "Starting FastAPI server on http://localhost:8001"
echo "API Documentation available at http://localhost:8001/docs"
uvicorn app.working_main:app --reload --host 0.0.0.0 --port 8001