from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import datetime

doc = Document()

# ── Page Margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3)
    section.right_margin  = Cm(2.5)

# ── Helpers ───────────────────────────────────────────────────────────────────
def heading(text, level=1, color=RGBColor(0x1e, 0x29, 0x3b)):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in p.runs:
        run.font.color.rgb = color
        run.font.bold = True
    return p

def body(text, size=11, spacing_after=8):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in p.runs:
        run.font.size = Pt(size)
        run.font.name = "Calibri"
    p.paragraph_format.space_after  = Pt(spacing_after)
    p.paragraph_format.line_spacing = Pt(18)
    return p

def bullet(items):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            run.font.size = Pt(11)
            run.font.name = "Calibri"

def divider():
    doc.add_paragraph("─" * 70)

# ══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph("\n\n")
t = doc.add_paragraph("EduTrack")
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = t.runs[0]
run.font.size = Pt(36)
run.font.bold = True
run.font.color.rgb = RGBColor(0x1e, 0x29, 0x3b)
run.font.name = "Calibri"

sub = doc.add_paragraph("Advanced Student Management & Analytics System")
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.runs[0].font.size = Pt(16)
sub.runs[0].font.color.rgb = RGBColor(0x3b, 0x82, 0xf6)
sub.runs[0].font.name = "Calibri"

doc.add_paragraph("\n")

meta_lines = [
    ("Project Type",  "Web Application – Flask & SQLite"),
    ("Developed By",  "Mann Saini"),
    ("Technology",    "Python · Flask · SQLAlchemy · Bootstrap 5 · Chart.js"),
    ("Date",          datetime.date.today().strftime("%B %d, %Y")),
]
for label, value in meta_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(f"{label}: ")
    r1.bold = True; r1.font.size = Pt(12); r1.font.name = "Calibri"
    r2 = p.add_run(value)
    r2.font.size = Pt(12); r2.font.name = "Calibri"

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 1. INTRODUCTION
# ══════════════════════════════════════════════════════════════════════════════
heading("1. Introduction")
body(
    "EduTrack is a modern, web-based Student Management and Analytics System developed "
    "using the Python Flask framework. The system is designed to help academic institutions "
    "efficiently manage student records, track attendance, analyse performance, and gain "
    "real-time data insights through an interactive dashboard — all from a single, clean "
    "web interface accessible through any browser."
)
body(
    "Traditional student management relies heavily on spreadsheets and paper-based records, "
    "making it error-prone, slow, and difficult to analyse at scale. EduTrack replaces this "
    "with a fully digital, role-based system that allows administrators to add, update, search "
    "and delete student records instantly, perform bulk data imports via CSV, visualise "
    "enrollment trends with interactive charts, and receive AI-powered insights about student "
    "risk levels — all in real time."
)

heading("1.1 Objectives", level=2)
bullet([
    "Provide a secure, role-based login system for administrators.",
    "Allow complete CRUD operations on student records.",
    "Enable bulk student data import through CSV file upload.",
    "Display real-time analytics using interactive Chart.js visualisations.",
    "Implement a predictive AI insights panel to flag at-risk students.",
    "Provide daily attendance tracking with automatic percentage recalculation.",
    "Support document management (profile photo and PDF upload per student).",
    "Deliver a modern, responsive UI with dark mode support.",
])
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 2. TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════════════════
heading("2. Technology Stack")
body("The following technologies were selected to build EduTrack:")

table = doc.add_table(rows=1, cols=3)
table.style = "Light List Accent 1"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = table.rows[0].cells
hdr[0].text = "Layer"
hdr[1].text = "Technology"
hdr[2].text = "Purpose"
for cell in hdr:
    cell.paragraphs[0].runs[0].bold = True

rows = [
    ("Backend",      "Python 3 + Flask",        "Web server, routing, business logic"),
    ("Database ORM", "SQLAlchemy + SQLite",      "Structured data storage and queries"),
    ("Auth",         "Flask-Login + Werkzeug",   "Session management & password hashing"),
    ("Frontend",     "HTML5, CSS3, Bootstrap 5", "Responsive UI layout and components"),
    ("Charts",       "Chart.js",                 "Interactive doughnut, bar, line charts"),
    ("AJAX",         "Fetch API (JavaScript)",   "Real-time updates without page reload"),
    ("Exports",      "Python csv module",        "CSV import / export functionality"),
]
for layer, tech, purpose in rows:
    r = table.add_row().cells
    r[0].text = layer
    r[1].text = tech
    r[2].text = purpose

doc.add_paragraph()
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 3. SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
heading("3. System Architecture")
body(
    "EduTrack follows the MVC (Model-View-Controller) design pattern implemented through "
    "Flask's Blueprint system. The application is bootstrapped using the Application Factory "
    "pattern, which promotes modularity and makes the codebase easy to scale."
)

heading("3.1 Project Structure", level=2)
structure = (
    "student_system/\n"
    "├── app.py               ← Entry point\n"
    "├── config.py            ← Configuration (SECRET_KEY, DB URI)\n"
    "├── run.py               ← Production runner\n"
    "├── app/\n"
    "│   ├── __init__.py      ← Application Factory (create_app)\n"
    "│   ├── models.py        ← SQLAlchemy ORM models\n"
    "│   ├── routes/\n"
    "│   │   ├── admin.py     ← Admin blueprint (UI routes)\n"
    "│   │   ├── api.py       ← REST API blueprint (JSON routes)\n"
    "│   │   └── auth.py      ← Authentication blueprint\n"
    "│   ├── templates/       ← Jinja2 HTML templates\n"
    "│   └── static/\n"
    "│       └── js/main.js   ← Frontend JavaScript (AJAX)\n"
    "└── instance/app.db      ← SQLite database file"
)
p = doc.add_paragraph(structure)
p.paragraph_format.space_after = Pt(8)
for run in p.runs:
    run.font.name = "Courier New"
    run.font.size = Pt(9)

heading("3.2 Blueprint Registration", level=2)
bullet([
    "auth_bp  → mounted at / (handles /login and /logout)",
    "admin_bp → mounted at /admin (handles all admin UI pages)",
    "api_bp   → mounted at /api (provides JSON REST endpoints)",
])
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 4. DATABASE DESIGN
# ══════════════════════════════════════════════════════════════════════════════
heading("4. Database Design")
body(
    "EduTrack uses four SQLAlchemy ORM models stored in a local SQLite database file "
    "(instance/app.db). The schema is automatically created on first launch via db.create_all()."
)

models = [
    ("User",        ["id (PK)", "username", "email", "password_hash", "role (admin/user)"]),
    ("Student",     ["id (PK)", "name", "roll_no", "course", "email", "marks", "attendance_pct", "photo_path", "document_path", "created_at"]),
    ("Attendance",  ["id (PK)", "student_id (FK)", "date", "status (Present/Absent)"]),
    ("ActivityLog", ["id (PK)", "user_id (FK)", "action", "timestamp"]),
]
for model_name, fields in models:
    heading(f"4.{models.index((model_name, fields))+1} {model_name} Model", level=2)
    bullet(fields)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 5. KEY FEATURES
# ══════════════════════════════════════════════════════════════════════════════
heading("5. Key Features & Modules")

heading("5.1 Secure Authentication", level=2)
body(
    "The login system uses Flask-Login to manage user sessions and Werkzeug's "
    "generate_password_hash / check_password_hash for secure bcrypt-style password storage. "
    "An admin account (username: admin, password: college123) is automatically seeded on first "
    "launch. All protected routes use the @login_required decorator. The Settings page allows "
    "the admin to update their password at any time."
)

heading("5.2 Interactive Analytics Dashboard", level=2)
body(
    "The dashboard auto-refreshes every 10 seconds using JavaScript's setInterval + Fetch API "
    "calling the /admin/api/dashboard_data endpoint. It renders three Chart.js visualisations:"
)
bullet([
    "Doughnut Chart – Course-wise student distribution. Clicking a segment navigates to the filtered records page.",
    "Line Chart – Daily enrollment trend over the last 7 days.",
    "Bar Chart – Top 5 students ranked by marks percentage.",
])

heading("5.3 Smart AI Insights Panel", level=2)
body(
    "The dashboard displays three real-time computed insights:"
)
bullet([
    "Top Student – The student with the highest marks in the current filter.",
    "Most Popular Course – The course with the highest enrollment count.",
    "At-Risk Count – Number of students with attendance below 75%.",
])

heading("5.4 Real-Time Smart Search", level=2)
body(
    "The records table uses the JavaScript Fetch API to query /api/students?q=...&course=... "
    "as the user types, without any page reload. Results are rendered dynamically in the DOM "
    "with matching text highlighted in yellow. Students with marks < 40 or attendance < 75% "
    "receive a red 'At Risk' badge; students with marks > 85% receive a green 'Top Performer' badge."
)

heading("5.5 Student Profile & Document Management", level=2)
body(
    "Each student has a dedicated profile page accessible from the records table. Admins can "
    "edit academic details (name, email, course, marks, attendance) via a modal form. The profile "
    "page also supports uploading a profile photo and a PDF document, both stored in app/static/uploads/."
)

heading("5.6 Attendance Module", level=2)
body(
    "The Attendance page shows all students for a selected date. Admins can toggle each student "
    "as Present or Absent using radio buttons and save the entire register in one click. The system "
    "automatically recalculates the overall attendance_pct for each student and updates the database."
)

heading("5.7 CSV Bulk Import & Export", level=2)
body(
    "Admins can upload a CSV file (columns: Name, Email, Course) from the dashboard. The backend "
    "normalises all column headers to lowercase and strips whitespace before parsing, preventing "
    "the 'Unknown' insertion bug. Roll numbers are auto-generated sequentially. Exporting downloads "
    "a complete student_report.csv containing all database fields."
)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 6. SECURITY
# ══════════════════════════════════════════════════════════════════════════════
heading("6. Security Implementation")
bullet([
    "All passwords are hashed using Werkzeug (PBKDF2-SHA256) — plain-text passwords are never stored.",
    "All admin routes are protected with a custom @admin_required decorator that checks both login status and user role.",
    "Session data is fully cleared on logout using session.clear() + logout_user().",
    "File uploads are restricted by MIME type (images for photos, .pdf for documents).",
    "The SECRET_KEY is stored in a .env file and loaded via python-dotenv, never hardcoded.",
])
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 7. UI / UX
# ══════════════════════════════════════════════════════════════════════════════
heading("7. UI / UX Design")
body(
    "The entire application uses a shared base.html Jinja2 template, ensuring a consistent "
    "sidebar navigation and flash message system across all pages. The sidebar includes: "
    "Dashboard, Add Student (modal), Smart Search, Student Profiles, Attendance, Settings, "
    "Dark Mode toggle, and Logout."
)
bullet([
    "Dark Mode – Toggled via JavaScript and persisted in localStorage between sessions.",
    "Hover Lift Effect – CSS transition: transform translateY(-5px) applied on card hover.",
    "Bootstrap Popovers – Student name hover in the records table shows a quick-preview card.",
    "Responsive Layout – Bootstrap's grid system ensures the UI adapts across screen sizes.",
    "Flash Messages – Success/error feedback appears on every form action and auto-dismisses.",
])
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 8. TESTING
# ══════════════════════════════════════════════════════════════════════════════
heading("8. Testing & Validation")

table2 = doc.add_table(rows=1, cols=3)
table2.style = "Light List Accent 1"
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
h2 = table2.rows[0].cells
h2[0].text = "Feature Tested"
h2[1].text = "Test Case"
h2[2].text = "Result"
for cell in h2:
    cell.paragraphs[0].runs[0].bold = True

tests = [
    ("Login",          "Valid credentials",             "✅ Redirects to dashboard"),
    ("Login",          "Wrong password",                "✅ Shows error flash"),
    ("Logout",         "Click logout button",           "✅ Session cleared, login page shown"),
    ("Add Student",    "Submit form with all fields",   "✅ Student appears in records"),
    ("CSV Upload",     "Upload 3-column CSV",           "✅ All rows inserted correctly"),
    ("CSV Upload",     "Upload CSV with wrong headers", "✅ Rows skipped, no 'Unknown' inserted"),
    ("Search",         "Type partial name",             "✅ Table filters in real time"),
    ("Delete Student", "Click delete button",           "✅ Record removed instantly"),
    ("Attendance",     "Mark present, save",            "✅ attendance_pct recalculated"),
    ("Password",       "Update in Settings",            "✅ New hash saved, login works"),
    ("Dark Mode",      "Toggle and refresh",            "✅ Preference persisted"),
]
for f, tc, r in tests:
    row = table2.add_row().cells
    row[0].text = f
    row[1].text = tc
    row[2].text = r

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 9. FUTURE ENHANCEMENTS
# ══════════════════════════════════════════════════════════════════════════════
heading("9. Future Enhancements")
bullet([
    "Machine Learning Integration – Use scikit-learn to build a genuine dropout-prediction model trained on marks and attendance history.",
    "Cloud Deployment – Deploy on Render or Railway with PostgreSQL replacing SQLite for production scalability.",
    "Email Notifications – Send automated attendance alerts to students via Flask-Mail.",
    "Student Self-Service Portal – Allow students to log in, view their own profile, marks, and attendance.",
    "Excel & PDF Export – Integrate openpyxl and ReportLab for richer export formats.",
    "REST API Documentation – Add Swagger / OpenAPI documentation for the /api/* endpoints.",
    "Two-Factor Authentication (2FA) – Add TOTP-based 2FA for the admin account.",
])

# ══════════════════════════════════════════════════════════════════════════════
# 10. CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
heading("10. Conclusion")
body(
    "EduTrack successfully transforms a traditional paper-based student management workflow "
    "into a fully digital, data-driven system. By combining the simplicity of Flask with the "
    "power of SQLAlchemy, Chart.js, and modern JavaScript, the application delivers a rich, "
    "interactive experience that is both functional and visually impressive."
)
body(
    "The system handles every core requirement of a real educational institution — secure "
    "authentication, complete student lifecycle management, daily attendance tracking, bulk data "
    "operations, and real-time performance analytics — all within a clean, responsive interface "
    "that works on any device."
)
body(
    "This project demonstrates strong proficiency in full-stack web development, database design, "
    "RESTful API architecture, and modern UI/UX principles, making it highly suitable for "
    "academic submission, hackathon presentation, or further development into a production-ready "
    "platform."
)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════════════════
output_path = r"c:\Users\mann saini\OneDrive\Desktop\EduTrack_Project_Report.docx"
doc.save(output_path)
print(f"Report saved to: {output_path}")
