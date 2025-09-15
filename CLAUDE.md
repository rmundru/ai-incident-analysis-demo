# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

IncidentHub Pro is an AI-powered incident management system with:
- **Backend**: FastAPI with SQLAlchemy ORM, SQLite database
- **Frontend**: React 18 with TypeScript, TanStack Query, Tailwind CSS
- **AI Features**: Agentic workflow service for incident analysis and document generation

## Development Commands

### Backend Setup & Run
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed_data  # Seed database with sample data
uvicorn app.working_main:app --reload --host 0.0.0.0 --port 8001
```

### Local LLM Setup (Optional)
For offline AI analysis using local models:
```bash
# Install Ollama
brew install ollama  # macOS
# or curl -fsSL https://ollama.ai/install.sh | sh  # Linux

# Start Ollama service
ollama serve

# Download a lightweight model
ollama pull llama3.2:3b  # 3.2GB, good balance
# or ollama pull llama3.2:1b  # 1.7GB, fastest
```

### Frontend Setup & Run
```bash
cd frontend
npm install --legacy-peer-deps
npm start  # Runs on http://localhost:3000
npm run build
npm test
```

### Quick Start Scripts
- `./start-backend.sh` - Automated backend setup and start
- `./start-frontend.sh` - Automated frontend setup and start

### Testing
- **Backend**: `python test_backend.py` (basic database connectivity test)
- **LangGraph Workflow**: `python test_langgraph_workflow.py` (basic AI workflow test)
- **Comprehensive Tests**: `python test_comprehensive_workflow.py` (full workflow testing)
- **Ollama Demo**: `python demo_ollama_workflow.py` (test with local LLM)
- **Frontend**: `npm test` (React Testing Library)  
- **API Docs**: http://localhost:8001/docs (when backend running)

## Architecture

### Backend Structure (`backend/app/`)
- `working_main.py` - Main FastAPI application with all routes
- `models/` - Pydantic response models
- `routes/` - API endpoint handlers (modular structure)
- `services/` - Business logic layer
  - `agentic_workflow.py` - Core AI analysis orchestration (with LangGraph integration)
  - `langgraph_workflow.py` - LangGraph-based workflow for local LLM analysis
  - `llm_service.py` - Traditional LLM interaction layer (fallback)
  - `incident_service.py` - Incident-specific business logic
  - `document_service.py` - Report generation
- `database.py` - SQLAlchemy models and configuration
- `seed_data.py` - Database initialization with sample data

### Frontend Structure (`frontend/src/`)
- `App.tsx` - Main router with QueryClient setup
- `pages/` - Route components (Dashboard, IncidentDetail)
- `components/` - Reusable UI components
- `types/incident.ts` - TypeScript type definitions
- `utils/api.ts` - API client functions

### Key Features
- **Agentic AI Workflow**: LangGraph-based multi-step analysis with local LLM support
  - Gathers data from CSV files: logs, metrics, change control, past incidents
  - Uses Ollama for local model inference (no internet required)
  - Falls back to traditional analysis if local LLM unavailable
- **Document Generation**: Automated RCA and Post-Mortem reports for closed incidents
- **Real-time Updates**: TanStack Query for caching and data synchronization
- **Status Management**: Dynamic actions based on incident status

### Database Schema
- **Teams**: id, name, description
- **Incidents**: incident_id, title, description, status, priority, assigned_team_id, timestamps
- **IncidentUpdates**: timeline entries for incidents

### API Endpoints
- `GET /api/incidents/` - List incidents with pagination
- `GET /api/incidents/{id}` - Get incident details
- `POST /api/incidents/{id}/analyze` - Trigger AI analysis (Open/In Progress only)
- `GET /api/incidents/{id}/rca` - Download RCA document (Closed only)
- `GET /api/incidents/{id}/postmortem` - Download Post-Mortem document (Closed only)
- `GET /api/teams/` - List all teams

### Data Sources
The agentic workflow reads from CSV files in `backend/data/`:
- `incident_details.csv` - Incident metadata
- `logs.csv` - System logs
- `metrics.csv` - Performance metrics
- `change_control.csv` - Change management data
- `past_incidents.csv` - Historical incident data

## Development Notes

- Frontend uses `--legacy-peer-deps` for npm installation due to React 19 compatibility
- Backend database auto-creates tables on startup
- Sample data includes 15 realistic incident scenarios
- **AI Analysis**: 
  - Primary: LangGraph workflow with local Ollama models (llama3.2:1b/3b recommended)
  - Fallback: Traditional mock analysis if Ollama unavailable
  - Models run locally - no internet required for analysis
- Document generation creates downloadable text files
- CORS configured for localhost:3000 frontend access

### AI Workflow Configuration
```python
# Use LangGraph with local model (default)
workflow = AgenticWorkflowService(use_langgraph=True, model_name="llama3.2:3b")

# Use traditional mock analysis
workflow = AgenticWorkflowService(use_langgraph=False)
```