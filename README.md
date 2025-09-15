# IncidentHub Pro - Modern Incident Management Portal

A professional, responsive incident management system with AI-powered analysis capabilities. Built with FastAPI (Python) backend and React (TypeScript) frontend.

## Features

- **Modern Dashboard**: Clean, responsive interface with real-time incident tracking
- **AI-Powered Analysis**: Mock AI incident analyzer with intelligent suggestions
- **Document Generation**: Automated RCA and Post-Mortem report generation
- **Dynamic Actions**: Context-sensitive actions based on incident status
- **Real-time Updates**: Live incident status updates and timeline tracking
- **Advanced Filtering**: Search, filter by status, priority, and team
- **Professional Design**: Mobile-first responsive design with Tailwind CSS

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - SQL toolkit and ORM
- **SQLite** - Development database (easily upgradeable to PostgreSQL)
- **ReportLab** - PDF document generation
- **Pydantic** - Data validation and settings management

### Frontend
- **React 18** with TypeScript
- **TanStack Query** - Data fetching and caching
- **React Router** - Client-side routing
- **Tailwind CSS** - Utility-first CSS framework
- **Lucide React** - Modern icon library

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Seed the database with sample data:
```bash
cd app
python seed_data.py
```

5. Start the FastAPI server:
```bash
uvicorn app.working_main:app --host 0.0.0.0 --port 8001 --reload
```

The API will be available at `http://localhost:8001`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install --legacy-peer-deps
```

3. Start the development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## API Documentation

Once the backend is running, visit `http://localhost:8001/docs` for interactive API documentation.

### Key Endpoints

- `GET /api/incidents` - List all incidents with pagination
- `GET /api/incidents/{id}` - Get incident details
- `POST /api/incidents` - Create new incident
- `PUT /api/incidents/{id}` - Update incident
- `POST /api/incidents/{id}/analyze` - Trigger AI analysis
- `GET /api/incidents/{id}/rca-document` - Download RCA PDF
- `GET /api/incidents/{id}/postmortem-document` - Download Post-Mortem PDF
- `GET /api/teams` - Get list of teams

## Project Structure

```
ai-incident-analyzer/
├── backend/
│   ├── app/
│   │   ├── models/          # Pydantic models
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── database.py      # Database configuration
│   │   ├── main.py          # FastAPI application
│   │   └── seed_data.py     # Database seeder
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── types/           # TypeScript types
│   │   ├── utils/           # API utilities
│   │   └── App.tsx
│   ├── public/
│   └── package.json
└── README.md
```

## Key Features Detail

### Dashboard
- Responsive card-based incident display
- Real-time statistics (Open, In Progress, Critical, Closed)
- Advanced search and filtering
- Auto-refresh every 30 seconds

### Incident Detail View
- Comprehensive incident information
- Timeline with updates and comments
- Dynamic action buttons based on status:
  - **Open/In Progress**: AI Analyzer button
  - **Closed**: RCA and Post-Mortem download buttons
- Status change functionality
- Affected systems and impact assessment

### AI Analysis (Mock Implementation)
- Realistic analysis based on incident priority
- Potential causes identification
- Suggested remediation actions
- Severity assessment and resolution time estimates

### Document Generation
- **RCA Documents**: Technical root cause analysis reports
- **Post-Mortem Reports**: Comprehensive learning-focused reports
- Professional PDF formatting with proper styling

## Sample Data

The system includes 15 realistic incident scenarios covering:
- Database connectivity issues
- Security alerts and breaches
- Infrastructure failures
- Application performance problems
- Network connectivity issues
- System maintenance overruns

## Development Notes

- Backend uses SQLite for development (easily upgradeable to PostgreSQL)
- Frontend implements proper error handling and loading states
- All API calls are cached and optimized with TanStack Query
- Responsive design works on mobile, tablet, and desktop
- Code follows modern React patterns with TypeScript

## Production Considerations

For production deployment:
1. Switch to PostgreSQL or another production database
2. Add authentication and authorization
3. Implement proper logging and monitoring
4. Add comprehensive error tracking
5. Set up CI/CD pipelines
6. Configure proper CORS policies
7. Add rate limiting and security headers

## Contributing

1. Follow existing code style and patterns
2. Ensure responsive design principles
3. Add proper TypeScript types
4. Include error handling for all API calls
5. Write meaningful commit messages

## License

This project is for demonstration purposes. Feel free to adapt and extend for your needs.