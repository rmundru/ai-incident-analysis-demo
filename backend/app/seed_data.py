try:
    from .database import SessionLocal, create_tables, Team, Incident, IncidentUpdate
except ImportError:
    from database import SessionLocal, create_tables, Team, Incident, IncidentUpdate
from datetime import datetime, timedelta
import random

def seed_database():
    """Populate the database with realistic test data"""
    db = SessionLocal()
    
    try:
        # Create tables
        create_tables()
        
        # Clear existing data
        db.query(IncidentUpdate).delete()
        db.query(Incident).delete()
        db.query(Team).delete()
        
        # Create teams
        teams_data = [
            {"name": "Infrastructure", "description": "Manages servers, networks, and core infrastructure"},
            {"name": "Security", "description": "Handles security incidents and threats"},
            {"name": "Application", "description": "Maintains application services and APIs"},
            {"name": "Database", "description": "Manages database systems and data integrity"},
            {"name": "Network", "description": "Handles network connectivity and performance"},
            {"name": "DevOps", "description": "Manages CI/CD pipelines and deployment automation"}
        ]
        
        teams = []
        for team_data in teams_data:
            team = Team(**team_data)
            db.add(team)
            teams.append(team)
        
        db.commit()
        
        # Refresh to get IDs
        for team in teams:
            db.refresh(team)
        
        # Create realistic incidents
        incidents_data = [
            {
                "title": "Database Connection Pool Exhausted",
                "description": "Production database experiencing connection pool exhaustion causing application timeouts. Multiple services affected including user authentication and order processing.",
                "status": "Closed",
                "priority": "Critical",
                "assigned_team_id": teams[3].id,  # Database team
                "assignee": "Sarah Chen",
                "affected_systems": "User Authentication Service, Order Processing API, Payment Gateway",
                "impact_assessment": "High - 15,000 users unable to login, $50K in lost sales",
                "resolution_steps": "Increased connection pool size from 20 to 50, optimized long-running queries, implemented connection pooling monitoring",
                "created_at": datetime.now() - timedelta(days=5),
                "updated_at": datetime.now() - timedelta(days=2)
            },
            {
                "title": "SSL Certificate Expiry Warning",
                "description": "SSL certificate for main domain expires in 7 days. Need to renew and deploy new certificate to avoid service disruption.",
                "status": "In Progress",
                "priority": "High",
                "assigned_team_id": teams[0].id,  # Infrastructure team
                "assignee": "Mike Rodriguez",
                "affected_systems": "Main Website, API Gateway, Admin Portal",
                "impact_assessment": "Medium - Potential service outage if not addressed",
                "resolution_steps": "Certificate renewal initiated, testing in staging environment",
                "created_at": datetime.now() - timedelta(days=3),
                "updated_at": datetime.now() - timedelta(hours=2)
            },
            {
                "title": "Suspicious Login Attempts Detected",
                "description": "Security monitoring detected unusual login patterns from multiple IP addresses attempting to access admin accounts.",
                "status": "Open",
                "priority": "High",
                "assigned_team_id": teams[1].id,  # Security team
                "assignee": "Alex Kim",
                "affected_systems": "Admin Portal, User Management System",
                "impact_assessment": "Medium - Potential security breach risk",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(hours=6),
                "updated_at": datetime.now() - timedelta(hours=1)
            },
            {
                "title": "API Response Time Degradation",
                "description": "User-facing API endpoints showing increased response times. Average response time increased from 200ms to 1.2s over the past hour.",
                "status": "In Progress",
                "priority": "Medium",
                "assigned_team_id": teams[2].id,  # Application team
                "assignee": "Jennifer Liu",
                "affected_systems": "REST API, Mobile App Backend, Web Application",
                "impact_assessment": "Medium - User experience degradation, potential customer complaints",
                "resolution_steps": "Investigating database query performance, checking for memory leaks",
                "created_at": datetime.now() - timedelta(hours=3),
                "updated_at": datetime.now() - timedelta(minutes=30)
            },
            {
                "title": "Backup Job Failure",
                "description": "Nightly database backup job failed for the second consecutive night. Error indicates insufficient disk space on backup server.",
                "status": "Open",
                "priority": "Medium",
                "assigned_team_id": teams[3].id,  # Database team
                "assignee": "David Park",
                "affected_systems": "Backup Infrastructure, Database Servers",
                "impact_assessment": "Low - No immediate service impact, but data protection compromised",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(hours=12),
                "updated_at": datetime.now() - timedelta(hours=10)
            },
            {
                "title": "Load Balancer Health Check Failing",
                "description": "One of the application servers consistently failing load balancer health checks. Server appears to be running but not responding to health endpoint.",
                "status": "Closed",
                "priority": "Medium",
                "assigned_team_id": teams[0].id,  # Infrastructure team
                "assignee": "Tom Wilson",
                "affected_systems": "Load Balancer, Application Server cluster",
                "impact_assessment": "Low - Reduced capacity but no service outage",
                "resolution_steps": "Restarted application service, updated health check configuration, monitoring for recurrence",
                "created_at": datetime.now() - timedelta(days=1),
                "updated_at": datetime.now() - timedelta(hours=8)
            },
            {
                "title": "Email Notification Service Down",
                "description": "Email notification service stopped sending emails. Users not receiving password reset emails, order confirmations, or system alerts.",
                "status": "In Progress",
                "priority": "High",
                "assigned_team_id": teams[2].id,  # Application team
                "assignee": "Lisa Anderson",
                "affected_systems": "Email Service, Notification Queue, SMTP Server",
                "impact_assessment": "High - Customer communication severely impacted",
                "resolution_steps": "SMTP server restart attempted, investigating queue backlog",
                "created_at": datetime.now() - timedelta(hours=4),
                "updated_at": datetime.now() - timedelta(minutes=45)
            },
            {
                "title": "CDN Performance Issues",
                "description": "Content Delivery Network showing high latency in European regions. Users reporting slow page load times and image loading issues.",
                "status": "Open",
                "priority": "Medium",
                "assigned_team_id": teams[4].id,  # Network team
                "assignee": "Roberto Martinez",
                "affected_systems": "CDN, Static Assets, Media Delivery",
                "impact_assessment": "Medium - User experience degradation in EU region",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(hours=2),
                "updated_at": datetime.now() - timedelta(hours=1)
            },
            {
                "title": "Redis Cache Cluster Failover",
                "description": "Primary Redis cache node failed, automatic failover to secondary node completed. Investigating cause of primary node failure.",
                "status": "Closed",
                "priority": "High",
                "assigned_team_id": teams[0].id,  # Infrastructure team
                "assignee": "Ahmed Hassan",
                "affected_systems": "Cache Layer, Session Management, Application Performance",
                "impact_assessment": "Medium - Brief performance impact during failover",
                "resolution_steps": "Failover completed successfully, primary node hardware replaced, monitoring cluster health",
                "created_at": datetime.now() - timedelta(days=2),
                "updated_at": datetime.now() - timedelta(days=1)
            },
            {
                "title": "Disk Space Warning - Log Server",
                "description": "Log aggregation server disk usage at 85%. Need to clean up old logs or expand storage to prevent log ingestion failures.",
                "status": "Open",
                "priority": "Low",
                "assigned_team_id": teams[5].id,  # DevOps team
                "assignee": "Carlos Mendez",
                "affected_systems": "Log Aggregation, Monitoring Dashboard, Alerting System",
                "impact_assessment": "Low - Preventive maintenance required",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(days=1),
                "updated_at": datetime.now() - timedelta(hours=18)
            },
            {
                "title": "Payment Gateway Timeout Errors",
                "description": "Increased timeout errors from payment gateway API. 5% of payment transactions failing with timeout errors.",
                "status": "In Progress",
                "priority": "Critical",
                "assigned_team_id": teams[2].id,  # Application team
                "assignee": "Priya Sharma",
                "affected_systems": "Payment Processing, E-commerce Platform, Order Management",
                "impact_assessment": "High - Direct revenue impact, customer complaints increasing",
                "resolution_steps": "Contacted payment provider, implementing retry logic, monitoring transaction success rate",
                "created_at": datetime.now() - timedelta(hours=1),
                "updated_at": datetime.now() - timedelta(minutes=15)
            },
            {
                "title": "Mobile App Crash Rate Spike",
                "description": "Mobile application crash rate increased to 8% (normal is 2%). Crashes appear to be related to image processing feature.",
                "status": "Open",
                "priority": "Medium",
                "assigned_team_id": teams[2].id,  # Application team
                "assignee": "Jason Wright",
                "affected_systems": "Mobile Application, Image Processing Service, User Experience",
                "impact_assessment": "Medium - User experience significantly impacted",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(hours=8),
                "updated_at": datetime.now() - timedelta(hours=6)
            },
            {
                "title": "VPN Connection Issues",
                "description": "Multiple employees reporting VPN connection failures. Remote work productivity being affected.",
                "status": "Closed",
                "priority": "Medium",
                "assigned_team_id": teams[4].id,  # Network team
                "assignee": "Nina Petrov",
                "affected_systems": "VPN Infrastructure, Remote Access, Employee Productivity",
                "impact_assessment": "Medium - Employee productivity impact",
                "resolution_steps": "VPN server restart performed, updated client configurations, capacity increased",
                "created_at": datetime.now() - timedelta(days=3),
                "updated_at": datetime.now() - timedelta(days=2)
            },
            {
                "title": "Search Functionality Degraded",
                "description": "Site search returning incomplete results. Search index appears to be out of sync with database.",
                "status": "Open",
                "priority": "Low",
                "assigned_team_id": teams[2].id,  # Application team
                "assignee": "Kevin Zhang",
                "affected_systems": "Search Service, Elasticsearch Cluster, Product Catalog",
                "impact_assessment": "Low - User experience mildly impacted",
                "resolution_steps": "",
                "created_at": datetime.now() - timedelta(hours=24),
                "updated_at": datetime.now() - timedelta(hours=20)
            },
            {
                "title": "Scheduled Maintenance Window Overrun",
                "description": "Scheduled database maintenance window extended beyond planned time. Services restored but investigating cause of delay.",
                "status": "Closed",
                "priority": "Low",
                "assigned_team_id": teams[3].id,  # Database team
                "assignee": "Maria Gonzalez",
                "affected_systems": "Database Cluster, Application Services, Maintenance Procedures",
                "impact_assessment": "Low - Minimal impact, within maintenance window",
                "resolution_steps": "Maintenance completed successfully, procedures updated for future reference",
                "created_at": datetime.now() - timedelta(days=7),
                "updated_at": datetime.now() - timedelta(days=6)
            }
        ]
        
        incidents = []
        for i, incident_data in enumerate(incidents_data):
            incident_id = f"INC-2024-{i+1:03d}"
            incident = Incident(incident_id=incident_id, **incident_data)
            db.add(incident)
            incidents.append(incident)
        
        db.commit()
        
        # Refresh to get IDs
        for incident in incidents:
            db.refresh(incident)
        
        # Create incident updates for some incidents
        updates_data = [
            (incidents[0].id, "Initial investigation started, checking database connections", "Sarah Chen"),
            (incidents[0].id, "Connection pool exhaustion confirmed, increasing pool size", "Sarah Chen"),
            (incidents[0].id, "Pool size increased, monitoring performance", "Sarah Chen"),
            (incidents[0].id, "Performance stabilized, incident resolved", "Sarah Chen"),
            
            (incidents[1].id, "Certificate renewal process initiated", "Mike Rodriguez"),
            (incidents[1].id, "New certificate received from CA", "Mike Rodriguez"),
            (incidents[1].id, "Testing new certificate in staging environment", "Mike Rodriguez"),
            
            (incidents[2].id, "Security scan initiated, blocking suspicious IPs", "Alex Kim"),
            (incidents[2].id, "Analysis ongoing, reviewing access logs", "Alex Kim"),
            
            (incidents[3].id, "Performance monitoring enabled", "Jennifer Liu"),
            (incidents[3].id, "Database query optimization in progress", "Jennifer Liu"),
            
            (incidents[6].id, "SMTP server restart attempted", "Lisa Anderson"),
            (incidents[6].id, "Email queue backlog identified, processing priority emails", "Lisa Anderson"),
            
            (incidents[8].id, "Automatic failover to secondary Redis node completed", "Ahmed Hassan"),
            (incidents[8].id, "Primary node hardware diagnostics running", "Ahmed Hassan"),
            (incidents[8].id, "Hardware replacement scheduled", "Ahmed Hassan"),
            (incidents[8].id, "New hardware installed, cluster fully operational", "Ahmed Hassan"),
            
            (incidents[10].id, "Payment provider contacted, investigating timeout increases", "Priya Sharma"),
            (incidents[10].id, "Implementing retry logic for failed transactions", "Priya Sharma"),
        ]
        
        for incident_id, update_text, user in updates_data:
            update = IncidentUpdate(
                incident_id=incident_id,
                update_text=update_text,
                user=user,
                timestamp=datetime.now() - timedelta(hours=random.randint(1, 48))
            )
            db.add(update)
        
        db.commit()
        print("Database seeded successfully!")
        print(f"Created {len(teams)} teams")
        print(f"Created {len(incidents)} incidents")
        print(f"Created {len(updates_data)} incident updates")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()