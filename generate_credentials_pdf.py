import os
import sys
from pathlib import Path

# Setup Django context
BASE_DIR = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aqm_backend.settings")
import django
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def generate_pdf():
    pdf_path = r"C:\Users\nikhi\Documents\AQM Application\VVPIET_AQM_Credentials_List.pdf"
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        alignment=1, # Center
        textColor=colors.HexColor('#0f172a')
    )
    
    sub_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor('#1e40af')
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        alignment=1,
        textColor=colors.HexColor('#475569')
    )

    cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#1e293b')
    )

    cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#0f172a')
    )

    cell_code = ParagraphStyle(
        'TableCellCode',
        parent=styles['Normal'],
        fontName='Courier-Bold',
        fontSize=8.5,
        leading=10,
        textColor=colors.HexColor('#1e3a8a')
    )

    th_style = ParagraphStyle(
        'TableHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        alignment=1,
        textColor=colors.white
    )

    footer_style = ParagraphStyle(
        'FooterNote',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#64748b')
    )

    story = []

    # Header
    story.append(Paragraph("V.V.P. INSTITUTE OF ENGINEERING &amp; TECHNOLOGY, SOLAPUR", title_style))
    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING", sub_style))
    story.append(Paragraph("Academic Quality Monitoring (AQM) Portal &mdash; Official Login Credentials Directory", meta_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2563eb'), spaceBefore=2, spaceAfter=10))

    # Table Header Row
    headers = [
        Paragraph("Sr.", th_style),
        Paragraph("Full Name", th_style),
        Paragraph("Role", th_style),
        Paragraph("Login ID / Username", th_style),
        Paragraph("Default Password", th_style),
        Paragraph("Designation", th_style),
        Paragraph("Official Email", th_style),
        Paragraph("Employee ID", th_style),
    ]

    data = [headers]

    users = User.objects.order_by('id')
    for idx, u in enumerate(users, 1):
        role_label = u.role.replace('_', ' ')
        if u.role == 'AQM_DEAN':
            role_label = 'AQM Dean'

        data.append([
            Paragraph(str(idx), cell_style),
            Paragraph(u.full_name, cell_bold),
            Paragraph(role_label, cell_style),
            Paragraph(u.username, cell_code),
            Paragraph("Campus@123", cell_code),
            Paragraph(u.designation or "Staff", cell_style),
            Paragraph(u.email or f"{u.username}@vvpengineering.org", cell_style),
            Paragraph(u.employee_id or "—", cell_style)
        ])

    col_widths = [26, 120, 75, 95, 80, 140, 140, 65]
    table = Table(data, colWidths=col_widths, repeatRows=1)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f8fafc')]),
    ]))

    story.append(table)
    story.append(Spacer(1, 14))

    # Notes & Credits
    story.append(Paragraph(
        "<b>Important Notice:</b> All faculty and staff accounts are initialized with temporary default password <code>Campus@123</code>. "
        "Upon first sign in, users can change their password under 'My Profile'. "
        "Students do not require credentials and submit feedback directly via 14-digit PRN.",
        footer_style
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>Project Credits:</b> Nikhil Karadkar &bull; Gayatri Yedage &bull; Shreya Aralimar &bull; Sanskruti Guled &bull; Sakshi Mense",
        footer_style
    ))

    doc.build(story)
    print(f"Credentials PDF successfully generated at: {pdf_path}")

if __name__ == '__main__':
    generate_pdf()
