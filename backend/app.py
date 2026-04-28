"""BookPlay — Flask application factory and configuration."""

import os
import sys
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_login import LoginManager
from dotenv import load_dotenv

# Load environment variables with override=True so terminal caches don't ignore our new keys
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path, override=True)

from models import db, User
from auth import auth_bp
from api import api_bp


def create_app():
    app = Flask(__name__,
                static_folder=None)  # We'll serve static files manually

    # ─── Configuration ────────────────────────────────────────────
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'bookplay-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(base_dir, 'bookplay.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10 MB upload limit

    # File paths
    app.config['UPLOAD_FOLDER'] = os.path.join(base_dir, 'uploads')
    app.config['AUDIO_FOLDER'] = os.path.join(base_dir, 'audio')

    # Create directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['AUDIO_FOLDER'], exist_ok=True)

    # ─── Extensions ───────────────────────────────────────────────
    CORS(app, supports_credentials=True, origins=['http://localhost:5173', 'http://127.0.0.1:5173'])

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        from flask import jsonify
        return jsonify({'error': 'Authentication required'}), 401

    # ─── Blueprints ───────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    # ─── Serve audio files ────────────────────────────────────────
    @app.route('/api/audio/<path:filename>')
    def serve_audio(filename):
        return send_from_directory(app.config['AUDIO_FOLDER'], filename)

    # ─── Create database tables ───────────────────────────────────
    with app.app_context():
        db.create_all()
        print("Database initialized successfully.")

        # Backfill audio durations for existing scenes
        from api import backfill_durations
        backfill_durations(app)

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    print(f"\n  BookPlay Backend running on http://localhost:{port}")
    print(f"  ElevenLabs API key: {'configured' if os.environ.get('ELEVENLABS_API_KEY') else 'NOT SET'}\n")
    app.run(debug=True, port=port, threaded=True)
