#!/usr/bin/env python3
"""
PDF Report Generator for Blood Test Analysis
Generates a professional PDF report from blood test analysis results.
"""

import sys
from datetime import datetime
from analyze_blood_test import BloodTestAnalyzer
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.pdfgen import canvas


class BloodTestPDFGenerator:
    """Generates professional PDF reports from blood test analysis."""
    
    def __init__(self, output_filename: str):
        self.output_filename = output_filename
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        if 'CustomTitle' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=30,
                alignment=1  # Center
            ))
        
        if 'SectionHeader' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=self.styles['Heading2'],
                fontSize=16,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=12,
                spaceBefore=12
            ))
        
        if 'BodyText' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='BodyText',
                parent=self.styles['Normal'],
                fontSize=10,
                leading=14
            ))
        
        if 'CriticalAlert' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='CriticalAlert',
                parent=self.styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#c0392b'),
                backColor=colors.HexColor('#fadbd8'),
                leading=14
            ))
    
    def get_status_color(self, status: str) -> colors.HexColor:
        """Get color for status."""
        color_map = {
            'normal': colors.HexColor('#27ae60'),
            'high': colors.HexColor('#e74c3c'),
            'low': colors.HexColor('#f39c12'),
            'critical': colors.HexColor('#8b0000')
        }
        return color_map.get(status, colors.HexColor('#34495e'))
    
    def create_header_table(self, patient_info: dict) -> Table:
        """Create header table with patient information."""
        data = [
            ['Patient Name:', patient_info.get('name', '[REDACTED]')],
            ['Date of Birth:', patient_info.get('dob', 'N/A')],
            ['Age:', patient_info.get('age', 'N/A')],
            ['Gender:', patient_info.get('gender', 'N/A')],
            ['Collection Date:', patient_info.get('collection_date', 'N/A')],
            ['Accession Number:', patient_info.get('accession', 'N/A')]
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7'))
        ]))
        return table
    
    def create_results_table(self, results: list, show_all: bool = False) -> Table:
        """Create results table."""
        # Header
        headers = ['Test Name', 'Result', 'Unit', 'Reference Range', 'Status']
        data = [headers]
        
        # Add rows
        for result in results:
            if not show_all and result['status'] == 'normal':
                continue
                
            status_display = result['status'].upper()
            if result.get('severity'):
                status_display += f" ({result['severity'].upper()})"
            
            value_str = f"{result['value']}"
            if result.get('deviation_percent'):
                value_str += f" ({result['deviation_percent']:+.1f}%)"
            
            data.append([
                result['name'],
                value_str,
                result['unit'] or '',
                result['reference_range'] or 'N/A',
                status_display
            ])
        
        if len(data) == 1:  # Only headers
            data.append(['All values within normal range', '', '', '', 'NORMAL'])
        
        table = Table(data, colWidths=[2.5*inch, 1*inch, 0.8*inch, 1.5*inch, 1.2*inch])
        
        # Style the table
        style = TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        # Color code abnormal values
        for i, result in enumerate(results, start=1):
            if not show_all and result['status'] == 'normal':
                continue
            if result['status'] != 'normal':
                status_color = self.get_status_color(result['status'])
                style.add('TEXTCOLOR', (4, i), (4, i), status_color)
                if result['status'] in ['high', 'low', 'critical']:
                    style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#fff5f5'))
        
        table.setStyle(style)
        return table
    
    def generate_pdf(self, analysis_data: dict):
        """Generate the complete PDF report."""
        doc = SimpleDocTemplate(
            self.output_filename,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Blood Test Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))
        
        # Report date
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        story.append(Paragraph(f"<i>Report Generated: {report_date}</i>", self.styles['BodyText']))
        story.append(Spacer(1, 0.3*inch))
        
        # Patient Information
        story.append(Paragraph("Patient Information", self.styles['SectionHeader']))
        story.append(self.create_header_table(analysis_data['patient_info']))
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        summary = analysis_data['summary']
        summary_text = f"""
        <b>Total Tests Analyzed:</b> {summary['total_tests']}<br/>
        <b>Normal Values:</b> {summary['normal_tests']}<br/>
        <b>Abnormal Values:</b> {summary['abnormal_tests']}<br/>
        <b>Critical Values:</b> {summary['critical_count']}
        """
        story.append(Paragraph(summary_text, self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        
        # Critical Alerts
        if analysis_data['critical_results']:
            story.append(Paragraph("⚠️ Critical Alerts", self.styles['SectionHeader']))
            for critical in analysis_data['critical_results']:
                alert_text = f"""
                <b>{critical['name']}</b>: {critical['value']} {critical['unit']} 
                (Reference: {critical['reference_range']})
                """
                story.append(Paragraph(alert_text, self.styles['CriticalAlert']))
                story.append(Spacer(1, 0.1*inch))
            story.append(Spacer(1, 0.2*inch))
        
        # Abnormal Results
        if analysis_data['abnormal_results']:
            story.append(Paragraph("Abnormal Results", self.styles['SectionHeader']))
            story.append(self.create_results_table(analysis_data['abnormal_results']))
            story.append(Spacer(1, 0.3*inch))
        
        # All Results
        story.append(PageBreak())
        story.append(Paragraph("Complete Test Results", self.styles['SectionHeader']))
        story.append(self.create_results_table(analysis_data['all_results'], show_all=True))
        story.append(Spacer(1, 0.3*inch))
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        recommendations = []
        
        if analysis_data['critical_results']:
            recommendations.append(
                "• <b>Immediate medical attention</b> is recommended for critical values. "
                "Please consult with your healthcare provider as soon as possible."
            )
        
        if analysis_data['abnormal_results']:
            recommendations.append(
                f"• {len(analysis_data['abnormal_results'])} test(s) showed values outside the normal range. "
                "Review these results with your healthcare provider."
            )
        
        if summary['normal_tests'] == summary['total_tests']:
            recommendations.append(
                "• All test values are within normal ranges. Continue with regular monitoring as recommended by your healthcare provider."
            )
        else:
            recommendations.append(
                "• Follow up with your healthcare provider to discuss any abnormal results and determine appropriate next steps."
            )
        
        recommendations.append(
            "• This report is for informational purposes only and should not replace professional medical advice."
        )
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.styles['BodyText']))
            story.append(Spacer(1, 0.1*inch))
        
        # Footer/Disclaimer
        story.append(Spacer(1, 0.3*inch))
        disclaimer = """
        <i><font size="8">
        <b>Disclaimer:</b> This report is generated from laboratory test results and is intended for informational purposes only. 
        It should not be used as a substitute for professional medical advice, diagnosis, or treatment. 
        Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.
        </font></i>
        """
        story.append(Paragraph(disclaimer, self.styles['BodyText']))
        
        # Build PDF
        doc.build(story)
        print(f"✓ PDF report generated successfully: {self.output_filename}")


def main():
    """Main function to run analysis and generate PDF."""
    # PDF content from the provided data
    pdf_content = """
    Patient: MARADIAGA, HECTOR
    DOB: 09/21/1990
    Age: 34Y
    Gender: M
    Collection Date: 06/20/25
    Accession: 2506210219
    """
    
    # Analyze the blood test
    analyzer = BloodTestAnalyzer()
    analysis_data = analyzer.analyze_from_pdf_data(pdf_content)
    
    # Generate PDF
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"blood_test_report_{timestamp}.pdf"
    
    generator = BloodTestPDFGenerator(output_filename)
    generator.generate_pdf(analysis_data)
    
    # Print summary
    print("\n" + "="*60)
    print("BLOOD TEST ANALYSIS SUMMARY")
    print("="*60)
    print(f"Patient: {analysis_data['patient_info']['name']}")
    print(f"Collection Date: {analysis_data['patient_info']['collection_date']}")
    print(f"\nTotal Tests: {analysis_data['summary']['total_tests']}")
    print(f"Normal: {analysis_data['summary']['normal_tests']}")
    print(f"Abnormal: {analysis_data['summary']['abnormal_tests']}")
    print(f"Critical: {analysis_data['summary']['critical_count']}")
    
    if analysis_data['abnormal_results']:
        print("\nAbnormal Results:")
        for result in analysis_data['abnormal_results']:
            print(f"  • {result['name']}: {result['value']} {result['unit']} ({result['status'].upper()})")
    
    print("\n" + "="*60)
    print(f"PDF Report: {output_filename}")
    print("="*60)


if __name__ == "__main__":
    main()

