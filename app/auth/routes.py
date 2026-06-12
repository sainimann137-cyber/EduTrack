from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, current_user, login_required
from app.auth import auth_bp
from app.models import User
from app.extensions import db
import logging

# Setup logger for auth module
logger = logging.getLogger(__name__)

@auth_bp.route('/', methods=['GET'])
def index():
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role in ['admin', 'teacher']:
            return redirect(url_for('admin.index'))
        return redirect(url_for('auth.student_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                flash('Login successful!', 'success')
                logger.info(f"User {username} logged in successfully.")
                
                if user.role in ['admin', 'teacher']:
                    return redirect(url_for('admin.index'))
                return redirect(url_for('auth.student_dashboard'))
            else:
                flash('Invalid username or password', 'danger')
                logger.warning(f"Failed login attempt for username: {username}")
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            flash("An internal error occurred. Please try again.", "danger")
            
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    username = current_user.username
    logout_user()
    session.clear()
    flash("Logged out successfully", "success")
    logger.info(f"User {username} logged out.")
    return redirect(url_for('auth.login'))

@auth_bp.route('/student_dashboard')
@login_required
def student_dashboard():
    # Placeholder for student dashboard
    return render_template('student_dashboard.html')
