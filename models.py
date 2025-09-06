from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Role(db.Model):
    __tablename__ = 'role'
    role_id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(45), nullable=False, unique=True)

    def __repr__(self):
        return f'<Role {self.role}>'

class Title(db.Model):
    __tablename__ = 'title'
    title_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(45), nullable=False, unique=True)

    def __repr__(self):
        return f'<Title {self.title}>'

class Department(db.Model):
    __tablename__ = 'department'
    department_id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(45), nullable=False, unique=True)

    def __repr__(self):
        return f'<Department {self.department}>'

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    password = db.Column(db.String(255), nullable=False) # Always hash passwords! Using 255 for hashed pw.
    email = db.Column(db.String(100), nullable=False, unique=True)
    
    # Foreign Keys
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), nullable=False)
    title_id = db.Column(db.Integer, db.ForeignKey('title.title_id'), nullable=True) # Optional
    department_id = db.Column(db.Integer, db.ForeignKey('department.department_id'), nullable=True) # Optional
    
    fullName = db.Column(db.String(100), nullable=False)
    nameWithInitials = db.Column(db.String(100), nullable=False)
    registrationNo = db.Column(db.String(45), nullable=False, unique=True)
    telNo = db.Column(db.String(10), nullable=False)
    whatsappNo = db.Column(db.String(10), nullable=True) # Optional
    purposeOfAccess = db.Column(db.Text, nullable=True)   # Optional
    
    # Status fields (Using Integer for status is common: 0=Inactive, 1=Active, 2=Suspended)
    userStatus = db.Column(db.Integer, default=0) # 0:Pending, 1:Active, 2:Suspended
    accessStatus = db.Column(db.String(45), default='Pending') # e.g., 'Pending', 'Approved', 'Rejected'
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships - This allows you to easily access related objects
    role = db.relationship('Role', backref='users')
    title = db.relationship('Title', backref='users')
    department = db.relationship('Department', backref='users')
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the provided password matches the hashed password"""
        return check_password_hash(self.password, password)
    
    def to_dict(self):
        """Convert user object to dictionary for JSON serialization"""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'fullName': self.fullName,
            'nameWithInitials': self.nameWithInitials,
            'registrationNo': self.registrationNo,
            'telNo': self.telNo,
            'whatsappNo': self.whatsappNo,
            'role': self.role.role if self.role else None,
            'role_id': self.role_id,
            'title': self.title.title if self.title else None,
            'department': self.department.department if self.department else None,
            'userStatus': self.userStatus,
            'accessStatus': self.accessStatus,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }