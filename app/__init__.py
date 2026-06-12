from flask import Flask
from config import Config
from app.extensions import db, login_manager, csrf, socketio, mail
import os
import logging

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    )

    # Ensure instance and upload folders exist
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, 'uploads'), exist_ok=True)

    # Bind Extensions
    # NOTE: Do NOT pass cors/async_mode here — already set in extensions.py
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    socketio.init_app(app)
    mail.init_app(app)

    # Register Blueprints
    from app.auth import auth_bp
    from app.admin import admin_bp
    from app.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Global Template Context
    @app.context_processor
    def inject_now():
        from datetime import datetime
        return {'now': datetime.utcnow()}

    # Create Database Tables & Seed Initial Data
    with app.app_context():
        db.create_all()
        seed_data()

    return app


def seed_data():
    """Create default user accounts if they don't already exist."""
    from app.models import User
    defaults = [
        ('admin',   'admin@edutrack.com',   'admin',   'college123'),
        ('teacher', 'teacher@edutrack.com', 'teacher', 'teacher123'),
        ('student', 'student@edutrack.com', 'student', 'student123'),
    ]
    for username, email, role, password in defaults:
        if not User.query.filter_by(username=username).first():
            user = User(username=username, email=email, role=role)
            user.set_password(password)
            db.session.add(user)
    db.session.commit()
