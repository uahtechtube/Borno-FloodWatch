from flask import Blueprint, jsonify, request, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

from db import get_db

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()
    role = data.get('role', 'agent').strip().lower()
    organization = data.get('organization', 'Borno State Command').strip()

    if not full_name or not email or not password:
        return jsonify({'status': 'error', 'message': 'Full name, email, and password are required.'}), 400

    if len(password) < 6:
        return jsonify({'status': 'error', 'message': 'Password must be at least 6 characters long.'}), 400

    if role not in ['agent', 'leader', 'analyst']:
        role = 'agent'

    password_hash = generate_password_hash(password)

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (full_name, email, password_hash, role, organization) VALUES (?, ?, ?, ?, ?)",
            (full_name, email, password_hash, role, organization)
        )
        conn.commit()
        user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({'status': 'error', 'message': 'An account with this email address already exists.'}), 409

    # Set session data
    session['user_id'] = user_id
    session['user_email'] = email
    session['full_name'] = full_name
    session['user_role'] = role
    session['organization'] = organization

    return jsonify({
        'status': 'success',
        'message': 'Account registered successfully.',
        'user': {
            'id': user_id,
            'full_name': full_name,
            'email': email,
            'role': role,
            'organization': organization
        }
    })

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()

    if not email or not password:
        return jsonify({'status': 'error', 'message': 'Email and password are required.'}), 400

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'status': 'error', 'message': 'Invalid email or password.'}), 401

    # Establish Flask session
    session['user_id'] = user['id']
    session['user_email'] = user['email']
    session['full_name'] = user['full_name']
    session['user_role'] = user['role']
    session['organization'] = user['organization']

    return jsonify({
        'status': 'success',
        'message': 'Logged in successfully.',
        'user': {
            'id': user['id'],
            'full_name': user['full_name'],
            'email': user['email'],
            'role': user['role'],
            'organization': user['organization']
        }
    })

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'status': 'success', 'message': 'Logged out successfully.'})

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    if 'user_id' not in session:
        return jsonify({'status': 'anonymous', 'user': None})

    return jsonify({
        'status': 'authenticated',
        'user': {
            'id': session.get('user_id'),
            'full_name': session.get('full_name'),
            'email': session.get('user_email'),
            'role': session.get('user_role'),
            'organization': session.get('organization')
        }
    })
