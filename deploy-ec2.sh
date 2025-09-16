#!/bin/bash

# IncidentHub Pro - EC2 Deployment Script
# This script automates the deployment process on a fresh Ubuntu 22.04 EC2 instance

set -e  # Exit on any error

echo "🚀 Starting IncidentHub Pro deployment on EC2..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root. Please run as ubuntu user."
   exit 1
fi

# Get EC2 public IP
EC2_PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
print_status "Detected EC2 Public IP: $EC2_PUBLIC_IP"

# Step 1: System Update
print_header "Updating System Packages"
sudo apt update && sudo apt upgrade -y

# Step 2: Install Dependencies
print_header "Installing Dependencies"
sudo apt install -y python3 python3-pip python3-venv nodejs npm git nginx supervisor curl jq

# Install latest Node.js
print_status "Installing Node.js 18..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify installations
print_status "Verifying installations..."
python3 --version
node --version
npm --version

# Step 3: Clone Repository
print_header "Cloning Repository"
cd /home/ubuntu

if [ -d "ai-incident-analyzer" ]; then
    print_warning "Directory ai-incident-analyzer already exists. Pulling latest changes..."
    cd ai-incident-analyzer
    git pull
else
    print_status "Cloning repository..."
    # Replace with your actual repository URL
    read -p "Enter your GitHub repository URL: " REPO_URL
    git clone $REPO_URL ai-incident-analyzer
    cd ai-incident-analyzer
fi

# Step 4: Backend Setup
print_header "Setting up Backend"
cd backend

# Create virtual environment
print_status "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install -r requirements.txt

# Seed database
print_status "Seeding database..."
python -m app.seed_data

print_status "Backend setup completed!"

# Step 5: Frontend Setup
print_header "Setting up Frontend"
cd ../frontend

# Update API URL in frontend
print_status "Updating API URL to use EC2 public IP..."
sed -i "s|http://localhost:8001|http://$EC2_PUBLIC_IP:8001|g" src/utils/api.ts

# Install Node.js dependencies
print_status "Installing Node.js dependencies..."
npm install --legacy-peer-deps

# Build for production
print_status "Building frontend for production..."
npm run build

print_status "Frontend setup completed!"

# Step 6: Configure Backend Service
print_header "Configuring Backend Service"

# Create supervisor configuration
sudo tee /etc/supervisor/conf.d/incident-backend.conf > /dev/null <<EOF
[program:incident-backend]
command=/home/ubuntu/ai-incident-analyzer/backend/venv/bin/uvicorn app.working_main:app --host 0.0.0.0 --port 8001
directory=/home/ubuntu/ai-incident-analyzer/backend
user=ubuntu
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/incident-backend.log
environment=PATH="/home/ubuntu/ai-incident-analyzer/backend/venv/bin"
EOF

print_status "Backend service configured!"

# Step 7: Configure Nginx
print_header "Configuring Nginx"

# Create Nginx configuration
sudo tee /etc/nginx/sites-available/incident-app > /dev/null <<EOF
server {
    listen 80;
    server_name $EC2_PUBLIC_IP;
    
    # Frontend
    location / {
        root /home/ubuntu/ai-incident-analyzer/frontend/build;
        index index.html index.htm;
        try_files \$uri \$uri/ /index.html;
    }
    
    # API Backend
    location /api/ {
        proxy_pass http://localhost:8001;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# Enable site
sudo ln -sf /etc/nginx/sites-available/incident-app /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
print_status "Testing Nginx configuration..."
sudo nginx -t

print_status "Nginx configured!"

# Step 8: Start Services
print_header "Starting Services"

# Reload supervisor and start backend
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start incident-backend

# Restart Nginx
sudo systemctl restart nginx

print_status "All services started!"

# Step 9: Install Ollama (Optional)
print_header "Installing Ollama (Optional for Local LLM)"
read -p "Do you want to install Ollama for local LLM support? (y/N): " install_ollama

if [[ $install_ollama =~ ^[Yy]$ ]]; then
    print_status "Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
    
    # Start Ollama service
    sudo systemctl enable ollama
    sudo systemctl start ollama
    
    print_status "Downloading llama3.2:3b model (this may take a while)..."
    ollama pull llama3.2:3b
    
    print_status "Ollama installation completed!"
else
    print_status "Skipping Ollama installation."
fi

# Step 10: Setup Monitoring Scripts
print_header "Setting up Monitoring Scripts"

# Create monitoring script
tee /home/ubuntu/monitor.sh > /dev/null <<'EOF'
#!/bin/bash
echo "=== System Status ==="
free -h
df -h
echo "=== Services Status ==="
sudo supervisorctl status
sudo systemctl status nginx
echo "=== Application Health ==="
curl -s http://localhost:8001/ | jq .
EOF

# Create backup script
tee /home/ubuntu/backup.sh > /dev/null <<'EOF'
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
EOF

# Make scripts executable
chmod +x /home/ubuntu/monitor.sh
chmod +x /home/ubuntu/backup.sh

print_status "Monitoring scripts created!"

# Step 11: Final Health Check
print_header "Performing Health Check"

sleep 5  # Give services time to start

# Check backend health
if curl -sf http://localhost:8001/ > /dev/null; then
    print_status "✅ Backend is running and healthy!"
else
    print_error "❌ Backend health check failed!"
    print_status "Check logs with: sudo tail -f /var/log/incident-backend.log"
fi

# Check Nginx
if sudo nginx -t > /dev/null 2>&1; then
    print_status "✅ Nginx configuration is valid!"
else
    print_error "❌ Nginx configuration has issues!"
fi

# Check if frontend is accessible
if curl -sf http://localhost/ > /dev/null; then
    print_status "✅ Frontend is accessible!"
else
    print_warning "⚠️ Frontend might not be accessible yet."
fi

# Final Summary
print_header "Deployment Summary"
print_status "🎉 IncidentHub Pro deployment completed!"
echo ""
print_status "Application URLs:"
print_status "  📱 Frontend: http://$EC2_PUBLIC_IP/"
print_status "  🔗 API Docs: http://$EC2_PUBLIC_IP:8001/docs"
print_status "  ❤️ Backend Health: http://$EC2_PUBLIC_IP:8001/"
echo ""
print_status "Useful Commands:"
print_status "  📊 Monitor system: ./monitor.sh"
print_status "  💾 Backup data: ./backup.sh"
print_status "  📋 View backend logs: sudo tail -f /var/log/incident-backend.log"
print_status "  🔄 Restart backend: sudo supervisorctl restart incident-backend"
print_status "  🔄 Restart nginx: sudo systemctl restart nginx"
echo ""
print_warning "Next Steps:"
print_warning "1. Update your DNS to point to $EC2_PUBLIC_IP (if using custom domain)"
print_warning "2. Set up SSL with: sudo certbot --nginx -d your-domain.com"
print_warning "3. Configure environment variables in backend/.env"
print_warning "4. Set up daily backups: crontab -e (add: 0 2 * * * /home/ubuntu/backup.sh)"
print_warning "5. Monitor resource usage and scale as needed"
echo ""
print_status "🚀 Happy incident managing! 🚀"