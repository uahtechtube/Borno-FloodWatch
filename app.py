import os
from flask import Flask, send_from_directory, render_template
from flask_cors import CORS

from config import Config
from db import close_db, init_db
from routes.api import api_bp
from routes.auth import auth_bp

def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='')
    app.config.from_object(Config)

    CORS(app, supports_credentials=True)
    app.teardown_appcontext(close_db)

    # Register blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)

    # Ensure database exists
    if not os.path.exists(Config.DATABASE_PATH):
        print("Database not found. Initializing schema...")
        init_db()

    @app.route('/')
    def index():
        return app.send_static_file('index.html')

    @app.errorhandler(404)
    def not_found(e):
        return app.send_static_file('index.html')

    return app

if __name__ == '__main__':
    app = create_app()
    print("Starting Borno State Regional Flood Forecasting Dashboard Server on http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=Config.DEBUG)
