from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
import os

def generate_pdf_report(scan_results, output_path="dac8_report.pdf"):
    """
    Generate a PDF report from scan results
    """
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = styles['Heading1']
    title_style.alignment = 1
    story.append(Paragraph("DAC8 Compliance Report", title_style))
    story.append(Spacer(1, 12))

    # Meta info
    story.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d')}", styles['Normal']))
    story.append(Paragraph(f"Wallet: {scan_results.get('wallet_address', 'N/A')}", styles['Normal']))
    story.append(Spacer(1, 12))

    # Compliance Score
    score = scan_results.get('compliance_score', 0)
    story.append(Paragraph(f"Compliance Score: {score}/100", styles['Heading2']))
    story.append(Spacer(1, 12))

    # Summary Table
    data = [
        ['Category', 'Value'],
        ['Total Transactions', scan_results.get('total_transactions', 0)],
        ['Reportable Transactions', scan_results.get('reportable_transactions', 0)],
        ['Total Acquisitions (EUR)', f"{scan_results.get('total_acquisitions_eur', 0):,.2f}"],
        ['Total Disposals (EUR)', f"{scan_results.get('total_disposals_eur', 0):,.2f}"],
    ]
    
    t = Table(data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))

    # Red Flags
    if scan_results.get('red_flags'):
        story.append(Paragraph("⚠️ Red Flags Detected", styles['Heading2']))
        for flag in scan_results['red_flags']:
            text = f"<b>{flag['severity'].upper()}: {flag['type']}</b><br/>{flag['description']}"
            story.append(Paragraph(text, styles['Normal']))
            story.append(Spacer(1, 5))

    # Build PDF
    try:
        doc.build(story)
        return output_path
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return None

