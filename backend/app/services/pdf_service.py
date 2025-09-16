"""
PDF Document Generation Service

This service handles the generation of PDF documents for incident reports,
including RCA documents, Post-Mortem reports, and SRE incident analysis reports.
Uses ReportLab for professional PDF generation with proper formatting.
"""

import io
import re
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


class PDFDocumentService:
    """Service for generating professional PDF documents from incident analysis reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for professional formatting"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=20,
            spaceAfter=30,
            textColor=colors.darkblue,
            alignment=TA_CENTER
        ))
        
        # Header styles for different levels
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue,
            keepWithNext=1
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=16,
            textColor=colors.darkblue,
            keepWithNext=1
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading3',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12,
            textColor=colors.darkblue,
            keepWithNext=1
        ))
        
        # Body text with better spacing
        self.styles.add(ParagraphStyle(
            name='PDFBodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            leading=12
        ))
        
        # Bullet point style
        self.styles.add(ParagraphStyle(
            name='PDFBulletText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=4,
            leftIndent=20,
            bulletIndent=10,
            leading=12
        ))
        
        # Code/monospace style
        self.styles.add(ParagraphStyle(
            name='PDFCode',
            parent=self.styles['Normal'],
            fontSize=9,
            fontName='Courier',
            leftIndent=20,
            rightIndent=20,
            spaceAfter=6,
            backColor=colors.lightgrey
        ))
        
        # Metadata style
        self.styles.add(ParagraphStyle(
            name='PDFMetadata',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            spaceAfter=4
        ))
    
    def generate_rca_pdf(self, incident_data: Dict[str, Any]) -> bytes:
        """Generate RCA document as PDF"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build the document content
        content = []
        
        # Title page
        content.extend(self._build_rca_title_page(incident_data))
        content.append(PageBreak())
        
        # Table of contents
        content.extend(self._build_rca_table_of_contents())
        content.append(PageBreak())
        
        # Main content
        content.extend(self._build_rca_content(incident_data))
        
        # Build PDF
        doc.build(content)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def generate_postmortem_pdf(self, incident_data: Dict[str, Any]) -> bytes:
        """Generate Post-Mortem document as PDF"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build the document content
        content = []
        
        # Title page
        content.extend(self._build_postmortem_title_page(incident_data))
        content.append(PageBreak())
        
        # Table of contents
        content.extend(self._build_postmortem_table_of_contents())
        content.append(PageBreak())
        
        # Main content
        content.extend(self._build_postmortem_content(incident_data))
        
        # Build PDF
        doc.build(content)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def generate_sre_analysis_pdf(self, incident_data: Dict[str, Any]) -> bytes:
        """Generate SRE Analysis Report as PDF"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build the document content
        content = []
        
        # Title page
        content.extend(self._build_sre_title_page(incident_data))
        content.append(PageBreak())
        
        # Main content - convert markdown-like SRE report to PDF
        sre_report = incident_data.get('sre_incident_report', '')
        if sre_report:
            content.extend(self._convert_markdown_to_pdf_content(sre_report))
        else:
            content.append(Paragraph("SRE report not available", self.styles['PDFBodyText']))
        
        # Build PDF
        doc.build(content)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _build_rca_title_page(self, incident_data: Dict[str, Any]) -> List:
        """Build RCA title page"""
        content = []
        incident_details = incident_data.get("incident_details", {})
        
        content.append(Spacer(1, 2*inch))
        
        # Title
        content.append(Paragraph(
            "ROOT CAUSE ANALYSIS REPORT",
            self.styles['CustomTitle']
        ))
        
        content.append(Spacer(1, 0.5*inch))
        
        # Incident information
        incident_info = [
            f"<b>Incident ID:</b> {incident_details.get('incident_id', 'Unknown')}",
            f"<b>Title:</b> {incident_details.get('title', 'Unknown Incident')}",
            f"<b>Severity:</b> {incident_details.get('severity', 'Unknown')}",
            f"<b>Date:</b> {incident_details.get('timestamp', 'Unknown')}",
            f"<b>Status:</b> Resolved",
            f"<b>Report Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}"
        ]
        
        for info in incident_info:
            content.append(Paragraph(info, self.styles['PDFMetadata']))
            content.append(Spacer(1, 6))
        
        content.append(Spacer(1, 1*inch))
        
        # Prepared by
        content.append(Paragraph(
            "<b>Prepared by:</b> Incident Response Team",
            self.styles['PDFMetadata']
        ))
        
        return content
    
    def _build_rca_table_of_contents(self) -> List:
        """Build RCA table of contents"""
        content = []
        
        content.append(Paragraph("TABLE OF CONTENTS", self.styles['CustomHeading1']))
        content.append(Spacer(1, 12))
        
        toc_items = [
            "1. Executive Summary",
            "2. Incident Timeline",
            "3. Technical Analysis",
            "4. Impact Assessment",
            "5. Resolution Actions Taken",
            "6. Preventive Measures",
            "7. Lessons Learned",
            "8. Risk Assessment",
            "9. Recommendations"
        ]
        
        for item in toc_items:
            content.append(Paragraph(item, self.styles['PDFBodyText']))
            content.append(Spacer(1, 6))
        
        return content
    
    def _build_rca_content(self, incident_data: Dict[str, Any]) -> List:
        """Build main RCA content"""
        content = []
        incident_details = incident_data.get("incident_details", {})
        
        # Executive Summary
        content.append(Paragraph("1. Executive Summary", self.styles['CustomHeading1']))
        impact_assessment = incident_data.get('severity_assessment', 'Impact assessment not available')
        content.append(Paragraph(impact_assessment, self.styles['PDFBodyText']))
        content.append(Spacer(1, 12))
        
        root_cause = incident_data.get('root_cause_hypothesis', 'Root cause analysis incomplete')
        content.append(Paragraph(f"<b>Root Cause:</b> {root_cause}", self.styles['PDFBodyText']))
        content.append(Spacer(1, 20))
        
        # Incident Timeline
        content.append(Paragraph("2. Incident Timeline", self.styles['CustomHeading1']))
        timeline_data = [
            ['Time', 'Event', 'Action Taken'],
            [incident_details.get('timestamp', 'Unknown'), 'Incident detected', incident_details.get('discovery_method', 'Unknown')],
            ['T+15min', 'Initial assessment', f"Escalated via {incident_details.get('escalation_path', 'Standard escalation')}"],
            ['T+30min', 'Root cause identified', root_cause[:100] + "..." if len(root_cause) > 100 else root_cause],
            ['T+Resolution', 'Service restored', 'Applied corrective measures']
        ]
        
        timeline_table = Table(timeline_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        timeline_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        content.append(timeline_table)
        content.append(Spacer(1, 20))
        
        # Technical Analysis
        content.append(Paragraph("3. Technical Analysis", self.styles['CustomHeading1']))
        
        content.append(Paragraph("Affected Systems", self.styles['CustomHeading2']))
        content.append(Paragraph(incident_details.get('impacted_services', 'Unknown services'), self.styles['PDFBodyText']))
        content.append(Spacer(1, 12))
        
        content.append(Paragraph("Root Cause Investigation", self.styles['CustomHeading2']))
        content.append(Paragraph(root_cause, self.styles['PDFBodyText']))
        content.append(Spacer(1, 12))
        
        content.append(Paragraph("Contributing Factors", self.styles['CustomHeading2']))
        potential_causes = incident_data.get('potential_causes', ['No contributing factors identified'])
        for cause in potential_causes:
            content.append(Paragraph(f"• {cause}", self.styles['PDFBulletText']))
        content.append(Spacer(1, 20))
        
        # Impact Assessment
        content.append(Paragraph("4. Impact Assessment", self.styles['CustomHeading1']))
        
        impact_data = [
            ['Impact Type', 'Value'],
            ['Business Impact', f"{incident_details.get('revenue_impact', 0)} USD estimated loss"],
            ['User Impact', f"{incident_details.get('affected_users', 0)} users affected"],
            ['System Impact', f"{len(incident_details.get('impacted_services', '').split(','))} services impacted"]
        ]
        
        impact_table = Table(impact_data, colWidths=[2*inch, 4*inch])
        impact_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        content.append(impact_table)
        content.append(Spacer(1, 20))
        
        # Resolution Actions
        content.append(Paragraph("5. Resolution Actions Taken", self.styles['CustomHeading1']))
        suggested_actions = incident_data.get('suggested_actions', ['No actions documented'])
        for action in suggested_actions[:5]:
            content.append(Paragraph(f"• {action}", self.styles['PDFBulletText']))
        content.append(Spacer(1, 20))
        
        # Preventive Measures
        content.append(Paragraph("6. Preventive Measures", self.styles['CustomHeading1']))
        
        content.append(Paragraph("Immediate Actions (0-30 days)", self.styles['CustomHeading2']))
        immediate_actions = [action for action in suggested_actions if 'monitoring' in action.lower() or 'immediate' in action.lower()]
        if not immediate_actions:
            immediate_actions = ["• Implement comprehensive monitoring and alerting for early detection"]
        for action in immediate_actions:
            content.append(Paragraph(f"• {action}", self.styles['PDFBulletText']))
        
        content.append(Spacer(1, 12))
        content.append(Paragraph("Long-term Improvements (30+ days)", self.styles['CustomHeading2']))
        long_term_actions = [
            "• Implement comprehensive monitoring and alerting for early detection",
            "• Enhance automated testing and deployment validation procedures", 
            "• Conduct architecture review to eliminate single points of failure",
            "• Develop improved incident response procedures and runbooks"
        ]
        for action in long_term_actions:
            content.append(Paragraph(action, self.styles['PDFBulletText']))
        
        return content
    
    def _build_postmortem_title_page(self, incident_data: Dict[str, Any]) -> List:
        """Build Post-Mortem title page"""
        content = []
        incident_details = incident_data.get("incident_details", {})
        
        content.append(Spacer(1, 2*inch))
        
        # Title
        content.append(Paragraph(
            "POST-MORTEM REPORT",
            self.styles['CustomTitle']
        ))
        
        content.append(Spacer(1, 0.5*inch))
        
        # Incident information
        incident_info = [
            f"<b>Incident:</b> {incident_details.get('incident_id', 'Unknown')} - {incident_details.get('title', 'Unknown Incident')}",
            f"<b>Date & Time:</b> {incident_details.get('timestamp', 'Unknown')}",
            f"<b>Duration:</b> {incident_data.get('estimated_resolution_time', 'Duration unknown')}",
            f"<b>Severity:</b> {incident_details.get('severity', 'Unknown')}",
            f"<b>Status:</b> Closed",
            f"<b>Document Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}"
        ]
        
        for info in incident_info:
            content.append(Paragraph(info, self.styles['PDFMetadata']))
            content.append(Spacer(1, 6))
        
        content.append(Spacer(1, 1*inch))
        
        # Report authors
        content.append(Paragraph(
            "<b>Report Authors:</b> Incident Response Team",
            self.styles['PDFMetadata']
        ))
        
        return content
    
    def _build_postmortem_table_of_contents(self) -> List:
        """Build Post-Mortem table of contents"""
        content = []
        
        content.append(Paragraph("TABLE OF CONTENTS", self.styles['CustomHeading1']))
        content.append(Spacer(1, 12))
        
        toc_items = [
            "1. What Happened?",
            "2. Timeline of Events",
            "3. Root Cause Analysis",
            "4. What Went Well?",
            "5. What Went Poorly?",
            "6. Action Items",
            "7. Lessons Learned",
            "8. Risk Assessment",
            "9. Metrics and KPIs"
        ]
        
        for item in toc_items:
            content.append(Paragraph(item, self.styles['PDFBodyText']))
            content.append(Spacer(1, 6))
        
        return content
    
    def _build_postmortem_content(self, incident_data: Dict[str, Any]) -> List:
        """Build main Post-Mortem content"""
        content = []
        incident_details = incident_data.get("incident_details", {})
        
        # What Happened?
        content.append(Paragraph("1. What Happened?", self.styles['CustomHeading1']))
        content.append(Paragraph(incident_details.get('description', 'Incident description not available'), self.styles['PDFBodyText']))
        content.append(Spacer(1, 12))
        
        impact = incident_data.get('severity_assessment', 'Impact assessment pending')
        content.append(Paragraph(f"<b>Impact:</b> {impact}", self.styles['PDFBodyText']))
        content.append(Spacer(1, 20))
        
        # Timeline of Events
        content.append(Paragraph("2. Timeline of Events", self.styles['CustomHeading1']))
        
        timeline_data = [
            ['Time', 'Event', 'Action Taken'],
            [incident_details.get('timestamp', 'T+0'), 'Incident detected', incident_details.get('discovery_method', 'Manual detection')],
            ['T+15min', 'Initial assessment', f"Escalated via {incident_details.get('escalation_path', 'standard process')}"],
            ['T+30min', 'Root cause identified', incident_data.get('root_cause_hypothesis', 'Investigation ongoing')[:100] + "..."],
            ['T+Resolution', 'Service restored', 'Applied corrective measures']
        ]
        
        timeline_table = Table(timeline_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        timeline_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        content.append(timeline_table)
        content.append(Spacer(1, 20))
        
        # Root Cause Analysis
        content.append(Paragraph("3. Root Cause Analysis", self.styles['CustomHeading1']))
        
        content.append(Paragraph("Primary Root Cause", self.styles['CustomHeading2']))
        root_cause = incident_data.get('root_cause_hypothesis', 'Root cause analysis incomplete')
        content.append(Paragraph(root_cause, self.styles['PDFBodyText']))
        content.append(Spacer(1, 12))
        
        content.append(Paragraph("Contributing Factors", self.styles['CustomHeading2']))
        potential_causes = incident_data.get('potential_causes', ['Contributing factors under investigation'])
        for cause in potential_causes:
            content.append(Paragraph(f"• {cause}", self.styles['PDFBulletText']))
        content.append(Spacer(1, 20))
        
        # What Went Well?
        content.append(Paragraph("4. What Went Well?", self.styles['CustomHeading1']))
        went_well = [
            f"• Incident was detected {incident_details.get('discovery_method', 'through established monitoring')}",
            "• Escalation procedures were followed appropriately",
            "• Team response was coordinated and effective",
            f"• {incident_data.get('confidence_level', 'Evidence gathering was comprehensive')}"
        ]
        for item in went_well:
            content.append(Paragraph(item, self.styles['PDFBulletText']))
        content.append(Spacer(1, 20))
        
        # What Went Poorly?
        content.append(Paragraph("5. What Went Poorly?", self.styles['CustomHeading1']))
        went_poorly = [
            "• Initial detection could have been faster with better monitoring",
            "• Root cause identification took longer than optimal",
            "• Some preventive measures were not in place",
            "• Communication with stakeholders had room for improvement"
        ]
        for item in went_poorly:
            content.append(Paragraph(item, self.styles['PDFBulletText']))
        content.append(Spacer(1, 20))
        
        # Action Items
        content.append(Paragraph("6. Action Items", self.styles['CustomHeading1']))
        
        content.append(Paragraph("Immediate Actions (Completed)", self.styles['CustomHeading2']))
        immediate_actions = incident_data.get('suggested_actions', ['No immediate actions documented'])[:3]
        for action in immediate_actions:
            content.append(Paragraph(f"✓ {action}", self.styles['PDFBulletText']))
        
        return content
    
    def _build_sre_title_page(self, incident_data: Dict[str, Any]) -> List:
        """Build SRE Analysis title page"""
        content = []
        incident_details = incident_data.get("incident_details", {})
        
        content.append(Spacer(1, 2*inch))
        
        # Title
        content.append(Paragraph(
            "SRE INCIDENT ANALYSIS REPORT",
            self.styles['CustomTitle']
        ))
        
        content.append(Spacer(1, 0.5*inch))
        
        # Incident information
        incident_info = [
            f"<b>Incident ID:</b> {incident_details.get('incident_id', 'Unknown')}",
            f"<b>Analysis Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"<b>Severity:</b> {incident_details.get('severity', 'Unknown')}",
            f"<b>Affected Services:</b> {incident_details.get('impacted_services', 'Unknown')}"
        ]
        
        for info in incident_info:
            content.append(Paragraph(info, self.styles['PDFMetadata']))
            content.append(Spacer(1, 6))
        
        return content
    
    def _convert_markdown_to_pdf_content(self, markdown_text: str) -> List:
        """Convert markdown-like text to PDF content"""
        content = []
        lines = markdown_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                content.append(Spacer(1, 6))
                continue
            
            # Handle headers
            if line.startswith('# '):
                content.append(Paragraph(line[2:], self.styles['CustomHeading1']))
            elif line.startswith('## '):
                content.append(Paragraph(line[3:], self.styles['CustomHeading2']))
            elif line.startswith('### '):
                content.append(Paragraph(line[4:], self.styles['CustomHeading3']))
            
            # Handle bold text
            elif line.startswith('**') and line.endswith('**'):
                content.append(Paragraph(f"<b>{line[2:-2]}</b>", self.styles['PDFBodyText']))
            elif '**' in line:
                # Replace **text** with <b>text</b>
                formatted_line = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
                content.append(Paragraph(formatted_line, self.styles['PDFBodyText']))
            
            # Handle bullet points
            elif line.startswith('- '):
                content.append(Paragraph(f"• {line[2:]}", self.styles['PDFBulletText']))
            
            # Handle code blocks (simplified)
            elif line.startswith('```'):
                continue  # Skip code block delimiters
            
            # Regular paragraph
            else:
                content.append(Paragraph(line, self.styles['PDFBodyText']))
        
        return content