from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
import bcrypt
from models import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    # Validation
    if not username or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400

    if len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    if '@' not in email or '.' not in email:
        return jsonify({'error': 'Invalid email address'}), 400

    # Check existing user
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already taken'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    # Create user
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    db.session.commit()

    login_user(user)
    return jsonify({'message': 'Account created successfully', 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'error': 'Invalid email or password'}), 401

    login_user(user)
    return jsonify({'message': 'Login successful', 'user': user.to_dict()})


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'})


@auth_bp.route('/me', methods=['GET'])
def me():
    if current_user.is_authenticated:
        return jsonify({'user': current_user.to_dict()})
    return jsonify({'user': None}), 401


@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """Update username and/or email."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()

    if username:
        if len(username) < 3:
            return jsonify({'error': 'Username must be at least 3 characters'}), 400
        existing = User.query.filter(User.username == username, User.id != current_user.id).first()
        if existing:
            return jsonify({'error': 'Username already taken'}), 409
        current_user.username = username

    if email:
        if '@' not in email or '.' not in email:
            return jsonify({'error': 'Invalid email address'}), 400
        existing = User.query.filter(User.email == email, User.id != current_user.id).first()
        if existing:
            return jsonify({'error': 'Email already registered'}), 409
        current_user.email = email

    db.session.commit()
    return jsonify({'message': 'Profile updated successfully', 'user': current_user.to_dict()})


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    """Change password (requires current password)."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')

    if not current_password or not new_password:
        return jsonify({'error': 'Current and new password are required'}), 400

    if len(new_password) < 6:
        return jsonify({'error': 'New password must be at least 6 characters'}), 400

    if not bcrypt.checkpw(current_password.encode('utf-8'), current_user.password_hash.encode('utf-8')):
        return jsonify({'error': 'Current password is incorrect'}), 401

    current_user.password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db.session.commit()
    return jsonify({'message': 'Password changed successfully'})


@auth_bp.route('/account', methods=['DELETE'])
@login_required
def delete_account():
    """Delete user account and all associated data."""
    import os
    import shutil
    from models import Book

    # Delete all audio files for user's books
    books = Book.query.filter_by(user_id=current_user.id).all()
    for book in books:
        audio_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio', str(book.id))
        if os.path.exists(audio_dir):
            shutil.rmtree(audio_dir)

    # Delete user (cascades to books, scenes, characters)
    user = current_user
    logout_user()
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'Account deleted successfully'})
