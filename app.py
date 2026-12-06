import os
import uuid
import logging
import datetime
import random
import string
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort, jsonify, send_from_directory
from flask_cors import CORS
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from config import Config
from database import ensure_db_initialized, get_db_engine, query_db, modify_db

app = Flask(__name__)
app.config.from_object(Config)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

csrf = CSRFProtect(app)
if Config.CORS_ORIGINS:
    CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)

logger = logging.getLogger(__name__)


def _bootstrap_database():
    try:
        ensure_db_initialized()
    except Exception as exc:
        logger.warning("Database initialization deferred: %s", exc)


_bootstrap_database()


@app.before_request
def before_request_setup():
    session.permanent = True
    if request.endpoint not in ('static', 'uploaded_file', 'health'):
        _bootstrap_database()


os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

CATEGORIES = [
    'Road Damage',
    'Garbage Management',
    'Drainage Problems',
    'Streetlight Problems',
    'Water Supply Problems',
    'Public Cleanliness',
    'Public Infrastructure',
    'Other Public Problems'
]

STATUSES = [
    'Submitted',
    'Verified',
    'In Progress',
    'Resolved',
    'Rejected'
]

PRIORITIES = [
    'Low',
    'Medium',
    'High',
    'Urgent'
]

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def generate_complaint_id():
    now_str = datetime.datetime.now().strftime('%Y%m%d')
    while True:
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        cid = f"CC-{now_str}-{suffix}"
        existing = query_db("SELECT id FROM complaints WHERE complaint_id = %s", (cid,), one=True)
        if not existing:
            return cid

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def citizen_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in as a citizen to access this page.', 'warning')
            return redirect(url_for('login'))
        if session.get('user_role') != 'citizen':
            flash('Access restricted to citizens.', 'danger')
            return redirect(url_for('admin_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Administrator login required.', 'warning')
            return redirect(url_for('admin_login'))
        if session.get('user_role') != 'admin':
            flash('Access restricted to administrators.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_globals():
    return {
        'CATEGORIES': CATEGORIES,
        'STATUSES': STATUSES,
        'PRIORITIES': PRIORITIES,
        'current_year': datetime.datetime.now().year
    }

@app.route('/health')
def health():
    try:
        ensure_db_initialized()
        query_db("SELECT 1 AS ok", one=True)
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'engine': get_db_engine()
        }), 200
    except Exception as exc:
        logger.exception("Health check failed")
        return jsonify({
            'status': 'unhealthy',
            'database': 'disconnected',
            'engine': get_db_engine(),
            'error': str(exc)
        }), 503


@app.route('/static/uploads/<path:filename>')
def uploaded_file(filename):
    safe_name = secure_filename(os.path.basename(filename))
    if not safe_name or safe_name != filename:
        abort(404)
    return send_from_directory(app.config['UPLOAD_FOLDER'], safe_name)


@app.route('/')
def index():
    try:
        complaint_counts = query_db(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END), 0) AS resolved,
                COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress
            FROM complaints
            """,
            one=True,
        ) or {}
        citizen_counts = query_db(
            "SELECT COUNT(*) AS count FROM users WHERE role = 'citizen'",
            one=True,
        ) or {}
        stats = {
            'total': int(complaint_counts.get('total') or 0),
            'resolved': int(complaint_counts.get('resolved') or 0),
            'in_progress': int(complaint_counts.get('in_progress') or 0),
            'citizens': int(citizen_counts.get('count') or 0),
        }
        recent_complaints = query_db(
            "SELECT complaint_id, title, category, location, status, created_at FROM complaints ORDER BY created_at DESC LIMIT 6"
        )
    except Exception:
        stats = {'total': 0, 'resolved': 0, 'in_progress': 0, 'citizens': 0}
        recent_complaints = []
    return render_template('index.html', stats=stats, recent_complaints=recent_complaints)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        if session.get('user_role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not email or not phone or not password or not confirm_password:
            flash('All fields are required.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        try:
            existing_user = query_db("SELECT id FROM users WHERE email = %s", (email,), one=True)
            if existing_user:
                flash('An account with this email already exists.', 'danger')
                return render_template('register.html', name=name, email=email, phone=phone)

            hashed_pw = generate_password_hash(password)
            modify_db(
                "INSERT INTO users (name, email, phone, password, role) VALUES (%s, %s, %s, %s, 'citizen')",
                (name, email, phone, hashed_pw)
            )
            flash('Registration successful. You can now log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'An error occurred during registration: {str(e)}', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('user_role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html', email=email)

        try:
            user = query_db("SELECT * FROM users WHERE email = %s AND role = 'citizen'", (email,), one=True)
            if user and check_password_hash(user['password'], password):
                session.clear()
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                session['user_role'] = user['role']
                flash(f'Welcome back, {user["name"]}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid citizen credentials or account not found.', 'danger')
        except Exception as e:
            flash(f'Database error: {str(e)}', 'danger')

    return render_template('login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if 'user_id' in session:
        if session.get('user_role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('admin_login.html', email=email)

        try:
            admin = query_db("SELECT * FROM users WHERE email = %s AND role = 'admin'", (email,), one=True)
            if admin and check_password_hash(admin['password'], password):
                session.clear()
                session['user_id'] = admin['id']
                session['user_name'] = admin['name']
                session['user_email'] = admin['email']
                session['user_role'] = admin['role']
                flash(f'Administrator authenticated. Welcome, {admin["name"]}!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid administrator credentials or unauthorized account.', 'danger')
        except Exception as e:
            flash(f'Database error: {str(e)}', 'danger')

    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out securely.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@citizen_required
def dashboard():
    user_id = session['user_id']
    try:
        counts = query_db(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status = 'Submitted' THEN 1 ELSE 0 END), 0) AS submitted,
                COALESCE(SUM(CASE WHEN status = 'Verified' THEN 1 ELSE 0 END), 0) AS verified,
                COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress,
                COALESCE(SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END), 0) AS resolved,
                COALESCE(SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END), 0) AS rejected
            FROM complaints
            WHERE user_id = %s
            """,
            (user_id,),
            one=True,
        ) or {}
        stats = {
            'total': int(counts.get('total') or 0),
            'submitted': int(counts.get('submitted') or 0),
            'verified': int(counts.get('verified') or 0),
            'in_progress': int(counts.get('in_progress') or 0),
            'resolved': int(counts.get('resolved') or 0),
            'rejected': int(counts.get('rejected') or 0),
        }
        recent_complaints = query_db(
            "SELECT * FROM complaints WHERE user_id = %s ORDER BY created_at DESC LIMIT 5",
            (user_id,)
        )
    except Exception as e:
        flash(f'Error fetching dashboard statistics: {str(e)}', 'danger')
        stats = {'total': 0, 'submitted': 0, 'verified': 0, 'in_progress': 0, 'resolved': 0, 'rejected': 0}
        recent_complaints = []

    return render_template('citizen_dashboard.html', stats=stats, recent_complaints=recent_complaints)

@app.route('/complaints/new', methods=['GET', 'POST'])
@citizen_required
def submit_complaint():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        location = request.form.get('location', '').strip()

        if not title or not category or not description or not location:
            flash('Please fill in all required fields.', 'danger')
            return render_template('submit_complaint.html', title=title, category=category, description=description, location=location)

        if category not in CATEGORIES:
            flash('Please select a valid problem category.', 'danger')
            return render_template('submit_complaint.html', title=title, category=category, description=description, location=location)

        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                if allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    unique_code = uuid.uuid4().hex[:10]
                    safe_name = f"{unique_code}_{int(datetime.datetime.now().timestamp())}.{ext}"
                    file.save(os.path.join(Config.UPLOAD_FOLDER, safe_name))
                    image_filename = safe_name
                else:
                    flash('Invalid image format. Allowed formats: JPG, JPEG, PNG.', 'danger')
                    return render_template('submit_complaint.html', title=title, category=category, description=description, location=location)

        try:
            complaint_id = generate_complaint_id()
            user_id = session['user_id']
            modify_db(
                "INSERT INTO complaints (complaint_id, user_id, title, description, category, location, image, priority, status) VALUES (%s, %s, %s, %s, %s, %s, %s, 'Medium', 'Submitted')",
                (complaint_id, user_id, title, description, category, location, image_filename)
            )
            modify_db(
                "INSERT INTO complaint_history (complaint_id, updated_by, old_status, new_status, remarks) VALUES (%s, %s, %s, %s, %s)",
                (complaint_id, user_id, 'None', 'Submitted', 'Complaint submitted by citizen.')
            )
            flash(f'Complaint {complaint_id} submitted successfully.', 'success')
            return redirect(url_for('complaint_details', complaint_id=complaint_id))
        except Exception as e:
            flash(f'Failed to submit complaint: {str(e)}', 'danger')
            return render_template('submit_complaint.html', title=title, category=category, description=description, location=location)

    return render_template('submit_complaint.html')

@app.route('/my-complaints')
@citizen_required
def my_complaints():
    user_id = session['user_id']
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    category_filter = request.args.get('category', '').strip()

    query = "SELECT * FROM complaints WHERE user_id = %s"
    params = [user_id]

    if search:
        query += " AND (LOWER(complaint_id) LIKE LOWER(%s) OR LOWER(title) LIKE LOWER(%s) OR LOWER(location) LIKE LOWER(%s))"
        like_str = f"%{search}%"
        params.extend([like_str, like_str, like_str])

    if status_filter and status_filter in STATUSES:
        query += " AND status = %s"
        params.append(status_filter)

    if category_filter and category_filter in CATEGORIES:
        query += " AND category = %s"
        params.append(category_filter)

    query += " ORDER BY created_at DESC"

    try:
        complaints = query_db(query, tuple(params))
    except Exception as e:
        flash(f'Error fetching complaints: {str(e)}', 'danger')
        complaints = []

    return render_template('my_complaints.html', complaints=complaints, search=search, status_filter=status_filter, category_filter=category_filter)

@app.route('/complaints/<complaint_id>')
@login_required
def complaint_details(complaint_id):
    try:
        complaint = query_db("SELECT c.*, u.name AS citizen_name, u.email AS citizen_email, u.phone AS citizen_phone FROM complaints c JOIN users u ON c.user_id = u.id WHERE c.complaint_id = %s", (complaint_id,), one=True)
        if not complaint:
            abort(404)

        if session.get('user_role') == 'citizen' and complaint['user_id'] != session['user_id']:
            abort(403)

        history = query_db(
            "SELECT h.*, u.name AS updater_name, u.role AS updater_role FROM complaint_history h JOIN users u ON h.updated_by = u.id WHERE h.complaint_id = %s ORDER BY h.created_at ASC",
            (complaint_id,)
        )
    except HTTPException:
        raise
    except Exception as e:
        flash(f'Database error: {str(e)}', 'danger')
        abort(500)

    return render_template('complaint_details.html', complaint=complaint, history=history)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session['user_id']
    try:
        user = query_db("SELECT id, name, email, phone, role, created_at FROM users WHERE id = %s", (user_id,), one=True)
        if not user:
            abort(404)

        if request.method == 'POST':
            action = request.form.get('action')
            if action == 'update_info':
                name = request.form.get('name', '').strip()
                phone = request.form.get('phone', '').strip()
                if not name or not phone:
                    flash('Name and phone number cannot be empty.', 'danger')
                else:
                    modify_db("UPDATE users SET name = %s, phone = %s WHERE id = %s", (name, phone, user_id))
                    session['user_name'] = name
                    flash('Profile information updated successfully.', 'success')
                    return redirect(url_for('profile'))

            elif action == 'change_password':
                current_password = request.form.get('current_password', '')
                new_password = request.form.get('new_password', '')
                confirm_password = request.form.get('confirm_password', '')

                user_full = query_db("SELECT password FROM users WHERE id = %s", (user_id,), one=True)
                if not check_password_hash(user_full['password'], current_password):
                    flash('Current password is incorrect.', 'danger')
                elif len(new_password) < 6:
                    flash('New password must be at least 6 characters long.', 'danger')
                elif new_password != confirm_password:
                    flash('New passwords do not match.', 'danger')
                else:
                    hashed_pw = generate_password_hash(new_password)
                    modify_db("UPDATE users SET password = %s WHERE id = %s", (hashed_pw, user_id))
                    flash('Password changed successfully.', 'success')
                    return redirect(url_for('profile'))
    except HTTPException:
        raise
    except Exception as e:
        flash(f'Error accessing profile: {str(e)}', 'danger')

    return render_template('profile.html', user=user)

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    try:
        counts = query_db(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status = 'Submitted' THEN 1 ELSE 0 END), 0) AS submitted,
                COALESCE(SUM(CASE WHEN status = 'Verified' THEN 1 ELSE 0 END), 0) AS verified,
                COALESCE(SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END), 0) AS in_progress,
                COALESCE(SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END), 0) AS resolved,
                COALESCE(SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END), 0) AS rejected
            FROM complaints
            """,
            one=True,
        ) or {}
        citizen_counts = query_db(
            "SELECT COUNT(*) AS count FROM users WHERE role = 'citizen'",
            one=True,
        ) or {}
        stats = {
            'total': int(counts.get('total') or 0),
            'submitted': int(counts.get('submitted') or 0),
            'verified': int(counts.get('verified') or 0),
            'in_progress': int(counts.get('in_progress') or 0),
            'resolved': int(counts.get('resolved') or 0),
            'rejected': int(counts.get('rejected') or 0),
            'citizens': int(citizen_counts.get('count') or 0),
        }
        category_stats = query_db(
            "SELECT category, COUNT(*) as count FROM complaints GROUP BY category ORDER BY count DESC"
        )
        recent_complaints = query_db(
            "SELECT c.*, u.name as citizen_name FROM complaints c JOIN users u ON c.user_id = u.id ORDER BY c.created_at DESC LIMIT 6"
        )
    except Exception as e:
        flash(f'Error fetching admin statistics: {str(e)}', 'danger')
        stats = {'total': 0, 'submitted': 0, 'verified': 0, 'in_progress': 0, 'resolved': 0, 'rejected': 0, 'citizens': 0}
        category_stats = []
        recent_complaints = []

    return render_template('admin_dashboard.html', stats=stats, category_stats=category_stats, recent_complaints=recent_complaints)

@app.route('/admin/complaints')
@admin_required
def manage_complaints():
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    category_filter = request.args.get('category', '').strip()
    priority_filter = request.args.get('priority', '').strip()
    date_filter = request.args.get('date', '').strip()

    query = "SELECT c.*, u.name as citizen_name, u.phone as citizen_phone FROM complaints c JOIN users u ON c.user_id = u.id WHERE 1=1"
    params = []

    if search:
        query += " AND (LOWER(c.complaint_id) LIKE LOWER(%s) OR LOWER(c.title) LIKE LOWER(%s) OR LOWER(c.location) LIKE LOWER(%s) OR LOWER(u.name) LIKE LOWER(%s))"
        like_str = f"%{search}%"
        params.extend([like_str, like_str, like_str, like_str])

    if status_filter and status_filter in STATUSES:
        query += " AND c.status = %s"
        params.append(status_filter)

    if category_filter and category_filter in CATEGORIES:
        query += " AND c.category = %s"
        params.append(category_filter)

    if priority_filter and priority_filter in PRIORITIES:
        query += " AND c.priority = %s"
        params.append(priority_filter)

    if date_filter:
        query += " AND DATE(c.created_at) = CAST(%s AS DATE)"
        params.append(date_filter)

    query += " ORDER BY c.created_at DESC"

    try:
        complaints = query_db(query, tuple(params))
    except Exception as e:
        flash(f'Error fetching complaints: {str(e)}', 'danger')
        complaints = []

    return render_template('manage_complaints.html', complaints=complaints, search=search, status_filter=status_filter, category_filter=category_filter, priority_filter=priority_filter, date_filter=date_filter)

@app.route('/admin/complaints/<complaint_id>/update', methods=['POST'])
@admin_required
def update_complaint_status(complaint_id):
    new_status = request.form.get('status', '').strip()
    new_priority = request.form.get('priority', '').strip()
    remarks = request.form.get('remarks', '').strip()

    if new_status not in STATUSES:
        flash('Invalid status selected.', 'danger')
        return redirect(url_for('complaint_details', complaint_id=complaint_id))

    if new_priority not in PRIORITIES:
        flash('Invalid priority selected.', 'danger')
        return redirect(url_for('complaint_details', complaint_id=complaint_id))

    if not remarks:
        flash('Administrator remarks are required when updating status.', 'danger')
        return redirect(url_for('complaint_details', complaint_id=complaint_id))

    try:
        complaint = query_db("SELECT status, priority FROM complaints WHERE complaint_id = %s", (complaint_id,), one=True)
        if not complaint:
            abort(404)

        old_status = complaint['status']
        modify_db(
            "UPDATE complaints SET status = %s, priority = %s, updated_at = CURRENT_TIMESTAMP WHERE complaint_id = %s",
            (new_status, new_priority, complaint_id)
        )
        modify_db(
            "INSERT INTO complaint_history (complaint_id, updated_by, old_status, new_status, remarks) VALUES (%s, %s, %s, %s, %s)",
            (complaint_id, session['user_id'], old_status, new_status, remarks)
        )
        flash(f'Complaint {complaint_id} updated successfully to status "{new_status}".', 'success')
    except HTTPException:
        raise
    except Exception as e:
        flash(f'Failed to update complaint: {str(e)}', 'danger')

    return redirect(url_for('complaint_details', complaint_id=complaint_id))

@app.route('/admin/citizens')
@admin_required
def admin_citizens():
    search = request.args.get('search', '').strip()
    query = """
        SELECT u.id, u.name, u.email, u.phone, u.created_at,
               COUNT(c.id) AS total_complaints,
               COALESCE(SUM(CASE WHEN c.status = 'Resolved' THEN 1 ELSE 0 END), 0) AS resolved_complaints
        FROM users u
        LEFT JOIN complaints c ON u.id = c.user_id
        WHERE u.role = 'citizen'
    """
    params = []
    if search:
        query += " AND (LOWER(u.name) LIKE LOWER(%s) OR LOWER(u.email) LIKE LOWER(%s) OR LOWER(u.phone) LIKE LOWER(%s))"
        like_str = f"%{search}%"
        params.extend([like_str, like_str, like_str])

    query += " GROUP BY u.id, u.name, u.email, u.phone, u.created_at ORDER BY u.created_at DESC"

    try:
        citizens = query_db(query, tuple(params))
    except Exception as e:
        flash(f'Error fetching citizens: {str(e)}', 'danger')
        citizens = []

    return render_template('users.html', citizens=citizens, search=search)

@app.errorhandler(CSRFError)
def handle_csrf_error(e):
    flash('Your form session expired or could not be verified. Please try again.', 'danger')
    return redirect(request.referrer or url_for('index'))

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    app.run(host='0.0.0.0', port=port, debug=debug)
