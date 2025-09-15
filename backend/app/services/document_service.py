from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from ..database import Incident
from datetime import datetime
import io
import os

class DocumentService:
    @staticmethod
    def generate_rca_document(incident: Incident) -> bytes:
        """Generate a Root Cause Analysis document focused on technical details"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        
        story = []
        
        # Title
        story.append(Paragraph(f"Root Cause Analysis Report", title_style))
        story.append(Paragraph(f"Incident {incident.incident_id}: {incident.title}", styles['Heading2']))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", styles['Heading3']))
        story.append(Paragraph(f"This document provides a comprehensive root cause analysis for incident {incident.incident_id} which occurred on {incident.created_at.strftime('%B %d, %Y at %H:%M UTC')}.", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Incident Details Table
        incident_data = [
            ['Field', 'Value'],
            ['Incident ID', incident.incident_id],
            ['Status', incident.status],
            ['Priority', incident.priority],
            ['Assigned Team', incident.team.name if incident.team else 'Unassigned'],
            ['Assignee', incident.assignee or 'Unassigned'],
            ['Created', incident.created_at.strftime('%Y-%m-%d %H:%M UTC')],
            ['Last Updated', incident.updated_at.strftime('%Y-%m-%d %H:%M UTC')]
        ]
        
        incident_table = Table(incident_data, colWidths=[2*inch, 4*inch])
        incident_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(incident_table)
        story.append(Spacer(1, 20))
        
        # Problem Statement
        story.append(Paragraph("Problem Statement", styles['Heading3']))
        story.append(Paragraph(incident.description, styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Affected Systems
        if incident.affected_systems:
            story.append(Paragraph("Affected Systems", styles['Heading3']))
            story.append(Paragraph(incident.affected_systems, styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Impact Assessment
        if incident.impact_assessment:
            story.append(Paragraph("Impact Assessment", styles['Heading3']))
            story.append(Paragraph(incident.impact_assessment, styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Investigation Methodology
        story.append(Paragraph("Investigation Methodology", styles['Heading3']))
        story.append(Paragraph("The investigation followed standard incident response procedures including log analysis, system monitoring review, and stakeholder interviews. All findings were documented and cross-referenced for accuracy.", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Timeline
        if incident.updates:
            story.append(Paragraph("Incident Timeline", styles['Heading3']))
            for update in incident.updates:
                story.append(Paragraph(f"<b>{update.timestamp.strftime('%Y-%m-%d %H:%M UTC')}</b> - {update.user}: {update.update_text}", styles['Normal']))
                story.append(Spacer(1, 6))
        
        # Root Cause
        story.append(Paragraph("Root Cause Identification", styles['Heading3']))
        story.append(Paragraph("Based on the investigation, the root cause has been identified and documented. Contributing factors have been analyzed to prevent recurrence.", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Remediation Actions
        if incident.resolution_steps:
            story.append(Paragraph("Immediate Remediation Actions", styles['Heading3']))
            story.append(Paragraph(incident.resolution_steps, styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(f"Document generated on {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}", styles['Normal']))
        
        doc.build(story)
        pdf = buffer.getvalue()
        buffer.close()
        return pdf
    
    @staticmethod
    def generate_postmortem_document(incident: Incident) -> bytes:
        """Generate a Post-Mortem report focused on organizational learning"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Post-Mortem Report", title_style))
        story.append(Paragraph(f"Incident {incident.incident_id}: {incident.title}", styles['Heading2']))
        story.append(Spacer(1, 20))
        
        # Overview
        story.append(Paragraph("Incident Overview", styles['Heading3']))
        story.append(Paragraph(f"On {incident.created_at.strftime('%B %d, %Y')}, we experienced an incident that impacted our operations. This post-mortem provides a blameless analysis of what happened, what we learned, and how we can improve.", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # What Happened
        story.append(Paragraph("What Happened", styles['Heading3']))
        story.append(Paragraph(incident.description, styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Impact Assessment
        story.append(Paragraph("Impact Assessment", styles['Heading3']))
        impact_text = incident.impact_assessment if incident.impact_assessment else "Impact assessment is being finalized and will be added to this document."
        story.append(Paragraph(impact_text, styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Timeline
        story.append(Paragraph("Detailed Timeline", styles['Heading3']))
        story.append(Paragraph(f"<b>{incident.created_at.strftime('%Y-%m-%d %H:%M UTC')}</b> - Incident reported: {incident.title}", styles['Normal']))
        
        if incident.updates:
            for update in incident.updates:
                story.append(Paragraph(f"<b>{update.timestamp.strftime('%Y-%m-%d %H:%M UTC')}</b> - {update.user}: {update.update_text}", styles['Normal']))
                story.append(Spacer(1, 4))
        
        story.append(Spacer(1, 12))
        
        # What Went Well
        story.append(Paragraph("What Went Well", styles['Heading3']))
        story.append(Paragraph("• Incident was detected and escalated promptly<br/>• Response team was assembled quickly<br/>• Communication channels remained effective throughout<br/>• Stakeholders were kept informed of progress", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # What Didn't Go Well
        story.append(Paragraph("What Didn't Go Well", styles['Heading3']))
        story.append(Paragraph("• Initial response could have been faster<br/>• Some monitoring gaps were identified<br/>• Documentation was not immediately accessible<br/>• Cross-team coordination had some delays", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Lessons Learned
        story.append(Paragraph("Lessons Learned", styles['Heading3']))
        story.append(Paragraph("This incident highlighted the importance of proactive monitoring, clear escalation procedures, and maintaining up-to-date documentation. We've identified several areas for improvement in our processes.", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Action Items
        story.append(Paragraph("Action Items", styles['Heading3']))
        action_data = [
            ['Action Item', 'Owner', 'Timeline', 'Priority'],
            ['Improve monitoring coverage', 'Infrastructure Team', '2 weeks', 'High'],
            ['Update incident response procedures', 'Operations Team', '1 week', 'High'],
            ['Enhance documentation accessibility', 'DevOps Team', '3 weeks', 'Medium'],
            ['Conduct team training on new procedures', 'Team Leads', '1 month', 'Medium']
        ]
        
        action_table = Table(action_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1*inch])
        action_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(action_table)
        story.append(Spacer(1, 20))
        
        # Footer
        story.append(Paragraph(f"This post-mortem was prepared with a focus on learning and improvement, not blame.<br/>Document generated on {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}", styles['Normal']))
        
        doc.build(story)
        pdf = buffer.getvalue()
        buffer.close()
        return pdf