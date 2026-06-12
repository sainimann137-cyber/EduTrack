from fpdf import FPDF
from flask import make_response
from datetime import datetime
from app.utils.ml_model import predictor

class StudentPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 16)
        self.cell(0, 10, 'Student Report Card', border=False, ln=1, align='C')
        self.ln(5)
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}', align='C')

def generate_student_report(student):
    pdf = StudentPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', '', 12)
    # Basic Info
    pdf.cell(0, 10, f'Name: {student.name}', ln=1)
    pdf.cell(0, 10, f'Roll No: {student.roll_no}', ln=1)
    pdf.cell(0, 10, f'Course: {student.course}', ln=1)
    pdf.cell(0, 10, f'Email: {student.email or "N/A"}', ln=1)
    enrollment = student.created_at.strftime("%Y-%m-%d") if getattr(student, 'created_at', None) else "N/A"
    pdf.cell(0, 10, f'Enrollment Date: {enrollment}', ln=1)
    pdf.ln(5)
    # Academic
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, 'Academic Performance', ln=1)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(0, 10, f'Marks: {student.marks} %', ln=1)
    pdf.cell(0, 10, f'Attendance: {student.attendance_pct:.1f} %', ln=1)
    pdf.ln(5)
    # Prediction
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, 'Risk Prediction', ln=1)
    pdf.set_font('Helvetica', '', 12)
    prediction = predictor.predict_risk(student.marks, student.attendance_pct)
    pdf.cell(0, 10, f'Prediction: {prediction}', ln=1)
    # Output PDF bytes
    pdf_bytes = pdf.output(dest='S').encode('latin1')
    response = make_response(pdf_bytes)
    response.headers.set('Content-Type', 'application/pdf')
    response.headers.set('Content-Disposition', f'attachment; filename=Student_{student.roll_no}_Report.pdf')
    return response

def generate_bulk_report(students):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 10, 'EduTrack: Bulk Student Summary', ln=True, align='C')
    pdf.ln(10)
    
    # Table Header
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(10, 10, 'ID', 1, 0, 'C', True)
    pdf.cell(50, 10, 'Name', 1, 0, 'C', True)
    pdf.cell(40, 10, 'Roll No', 1, 0, 'C', True)
    pdf.cell(40, 10, 'Course', 1, 0, 'C', True)
    pdf.cell(20, 10, 'Marks', 1, 0, 'C', True)
    pdf.cell(30, 10, 'Attendance', 1, 1, 'C', True)
    
    # Table Rows
    pdf.set_font('Helvetica', '', 9)
    for s in students:
        pdf.cell(10, 8, str(s.id), 1)
        pdf.cell(50, 8, str(s.name)[:25], 1)
        pdf.cell(40, 8, str(s.roll_no), 1)
        pdf.cell(40, 8, str(s.course), 1)
        pdf.cell(20, 8, f"{s.marks}%", 1, 0, 'C')
        pdf.cell(30, 8, f"{s.attendance_pct:.1f}%", 1, 1, 'C')
        
    pdf_bytes = pdf.output(dest='S').encode('latin1')
    response = make_response(pdf_bytes)
    response.headers.set('Content-Type', 'application/pdf')
    response.headers.set('Content-Disposition', 'attachment; filename=bulk_student_report.pdf')
    return response
