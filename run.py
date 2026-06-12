from app import create_app
from app.extensions import socketio

app = create_app()

if __name__ == '__main__':
    # allow_unsafe_werkzeug=True is needed when using the built-in server with SocketIO without eventlet/gevent
    socketio.run(app, host='127.0.0.1', port=5000, debug=True, use_reloader=False, allow_unsafe_werkzeug=True)
