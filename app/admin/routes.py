from flask import render_template, redirect, url_for, flash, request, jsonify, Response
from flask_login import login_required, current_user
from app.admin import admin_bp
from app.models import Student, ActivityLog, Attendance
from app.extensions import db, socketio
from functools import wraps
import os
import csv
import io
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from app.utils.ml_model import predictor

# Setup logger
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'csv'}
MAX_FILE_SIZE = 5 * 1024 * 1024 # 5MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash('Access Denied: Insufficient Permissions.', 'danger')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def log_activity(action):
    try:
        log = ActivityLog(user_id=current_user.id, action=action)
        db.session.add(log)
    except Exception as e:
        logger.error(f"Failed to log activity: {str(e)}")

@admin_bp.route('/')
@role_required('admin', 'teacher')
def index():
    # Fetch initial data for charts safely
    courses = db.session.query(Student.course, db.func.count(Student.id)).filter(Student.course != None).group_by(Student.course).all()
    
    course_labels = [c[0] for c in courses] if courses else ["No Data"]
    course_data = [c[1] for c in courses] if courses else [0]
    
    # Debug safety (Optional but recommended by user)
    print(f"Dashboard Load: {len(course_labels)} courses found.")
    
    return render_template('index.html', 
                           course_labels=course_labels, 
                           course_data=course_data)

@admin_bp.route('/records')
@role_required('admin', 'teacher')
def records():
    students = Student.query.order_by(db.cast(Student.roll_no, db.Integer).asc()).all()
    return render_template('records.html', students=students)

@admin_bp.route('/update', methods=['POST'])
@role_required('admin', 'teacher')
def update_student():
    sid = request.form.get('id')
    try:
        student = Student.query.get_or_404(sid)
        student.name = request.form.get('name')
        student.email = request.form.get('email')
        student.course = request.form.get('course')
        student.marks = float(request.form.get('marks') or 0.0)
        student.attendance_pct = float(request.form.get('attendance_pct') or 0.0)
        
        db.session.commit()
        log_activity(f"Updated profile for {student.name}")
        socketio.emit('dashboard_update')
        flash("Record updated successfully!", "success")
        return redirect(url_for('admin.student_profile', id=sid))
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating student {sid}: {str(e)}")
        flash("Failed to update record. Please check inputs.", "danger")
        return redirect(url_for('admin.records'))

@admin_bp.route('/add', methods=['POST'])
@role_required('admin')
def add_student():
    try:
        name = request.form.get('name')
        course = request.form.get('course')
        email = request.form.get('email')
        
        # Smart roll number generation
        max_roll = db.session.query(db.func.max(db.cast(Student.roll_no, db.Integer))).scalar() or 0
        new_roll = str(max_roll + 1)
        
        student = Student(name=name, course=course, roll_no=new_roll, email=email)
        db.session.add(student)
        db.session.commit()
        
        log_activity(f"Enrolled new student: {name} (Roll: {new_roll})")
        socketio.emit('dashboard_update')
        flash(f"Student {name} enrolled successfully with Roll No {new_roll}.", "success")
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error adding student: {str(e)}")
        flash("Failed to enroll student.", "danger")
        
    return redirect(url_for('admin.records'))

@admin_bp.route('/student/<int:id>')
@role_required('admin', 'teacher')
def student_profile(id):
    student = Student.query.get_or_404(id)
    prediction = predictor.predict_risk(student.marks, student.attendance_pct)
    return render_template('profile.html', student=student, ai_prediction=prediction)

@admin_bp.route('/student/<int:id>/report')
@role_required('admin', 'teacher')
def student_report(id):
    try:
        student = Student.query.get_or_404(id)
        from app.utils.pdf_report import generate_student_report
        return generate_student_report(student)
    except Exception as e:
        logger.error(f"Error generating PDF for student {id}: {str(e)}")
        flash("Could not generate PDF report.", "danger")
        return redirect(url_for('admin.student_profile', id=id))

@admin_bp.route('/student/<int:id>/upload', methods=['POST'])
@role_required('admin', 'teacher')
def upload_file(id):
    student = Student.query.get_or_404(id)
    file = request.files.get('file')
    file_type = request.form.get('file_type')
    
    if not file or not file.filename:
        flash("No file selected", "warning")
        return redirect(url_for('admin.student_profile', id=id))

    if not allowed_file(file.filename):
        flash("Invalid file type. Allowed: PNG, JPG, JPEG, PDF", "danger")
        return redirect(url_for('admin.student_profile', id=id))

    # Size check
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        flash("File too large. Max size is 5MB.", "danger")
        return redirect(url_for('admin.student_profile', id=id))
    
    try:
        filename = secure_filename(f"{student.roll_no}_{file.filename}")
        upload_dir = os.path.join('app', 'static', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        if file_type == 'photo':
            student.photo_path = f"uploads/{filename}"
        else:
            student.document_path = f"uploads/{filename}"
            
        db.session.commit()
        log_activity(f"Uploaded {file_type} for {student.name}")
        flash(f"{file_type.capitalize()} uploaded successfully!", "success")
    except Exception as e:
        logger.error(f"File upload failed for student {id}: {str(e)}")
        flash("File upload failed due to server error.", "danger")
            
    return redirect(url_for('admin.student_profile', id=id))

@admin_bp.route('/attendance', methods=['GET', 'POST'])
@role_required('admin', 'teacher')
def attendance():
    if request.method == 'POST':
        try:
            date_str = request.form.get('date')
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()
            
            students = Student.query.all()
            for s in students:
                status = request.form.get(f'status_{s.id}')
                if status:
                    att = Attendance.query.filter_by(student_id=s.id, date=date_obj).first()
                    if att:
                        att.status = status
                    else:
                        att = Attendance(student_id=s.id, date=date_obj, status=status)
                        db.session.add(att)
            
            db.session.commit()
            
            # Async calculations & Mail logic
            from app.utils.mail_system import send_attendance_warning
            for s in students:
                total = Attendance.query.filter_by(student_id=s.id).count()
                present = Attendance.query.filter_by(student_id=s.id, status='Present').count()
                s.attendance_pct = (present / total * 100) if total > 0 else 100
                if s.attendance_pct < 75:
                    send_attendance_warning(s.email, s.name, s.attendance_pct)
            
            db.session.commit()
            socketio.emit('dashboard_update')
            flash("Attendance saved and analyzed.", "success")
            return redirect(url_for('admin.attendance', date=date_str))
        except Exception as e:
            db.session.rollback()
            logger.error(f"Attendance error: {str(e)}")
            flash("Error recording attendance.", "danger")

    date_filter = request.args.get('date') or datetime.utcnow().strftime('%Y-%m-%d')
    date_obj = datetime.strptime(date_filter, '%Y-%m-%d').date()
    students = Student.query.order_by(db.cast(Student.roll_no, db.Integer).asc()).all()
    att_dict = {a.student_id: a.status for a in Attendance.query.filter_by(date=date_obj).all()}
    
    return render_template('attendance.html', students=students, current_date=date_filter, att_dict=att_dict)

@admin_bp.route('/profiles')
@role_required('admin', 'teacher')
def profiles():
    students = Student.query.order_by(db.cast(Student.roll_no, db.Integer).asc()).all()
    return render_template('profiles.html', students=students)

@admin_bp.route('/settings', methods=['GET', 'POST'])
@role_required('admin')
def settings():
    if request.method == 'POST':
        new_password = request.form.get('new_password')
        if new_password:
            try:
                current_user.set_password(new_password)
                db.session.commit()
                flash("Admin password updated successfully.", "success")
            except Exception as e:
                logger.error(f"Settings update failed: {str(e)}")
                flash("Failed to update password.", "danger")
            return redirect(url_for('admin.settings'))
    return render_template('settings.html')

@admin_bp.route('/export')
@role_required('admin', 'teacher')
def export_csv():
    try:
        students = Student.query.all()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Name', 'Roll No', 'Course', 'Email', 'Marks', 'Attendance %'])
        for s in students: 
            writer.writerow([s.id, s.name, s.roll_no, s.course, s.email, s.marks, s.attendance_pct])
        
        log_activity("Exported database to CSV")
        return Response(output.getvalue(), mimetype="text/csv", headers={"Content-disposition": "attachment; filename=edutrack_export.csv"})
    except Exception as e:
        logger.error(f"CSV Export failed: {str(e)}")
        flash("Export failed.", "danger")
        return redirect(url_for('admin.records'))

@admin_bp.route('/export_pdf')
@role_required('admin', 'teacher')
def export_pdf():
    try:
        students = Student.query.all()
        from app.utils.pdf_report import generate_bulk_report
        return generate_bulk_report(students)
    except Exception as e:
        logger.error(f"Bulk PDF Export failed: {str(e)}")
        flash("Bulk export failed.", "danger")
        return redirect(url_for('admin.records'))

@admin_bp.route('/upload_csv', methods=['POST'])
@role_required('admin')
def upload_csv():
    file = request.files.get('csv_file')
    if not file or not file.filename: 
        flash("No file selected", "danger")
        return redirect(url_for('admin.index'))
    
    if not file.filename.endswith('.csv'):
        flash("Only CSV files are allowed", "danger")
        return redirect(url_for('admin.index'))
        
    try:
        from io import TextIOWrapper
        csv_file = TextIOWrapper(file, encoding='utf-8', errors='replace')
        reader = csv.DictReader(csv_file)
        
        count = 0
        skipped = 0
        max_roll = db.session.query(db.func.max(db.cast(Student.roll_no, db.Integer))).scalar() or 0
        
        for raw_row in reader:
            # Case-insensitive header normalization
            row = {str(k).strip().lower(): str(v).strip() for k, v in raw_row.items() if k}
            
            name = row.get('name')
            email = row.get('email')
            course = row.get('course')
            
            if not name or not email or not course:
                skipped += 1
                continue
                
            count += 1
            new_roll = str(max_roll + count)
            student = Student(name=name, course=course, roll_no=new_roll, email=email)
            db.session.add(student)
                
        db.session.commit()
        log_activity(f"Bulk imported {count} students via CSV (Skipped: {skipped})")
        socketio.emit('dashboard_update')
        flash(f"Import complete: {count} added, {skipped} skipped.", "success")
    except Exception as e: 
        db.session.rollback()
        logger.error(f"CSV Import error: {str(e)}")
        flash(f"Error processing CSV: {str(e)}", "danger")
        
    return redirect(url_for('admin.index'))

@admin_bp.route('/dashboard-data')
@role_required('admin', 'teacher')
def dashboard_data():
    try:
        course_filter = request.args.get('course')
        query = Student.query
        if course_filter:
            query = query.filter_by(course=course_filter)
            
        total_students = query.count()
        students = query.all()
        
        # Performance Analytics
        avg_marks = sum(s.marks for s in students) / total_students if total_students > 0 else 0
        avg_attendance = sum(s.attendance_pct for s in students) / total_students if total_students > 0 else 0
        
        # Course distribution
        courses = db.session.query(Student.course, db.func.count(Student.id)).group_by(Student.course).all()
        
        # At-Risk Analysis
        at_risk = [s for s in students if s.attendance_pct < 65 or s.marks < 40]
        at_risk_count = len(at_risk)
        
        # Smart Recommendations
        recommendations = []
        if at_risk_count > 0:
            recommendations.append(f"Immediate intervention required for {at_risk_count} students with critical metrics.")
            recommendations.append("Priority: Schedule counseling for students below 65% attendance.")
        else:
            recommendations.append("Academic performance is stable across the board.")
            
        if avg_attendance < 75:
            recommendations.append("General attendance is below target (75%). Consider campus-wide awareness.")
            
        # Top Performers
        top_students = sorted(students, key=lambda x: x.marks, reverse=True)[:5]
        
        # Trends
        from collections import defaultdict
        trends = defaultdict(int)
        for s in students:
            dt = s.created_at if s.created_at else datetime.utcnow()
            date_str = dt.strftime('%Y-%m-%d')
            trends[date_str] += 1
            
        sorted_dates = sorted(list(trends.keys()))[-7:]
        trend_labels = []
        trend_data = []
        for d_str in sorted_dates:
            dt = datetime.strptime(d_str, '%Y-%m-%d')
            trend_labels.append(dt.strftime('%b %d'))
            trend_data.append(trends[d_str])

        return jsonify({
            "success": True,
            "total": total_students,
            "averages": {"marks": round(avg_marks, 1), "attendance": round(avg_attendance, 1)},
            "courses": {"labels": [c[0] for c in courses], "data": [c[1] for c in courses]},
            "top_performers": {"labels": [s.name for s in top_students], "data": [s.marks for s in top_students]},
            "insights": {
                "at_risk_count": at_risk_count,
                "top_student": top_students[0].name if top_students else "N/A",
                "avg_marks": f"{round(avg_marks, 1)}%",
                "recommendations": recommendations[:3] # Top 3 tips
            },
            "trends": {"labels": trend_labels, "data": trend_data}
        })
    except Exception as e:
        logger.error(f"Dashboard data error: {str(e)}")
        return jsonify({"success": False, "message": "Internal Analysis Error"}), 500

