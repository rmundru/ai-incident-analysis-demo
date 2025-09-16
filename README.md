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

## EC2 Production Deployment

### Prerequisites

- AWS Account with EC2 access
- Key pair for SSH access
- Domain name (optional, for custom domain setup)

### EC2 Instance Requirements

**Recommended Instance Type**: `t3.medium` (2 vCPUs, 4 GB RAM)
- **Minimum**: `t3.small` (2 vCPUs, 2 GB RAM)
- **For high traffic**: `t3.large` or higher

**Operating System**: Ubuntu 22.04 LTS (recommended)

### Step 1: Launch EC2 Instance

1. **Launch Instance**:
   ```bash
   # Via AWS Console:
   # - Choose Ubuntu 22.04 LTS AMI
   # - Select instance type (t3.medium recommended)
   # - Configure security group (see Security Configuration below)
   # - Launch with your key pair
   ```

2. **Security Group Configuration**:
   ```bash
   # Inbound Rules:
   # SSH (22) - Your IP only
   # HTTP (80) - 0.0.0.0/0 (for frontend)
   # HTTPS (443) - 0.0.0.0/0 (if using SSL)
   # Custom TCP (8001) - 0.0.0.0/0 (for API)
   # Custom TCP (3000) - 0.0.0.0/0 (for development, close in production)
   ```

### Step 2: Initial Server Setup

1. **Connect to Instance**:
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-public-ip
   ```

2. **Update System**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

3. **Install Dependencies**:
   ```bash
   # Install Python, Node.js, and essential tools
   sudo apt install -y python3 python3-pip python3-venv nodejs npm git nginx supervisor curl
   
   # Install latest Node.js (18+)
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt-get install -y nodejs
   
   # Verify installations
   python3 --version
   node --version
   npm --version
   ```

### Step 3: Clone and Setup Application

1. **Clone Repository**:
   ```bash
   cd /home/ubuntu
   git clone https://github.com/yourusername/ai-incident-analyzer.git
   cd ai-incident-analyzer
   ```

2. **Setup Backend**:
   ```bash
   cd backend
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Seed database
   python -m app.seed_data
   
   # Test backend
   uvicorn app.working_main:app --host 0.0.0.0 --port 8001
   # Press Ctrl+C to stop after verifying it works
   ```

3. **Setup Frontend**:
   ```bash
   cd ../frontend
   
   # Install dependencies
   npm install --legacy-peer-deps
   
   # Update API URL for production
   # Edit src/utils/api.ts and change:
   # const API_BASE_URL = 'http://your-ec2-public-ip:8001';
   
   # Build for production
   npm run build
   ```

### Step 4: Production Configuration

1. **Configure Backend Service** (using Supervisor):
   ```bash
   sudo nano /etc/supervisor/conf.d/incident-backend.conf
   ```
   
   Add this configuration:
   ```ini
   [program:incident-backend]
   command=/home/ubuntu/ai-incident-analyzer/backend/venv/bin/uvicorn app.working_main:app --host 0.0.0.0 --port 8001
   directory=/home/ubuntu/ai-incident-analyzer/backend
   user=ubuntu
   autostart=true
   autorestart=true
   redirect_stderr=true
   stdout_logfile=/var/log/incident-backend.log
   environment=PATH="/home/ubuntu/ai-incident-analyzer/backend/venv/bin"
   ```

2. **Configure Nginx for Frontend**:
   ```bash
   sudo nano /etc/nginx/sites-available/incident-app
   ```
   
   Add this configuration:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;  # Replace with your domain or EC2 public IP
       
       # Frontend
       location / {
           root /home/ubuntu/ai-incident-analyzer/frontend/build;
           index index.html index.htm;
           try_files $uri $uri/ /index.html;
       }
       
       # API Backend
       location /api/ {
           proxy_pass http://localhost:8001;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. **Enable and Start Services**:
   ```bash
   # Enable Nginx site
   sudo ln -s /etc/nginx/sites-available/incident-app /etc/nginx/sites-enabled/
   sudo rm /etc/nginx/sites-enabled/default  # Remove default site
   
   # Test Nginx configuration
   sudo nginx -t
   
   # Restart services
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start incident-backend
   sudo systemctl restart nginx
   ```

### Step 5: SSL Configuration (Optional but Recommended)

1. **Install Certbot**:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   ```

2. **Obtain SSL Certificate**:
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

3. **Auto-renewal Setup**:
   ```bash
   sudo crontab -e
   # Add this line:
   0 12 * * * /usr/bin/certbot renew --quiet
   ```

### Step 6: Environment Variables (for AI Features)

1. **Create Environment File**:
   ```bash
   cd /home/ubuntu/ai-incident-analyzer/backend
   nano .env
   ```

2. **Add Configuration**:
   ```bash
   # LLM Configuration
   ANTHROPIC_API_KEY=your-anthropic-key-here
   OLLAMA_BASE_URL=http://localhost:11434
   
   # LangSmith (optional)
   LANGCHAIN_API_KEY=your-langsmith-key-here
   LANGCHAIN_PROJECT=incident-analyzer-prod
   
   # Database (if using PostgreSQL)
   DATABASE_URL=postgresql://username:password@localhost/incident_db
   ```

3. **Install Ollama (for local LLM)**:
   ```bash
   # Install Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Start Ollama service
   sudo systemctl enable ollama
   sudo systemctl start ollama
   
   # Download model
   ollama pull llama3.2:3b
   ```

### Step 7: Monitoring and Maintenance

1. **Setup Log Monitoring**:
   ```bash
   # View backend logs
   sudo tail -f /var/log/incident-backend.log
   
   # View Nginx logs
   sudo tail -f /var/log/nginx/access.log
   sudo tail -f /var/log/nginx/error.log
   
   # View Supervisor status
   sudo supervisorctl status
   ```

2. **System Monitoring Script**:
   ```bash
   nano /home/ubuntu/monitor.sh
   ```
   
   Add monitoring script:
   ```bash
   #!/bin/bash
   echo "=== System Status ==="
   free -h
   df -h
   echo "=== Services Status ==="
   sudo supervisorctl status
   sudo systemctl status nginx
   echo "=== Application Health ==="
   curl -s http://localhost:8001/ | jq .
   ```
   
   Make executable:
   ```bash
   chmod +x /home/ubuntu/monitor.sh
   ```

3. **Backup Script**:
   ```bash
   nano /home/ubuntu/backup.sh
   ```
   
   Add backup script:
   ```bash
   #!/bin/bash
   DATE=$(date +"%Y%m%d_%H%M%S")
   BACKUP_DIR="/home/ubuntu/backups"
   
   mkdir -p $BACKUP_DIR
   
   # Backup database
   cp /home/ubuntu/ai-incident-analyzer/backend/incidents.db $BACKUP_DIR/incidents_$DATE.db
   
   # Backup logs
   cp /var/log/incident-backend.log $BACKUP_DIR/backend_log_$DATE.log
   
   # Remove backups older than 7 days
   find $BACKUP_DIR -name "*.db" -mtime +7 -delete
   find $BACKUP_DIR -name "*.log" -mtime +7 -delete
   
   echo "Backup completed: $DATE"
   ```
   
   Make executable and schedule:
   ```bash
   chmod +x /home/ubuntu/backup.sh
   
   # Add to crontab for daily backups
   crontab -e
   # Add: 0 2 * * * /home/ubuntu/backup.sh
   ```

### Step 8: Access Your Application

1. **Application URLs**:
   ```bash
   # Frontend: http://your-ec2-public-ip/ or https://your-domain.com/
   # API Docs: http://your-ec2-public-ip:8001/docs
   # Backend Health: http://your-ec2-public-ip:8001/
   ```

2. **Firewall Configuration** (if needed):
   ```bash
   sudo ufw allow ssh
   sudo ufw allow 80
   sudo ufw allow 443
   sudo ufw allow 8001
   sudo ufw enable
   ```

### Troubleshooting

1. **Check Service Status**:
   ```bash
   sudo supervisorctl status incident-backend
   sudo systemctl status nginx
   ```

2. **View Logs**:
   ```bash
   sudo tail -f /var/log/incident-backend.log
   sudo tail -f /var/log/nginx/error.log
   ```

3. **Restart Services**:
   ```bash
   sudo supervisorctl restart incident-backend
   sudo systemctl restart nginx
   ```

4. **Update Application**:
   ```bash
   cd /home/ubuntu/ai-incident-analyzer
   git pull
   
   # Update backend
   cd backend && source venv/bin/activate && pip install -r requirements.txt
   sudo supervisorctl restart incident-backend
   
   # Update frontend
   cd ../frontend && npm install && npm run build
   ```

### Cost Optimization

- **Instance Scheduling**: Use AWS Instance Scheduler to stop instances during off-hours
- **Reserved Instances**: For long-term usage, consider reserved instances
- **Auto Scaling**: Set up auto scaling groups for variable traffic
- **CloudWatch**: Monitor resource usage and optimize accordingly

### Security Best Practices

- Keep system updated: `sudo apt update && sudo apt upgrade`
- Use strong SSH keys and disable password authentication
- Configure fail2ban for intrusion prevention
- Regular security audits and log monitoring
- Use AWS Security Groups as firewall rules
- Enable CloudTrail for AWS API logging

### Quick Deployment (Automated)

For automated deployment, you can use the provided script:

```bash
# On your EC2 instance (Ubuntu 22.04)
curl -fsSL https://raw.githubusercontent.com/yourusername/ai-incident-analyzer/main/deploy-ec2.sh | bash
```

Or download and run manually:
```bash
wget https://raw.githubusercontent.com/yourusername/ai-incident-analyzer/main/deploy-ec2.sh
chmod +x deploy-ec2.sh
./deploy-ec2.sh
```

### Environment Configuration

1. **Copy environment template**:
   ```bash
   cp backend/.env.example backend/.env
   ```

2. **Configure your settings**:
   ```bash
   nano backend/.env
   ```

3. **Essential configurations**:
   - Set `ANTHROPIC_API_KEY` for AI analysis features
   - Configure `CORS_ORIGINS` for your domain
   - Set `SECRET_KEY` for security
   - Update `DATABASE_URL` if using PostgreSQL

### Common Commands Reference

```bash
# Service Management
sudo supervisorctl status incident-backend
sudo supervisorctl restart incident-backend
sudo systemctl status nginx
sudo systemctl restart nginx

# Logs
sudo tail -f /var/log/incident-backend.log
sudo tail -f /var/log/nginx/error.log
sudo journalctl -u nginx -f

# Application Updates
cd /home/ubuntu/ai-incident-analyzer
git pull
cd backend && source venv/bin/activate && pip install -r requirements.txt
sudo supervisorctl restart incident-backend
cd ../frontend && npm install && npm run build

# Database Management
cd /home/ubuntu/ai-incident-analyzer/backend
source venv/bin/activate
python -m app.seed_data  # Re-seed database

# Backup & Restore
./backup.sh  # Manual backup
ls -la /home/ubuntu/backups/  # List backups

# SSL Certificate
sudo certbot --nginx -d your-domain.com
sudo certbot renew --dry-run

# Firewall
sudo ufw status
sudo ufw allow 80
sudo ufw allow 443
```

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