from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from datetime import datetime
import os


def generate_certificate_pdf(certificate_data: dict, output_path: str):
    """
    Generate a PDF certificate
    certificate_data should contain:
    - user_name
    - course_title
    - instructor_name
    - issued_at
    - certificate_id
    - completion_score (optional)
    """
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width / 2, height - 2 * inch, "Certificate of Completion")
    
    # Subtitle
    c.setFont("Helvetica", 16)
    c.drawCentredString(width / 2, height - 2.8 * inch, "This certifies that")
    
    # Student Name
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 3.6 * inch, certificate_data["user_name"])
    
    # Course completion text
    c.setFont("Helvetica", 16)
    c.drawCentredString(width / 2, height - 4.4 * inch, "has successfully completed the course")
    
    # Course Title
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(width / 2, height - 5.2 * inch, certificate_data["course_title"])
    
    # Date
    c.setFont("Helvetica", 14)
    date_str = certificate_data["issued_at"].strftime("%B %d, %Y")
    c.drawCentredString(width / 2, height - 6.2 * inch, f"Issued on {date_str}")
    
    # Score (if available)
    if certificate_data.get("completion_score"):
        c.drawCentredString(
            width / 2, 
            height - 6.7 * inch, 
            f"Final Score: {certificate_data['completion_score']:.1f}%"
        )
    
    # Instructor signature section
    c.setFont("Helvetica", 12)
    c.drawString(1.5 * inch, 2 * inch, "_" * 30)
    c.drawString(1.5 * inch, 1.7 * inch, certificate_data["instructor_name"])
    c.drawString(1.5 * inch, 1.5 * inch, "Instructor")
    
    # Certificate ID
    c.setFont("Helvetica", 8)
    c.drawString(0.5 * inch, 0.5 * inch, f"Certificate ID: {certificate_data['certificate_id']}")
    
    # Border
    c.setLineWidth(3)
    c.rect(0.5 * inch, 0.5 * inch, width - inch, height - inch)
    
    c.save()
    
    return output_path

