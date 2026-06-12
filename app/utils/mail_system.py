from flask_mail import Message
from flask import current_app
import threading

def send_async_email(app, msg):
    with app.app_context():
        try:
            from app.extensions import mail
            mail.send(msg)
        except Exception as e:
            print(f"Failed to send email: {e}")

def send_attendance_warning(student_email, student_name, attendance_pct):
    """Sends a warning email to the student if attendance is low."""
    if not student_email:
        return
        
    from app.extensions import mail
    app = current_app._get_current_object()
    
    msg = Message(
        "EduTrack: Attendance Warning Alert",
        sender=app.config.get('MAIL_USERNAME'),
        recipients=[student_email]
    )
    
    msg.body = f"""
    Dear {student_name},
    
    Your current attendance in EduTrack is {attendance_pct:.1f}%, which has fallen below the required threshold of 75%.
    
    Please ensure you attend the upcoming classes to avoid academic penalties.
    
    This is an automated system alert.
    
    Regards,
    EduTrack Academic Team
    """
    
    # Send asynchronously to avoid blocking the main thread
    thread = threading.Thread(target=send_async_email, args=(app, msg))
    thread.start()
