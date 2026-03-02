from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timezone

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='tenant') # 'admin' or 'tenant'

    requests = db.relationship('MaintenanceRequest', foreign_keys='MaintenanceRequest.user_id', backref='author', lazy=True)

    def __repr__(self):
        return f'<User {self.email}>'

class MaintenanceRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # Image Uploads and Admin Assignment
    image_filename = db.Column(db.String(255), nullable=True)
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Example: Electrical, Plumbing, Cleaning, Structural
    category = db.Column(db.String(50), nullable=False)
    
    # Priority: Low, Medium, High
    priority = db.Column(db.String(20), nullable=False, default='Low')
    
    # Status: Pending, In Progress, Completed
    status = db.Column(db.String(20), nullable=False, default='Pending')
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    comments = db.relationship('Comment', backref='request', lazy=True, cascade="all, delete-orphan")
    assigned_staff = db.relationship('User', foreign_keys=[assigned_to])

    def __repr__(self):
        return f'<MaintenanceRequest {self.title}>'

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('maintenance_request.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Author relationship
    author = db.relationship('User', foreign_keys=[user_id])

