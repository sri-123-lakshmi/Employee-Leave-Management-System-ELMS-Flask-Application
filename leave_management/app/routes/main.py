from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func, and_, or_
from datetime import datetime, date, timedelta
from ..models import User, LeaveRequest, AuditLog, LeaveBalance
from .. import db

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@bp.route('/dashboard')
@login_required
def dashboard():
    # Get current date for template
    current_date = datetime.now().strftime('%B %d, %Y')
    
    # Get user-specific statistics
    stats = {}
    
    if current_user.role == 'Admin':
        # Admin dashboard statistics
        stats = {
            'total_employees': User.query.filter_by(role='Employee').count(),
            'total_managers': User.query.filter_by(role='Manager').count(),
            'pending_requests': LeaveRequest.query.filter_by(status='Pending').count(),
            'approved_requests_this_month': LeaveRequest.query.filter(
                and_(
                    LeaveRequest.status == 'Approved',
                    LeaveRequest.approved_on >= datetime.utcnow().replace(day=1)
                )
            ).count(),
            'total_requests_this_year': LeaveRequest.query.filter(
                LeaveRequest.applied_on >= datetime.utcnow().replace(month=1, day=1)
            ).count()
        }
        
        # Get recent leave requests
        recent_requests = LeaveRequest.query.order_by(LeaveRequest.applied_on.desc()).limit(10).all()
        
        # Get department-wise leave statistics
        dept_stats = db.session.query(
            User.department,
            func.count(LeaveRequest.id).label('total_requests')
        ).join(LeaveRequest, User.id == LeaveRequest.employee_id).filter(
            LeaveRequest.applied_on >= datetime.utcnow().replace(month=1, day=1)
        ).group_by(User.department).all()
        
    elif current_user.role == 'Manager':
        # Manager dashboard statistics
        subordinate_ids = [u.id for u in current_user.subordinates]
        
        stats = {
            'team_size': len(subordinate_ids),
            'pending_approvals': LeaveRequest.query.filter(
                and_(
                    LeaveRequest.employee_id.in_(subordinate_ids),
                    LeaveRequest.status == 'Pending'
                )
            ).count(),
            'approved_this_month': LeaveRequest.query.filter(
                and_(
                    LeaveRequest.employee_id.in_(subordinate_ids),
                    LeaveRequest.status == 'Approved',
                    LeaveRequest.approved_on >= datetime.utcnow().replace(day=1)
                )
            ).count(),
            'my_pending_requests': LeaveRequest.query.filter(
                and_(
                    LeaveRequest.employee_id == current_user.id,
                    LeaveRequest.status == 'Pending'
                )
            ).count()
        }
        
        # Get team's recent requests
        recent_requests = LeaveRequest.query.filter(
            LeaveRequest.employee_id.in_(subordinate_ids + [current_user.id])
        ).order_by(LeaveRequest.applied_on.desc()).limit(10).all()
        
        dept_stats = []
        
    else:  # Employee
        # Employee dashboard statistics
        my_requests = LeaveRequest.query.filter_by(employee_id=current_user.id)
        
        stats = {
            'total_requests': my_requests.count(),
            'pending_requests': my_requests.filter_by(status='Pending').count(),
            'approved_requests': my_requests.filter_by(status='Approved').count(),
            'rejected_requests': my_requests.filter_by(status='Rejected').count()
        }
        
        # Get my recent requests
        recent_requests = my_requests.order_by(LeaveRequest.applied_on.desc()).limit(10).all()
        dept_stats = []
    
    # Get leave balances for current user
    leave_balances = LeaveBalance.query.filter_by(
        user_id=current_user.id,
        year=datetime.utcnow().year
    ).all()
    
    return render_template('main/dashboard.html',
                         title='Dashboard',
                         stats=stats,
                         recent_requests=recent_requests,
                         leave_balances=leave_balances,
                         dept_stats=dept_stats,
                         current_date=current_date)


@bp.route('/profile')
@login_required
def profile():
    # Get user's leave statistics
    leave_stats = db.session.query(
        LeaveRequest.status,
        func.count(LeaveRequest.id).label('count'),
        func.sum(LeaveRequest.total_days).label('total_days')
    ).filter_by(employee_id=current_user.id).group_by(LeaveRequest.status).all()
    
    # Get leave balances
    leave_balances = LeaveBalance.query.filter_by(
        user_id=current_user.id,
        year=datetime.utcnow().year
    ).all()
    
    # Get recent activity logs
    recent_logs = AuditLog.query.filter_by(user_id=current_user.id).order_by(
        AuditLog.timestamp.desc()
    ).limit(20).all()
    
    return render_template('main/profile.html',
                         title='My Profile',
                         leave_stats=leave_stats,
                         leave_balances=leave_balances,
                         recent_logs=recent_logs)


@bp.route('/team')
@login_required
def team():
    if current_user.role not in ['Manager', 'Admin']:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if current_user.role == 'Admin':
        # Admin can see all users
        team_members = User.query.filter_by(is_active=True).all()
    else:
        # Manager can see their subordinates
        team_members = current_user.subordinates
    
    # Get team leave statistics
    team_stats = []
    for member in team_members:
        recent_requests = LeaveRequest.query.filter_by(employee_id=member.id).order_by(
            LeaveRequest.applied_on.desc()
        ).limit(5).all()
        
        leave_balances = LeaveBalance.query.filter_by(
            user_id=member.id,
            year=datetime.utcnow().year
        ).all()
        
        team_stats.append({
            'member': member,
            'recent_requests': recent_requests,
            'leave_balances': leave_balances
        })
    
    return render_template('main/team.html',
                         title='Team Overview',
                         team_stats=team_stats)
