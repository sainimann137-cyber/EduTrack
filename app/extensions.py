from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_socketio import SocketIO
from flask_mail import Mail

# Initialize all extensions globally
# async_mode='threading' avoids the deprecated Eventlet warning and port conflicts
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
socketio = SocketIO(async_mode='threading', cors_allowed_origins='*')
mail = Mail()

# Setup login configuration
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
