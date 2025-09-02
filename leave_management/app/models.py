from . import db
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    email = db.Column(db.String(150), nullable=False, unique=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='Employee')  # 'Employee', 'Manager', 'Admin'
    password_hash = db.Column(db.String(256), nullable=False)
    department = db.Column(db.String(100), nullable=True)
    manager_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    subordinates = db.relationship('User', backref=db.backref('manager', remote_side=[id]))
    leave_requests = db.relationship('LeaveRequest', 
                                   foreign_keys='LeaveRequest.employee_id',
                                   backref='employee', lazy='dynamic')
    approved_requests = db.relationship('LeaveRequest', 
                                       foreign_keys='LeaveRequest.approved_by_id',
                                       backref='approved_by_user', lazy='dynamic')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def can_approve_leave(self, leave_request):
        """Check if user can approve a leave request"""
        if self.role == 'Admin':
            return True
        if self.role == 'Manager':
            return leave_request.employee.manager_id == self.id
        return False
    
    def __repr__(self):
        return f'<User {self.username}>'


class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    leave_type = db.Column(db.String(50), nullable=False)  # 'Annual', 'Sick', 'Personal', 'Emergency'
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # 'Pending', 'Approved', 'Rejected', 'Cancelled'
    applied_on = db.Column(db.DateTime, default=datetime.utcnow)
    approved_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    approved_on = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    is_emergency = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<LeaveRequest {self.id}: {self.employee.username} - {self.status}>'
    
    @property
    def can_be_cancelled(self):
        """Check if leave request can be cancelled"""
        return self.status in ['Pending', 'Approved'] and self.start_date > datetime.utcnow().date()
    
    @property
    def can_be_edited(self):
        """Check if leave request can be edited"""
        return self.status == 'Pending' and self.start_date > datetime.utcnow().date()


class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    related_leave_id = db.Column(db.Integer, db.ForeignKey('leave_request.id'), nullable=True)
    
    # Relationship
    related_leave = db.relationship('LeaveRequest', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.id}: {self.user.username} - {self.action}>'


class LeaveBalance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    leave_type = db.Column(db.String(50), nullable=False)
    total_days = db.Column(db.Integer, default=0)
    used_days = db.Column(db.Integer, default=0)
    year = db.Column(db.Integer, default=datetime.utcnow().year)
    
    # Relationship
    user = db.relationship('User', backref='leave_balances')
    
    @property
    def remaining_days(self):
        return self.total_days - self.used_days
    
    def __repr__(self):
        return f'<LeaveBalance {self.user.username}: {self.leave_type} - {self.remaining_days} days>'
