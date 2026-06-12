from flask import jsonify, request
from app.api import api_bp
from app.models import Student, ActivityLog
from app.extensions import db, socketio
from flask_login import current_user, login_required
import logging

logger = logging.getLogger(__name__)

def log_api_activity(action):
    if current_user.is_authenticated:
        try:
            log = ActivityLog(user_id=current_user.id, action=action)
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            logger.error(f"API Log failure: {str(e)}")

@api_bp.route('/students', methods=['GET'])
@login_required
def get_students():
    try:
        query = request.args.get('q', '')
        course_filter = request.args.get('course', '')
        
        students_query = Student.query
        if query:
            students_query = students_query.filter(
                (Student.name.ilike(f'%{query}%')) | 
                (Student.roll_no.ilike(f'%{query}%'))
            )
        if course_filter:
            students_query = students_query.filter_by(course=course_filter)
            
        students = students_query.order_by(db.cast(Student.roll_no, db.Integer).asc()).all()
        
        data = [{
            "id": s.id,
            "name": s.name,
            "roll_no": s.roll_no,
            "course": s.course,
            "email": s.email or "N/A",
            "marks": s.marks or 0.0,
            "attendance_pct": s.attendance_pct or 0.0
        } for s in students]
            
        return jsonify({"success": True, "data": data})
    except Exception as e:
        logger.error(f"Error fetching students: {str(e)}")
        return jsonify({"success": False, "message": "Internal server error"}), 500

@api_bp.route('/students/<int:id>', methods=['DELETE'])
@login_required
def delete_student(id):
    if current_user.role != 'admin':
        return jsonify({"success": False, "message": "Unauthorized access denied."}), 403
        
    try:
        student = Student.query.get_or_404(id)
        name = student.name
        db.session.delete(student)
        db.session.commit()
        
        log_api_activity(f"Deleted student: {name}")
        socketio.emit('dashboard_update')
        return jsonify({"success": True, "message": f"Student {name} deleted successfully."})
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting student {id}: {str(e)}")
        return jsonify({"success": False, "message": "Failed to delete student."}), 500

@api_bp.route('/chatbot', methods=['POST'])
@login_required
def chatbot():
    try:
        data = request.json or {}
        message = data.get('message', '').lower()
        
        if 'top' in message or 'best' in message:
            top = Student.query.order_by(Student.marks.desc()).first()
            reply = f"The top performing student is {top.name} with {top.marks}% marks." if top else "No student data available."
        elif 'risk' in message or 'fail' in message:
            risky = Student.query.filter((Student.marks < 40) | (Student.attendance_pct < 75)).count()
            reply = f"There are currently {risky} students at risk due to low marks or attendance."
        elif 'total' in message or 'how many' in message:
            total = Student.query.count()
            reply = f"There are a total of {total} students enrolled in the system."
        else:
            reply = "I am EduBot! You can ask me about 'top students', 'students at risk', or 'total enrollments'."
            
        return jsonify({"success": True, "reply": reply})
    except Exception as e:
        logger.error(f"Chatbot error: {str(e)}")
        return jsonify({"success": False, "reply": "I am experiencing some technical issues. Please try again later."})
