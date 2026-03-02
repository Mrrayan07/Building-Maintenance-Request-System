from flask import Flask, render_template, redirect, url_for, flash, request, abort, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import os
import uuid

from config import Config
from models import db, User, MaintenanceRequest, Comment

app = Flask(__name__)
app.config.from_object(Config)

# File upload configuration
UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# --- Custom Decorators ---
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def tenant_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'tenant':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# --- Routes: Authentication ---
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('tenant_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first():
            flash('Email address already exists.', 'danger')
            return redirect(url_for('register'))
            
        new_user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role='tenant' # Registration is for tenants only
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! You can now login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# --- Seed Admin (Run Once or move to CLI) ---
@app.cli.command("seed-admin")
def seed_admin():
    if not User.query.filter_by(email='admin@example.com').first():
        admin = User(
            name='Admin User',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created (admin@example.com / admin123).")
    else:
        print("Admin already exists.")

# --- Routes: Admin ---
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    status_filter = request.args.get('status', 'All')
    priority_filter = request.args.get('priority', 'All')

    query = MaintenanceRequest.query

    if status_filter != 'All':
        query = query.filter_by(status=status_filter)
    if priority_filter != 'All':
        query = query.filter_by(priority=priority_filter)
    
    requests = query.order_by(MaintenanceRequest.created_at.desc()).all()

    # Statistics
    total_requests = MaintenanceRequest.query.count()
    pending_requests = MaintenanceRequest.query.filter_by(status='Pending').count()
    in_progress_requests = MaintenanceRequest.query.filter_by(status='In Progress').count()
    completed_requests = MaintenanceRequest.query.filter_by(status='Completed').count()

    return render_template(
        'admin_dashboard.html', 
        requests=requests,
        total=total_requests,
        pending=pending_requests,
        in_progress=in_progress_requests,
        completed=completed_requests,
        current_status=status_filter,
        current_priority=priority_filter
    )

@app.route('/admin/request/<int:id>/update', methods=['POST'])
@login_required
@admin_required
def admin_update_request(id):
    req = db.session.get(MaintenanceRequest, id)
    if not req:
        abort(404)
        
    new_status = request.form.get('status')
    if new_status in ['Pending', 'In Progress', 'Completed']:
        req.status = new_status
        db.session.commit()
        flash(f'Request #{req.id} status updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'danger')
        
    return redirect(url_for('request_details', id=req.id))

@app.route('/admin/request/<int:id>/assign', methods=['POST'])
@login_required
@admin_required
def admin_assign_request(id):
    req = db.session.get(MaintenanceRequest, id)
    if not req:
        abort(404)
        
    assigned_to = request.form.get('assigned_to')
    if assigned_to:
        req.assigned_to = int(assigned_to)
        db.session.commit()
        assigned_user = db.session.get(User, int(assigned_to))
        flash(f'Request #{req.id} assigned to {assigned_user.name}.', 'success')
    else:
        # Unassign
        req.assigned_to = None
        db.session.commit()
        flash(f'Request #{req.id} unassigned.', 'info')
        
    return redirect(url_for('request_details', id=req.id))

@app.route('/request/<int:id>', methods=['GET', 'POST'])
@login_required
def request_details(id):
    req = db.session.get(MaintenanceRequest, id)
    if not req:
        abort(404)
        
    # Security check
    if current_user.role == 'tenant' and req.user_id != current_user.id:
        abort(403)
        
    if request.method == 'POST':
        content = request.form.get('content')
        if content:
            new_comment = Comment(
                request_id=req.id,
                user_id=current_user.id,
                content=content
            )
            db.session.add(new_comment)
            db.session.commit()
            flash('Comment added.', 'success')
            return redirect(url_for('request_details', id=req.id))
            
    # Get staff list for assignment (all users for simplicity, or we can filter by admin/staff if we had a dedicated staff role)
    staff_members = User.query.filter_by(role='admin').all()
        
    return render_template('request_details.html', req=req, comments=req.comments, staff_members=staff_members)

# --- Routes: Tenant ---
@app.route('/tenant/dashboard')
@login_required
@tenant_required
def tenant_dashboard():
    requests = MaintenanceRequest.query.filter_by(user_id=current_user.id).order_by(MaintenanceRequest.created_at.desc()).all()
    return render_template('tenant_dashboard.html', requests=requests)

@app.route('/tenant/request/create', methods=['GET', 'POST'])
@login_required
@tenant_required
def create_request():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        priority = request.form.get('priority')
        
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                # Generate unique filename to prevent clashes
                ext = file.filename.rsplit('.', 1)[1].lower()
                unique_filename = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                image_filename = unique_filename
        
        new_req = MaintenanceRequest(
            user_id=current_user.id,
            title=title,
            description=description,
            category=category,
            priority=priority,
            status='Pending',
            image_filename=image_filename
        )
        db.session.add(new_req)
        db.session.commit()
        
        flash('Maintenance request submitted successfully.', 'success')
        return redirect(url_for('tenant_dashboard'))
        
    return render_template('create_request.html')

@app.route('/tenant/request/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@tenant_required
def edit_request(id):
    req = db.session.get(MaintenanceRequest, id)
    if not req or req.user_id != current_user.id:
        abort(404)
        
    if req.status != 'Pending':
        flash('You can only edit pending requests.', 'warning')
        return redirect(url_for('tenant_dashboard'))
        
    if request.method == 'POST':
        req.title = request.form.get('title')
        req.description = request.form.get('description')
        req.category = request.form.get('category')
        req.priority = request.form.get('priority')
        
        db.session.commit()
        flash('Maintenance request updated successfully.', 'success')
        return redirect(url_for('tenant_dashboard'))
        
    return render_template('create_request.html', req=req, is_edit=True)

@app.route('/uploads/<name>')
def download_file(name):
    return send_from_directory(app.config["UPLOAD_FOLDER"], name)

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=3000)
