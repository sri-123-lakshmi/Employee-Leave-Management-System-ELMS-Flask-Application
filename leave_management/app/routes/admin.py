from flask import Blueprint, render_template, redirect, url_for, flash, request, make_response, send_file
from flask_login import login_required, current_user
from sqlalchemy import func, and_, distinct
from datetime import datetime, date
import io
import csv
from ..models import User, LeaveRequest, AuditLog, LeaveBalance
from ..forms import UserRegistrationForm, UserEditForm, LeaveBalanceForm, ReportFilterForm
from .. import db

bp = Blueprint('admin', __name__, url_prefix='/admin')


@bp.before_request
@login_required
def require_admin():
    """Ensure only admins can access admin routes"""
    if current_user.role != 'Admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('main.dashboard'))


@bp.route('/')
def dashboard():
    # Get comprehensive statistics
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'total_requests': LeaveRequest.query.count(),
        'pending_requests': LeaveRequest.query.filter_by(status='Pending').count(),
        'approved_requests': LeaveRequest.query.filter_by(status='Approved').count(),
        'rejected_requests': LeaveRequest.query.filter_by(status='Rejected').count(),
    }
    
    # Monthly leave statistics
    monthly_stats = db.session.query(
        func.strftime('%Y-%m', LeaveRequest.applied_on).label('month'),
        func.count(LeaveRequest.id).label('total_requests'),
        func.sum(LeaveRequest.total_days).label('total_days')
    ).filter(
        LeaveRequest.applied_on >= datetime.utcnow().replace(month=1, day=1)
    ).group_by(func.strftime('%Y-%m', LeaveRequest.applied_on)).all()
    
    # Department-wise statistics
    dept_stats = db.session.query(
        User.department,
        func.count(LeaveRequest.id).label('total_requests'),
        func.sum(LeaveRequest.total_days).label('total_days')
    ).join(LeaveRequest, User.id == LeaveRequest.employee_id).filter(
        User.department.isnot(None)
    ).group_by(User.department).all()
    
    # Recent activity logs
    recent_logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(20).all()
    
    return render_template('admin/dashboard.html',
                         title='Admin Dashboard',
                         stats=stats,
                         monthly_stats=monthly_stats,
                         dept_stats=dept_stats,
                         recent_logs=recent_logs)


@bp.route('/users')
def users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    
    query = User.query
    
    if search:
        query = query.filter(
            User.username.contains(search) |
            User.first_name.contains(search) |
            User.last_name.contains(search) |
            User.email.contains(search)
        )
    
    if role_filter:
        query = query.filter_by(role=role_filter)
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    
    return render_template('admin/users.html',
                         title='User Management',
                         users=users,
                         search=search,
                         role_filter=role_filter)


@bp.route('/users/add', methods=['GET', 'POST'])
def add_user():
    form = UserRegistrationForm()
    
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role=form.role.data,
            department=form.department.data,
            manager_id=form.manager_id.data if form.manager_id.data > 0 else None
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        # Create default leave balances
        leave_types = [
            ('Annual', 25),
            ('Sick', 10),
            ('Personal', 5)
        ]
        
        for leave_type, total_days in leave_types:
            balance = LeaveBalance(
                user_id=user.id,
                leave_type=leave_type,
                total_days=total_days,
                used_days=0
            )
            db.session.add(balance)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='User Created',
            details=f'Created new user: {user.username} ({user.role})',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash(f'User {user.username} created successfully!', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/add_user.html', title='Add User', form=form)


@bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserEditForm(user_id=user.id, obj=user)
    
    if form.validate_on_submit():
        user.email = form.email.data
        user.first_name = form.first_name.data
        user.last_name = form.last_name.data
        user.role = form.role.data
        user.department = form.department.data
        user.manager_id = form.manager_id.data if form.manager_id.data > 0 else None
        user.is_active = form.is_active.data
        
        db.session.add(user)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='User Updated',
            details=f'Updated user: {user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash(f'User {user.username} updated successfully!', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/edit_user.html', title='Edit User', form=form, user=user)


@bp.route('/leave-balances')
def leave_balances():
    page = request.args.get('page', 1, type=int)
    user_filter = request.args.get('user', '')
    
    query = db.session.query(LeaveBalance, User).join(User, LeaveBalance.user_id == User.id)
    
    if user_filter:
        query = query.filter(
            User.username.contains(user_filter) |
            User.first_name.contains(user_filter) |
            User.last_name.contains(user_filter)
        )
    
    balances = query.order_by(User.username, LeaveBalance.leave_type).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/leave_balances.html',
                         title='Leave Balances',
                         balances=balances,
                         user_filter=user_filter)


@bp.route('/leave-balances/edit/<int:balance_id>', methods=['GET', 'POST'])
def edit_leave_balance(balance_id):
    balance = LeaveBalance.query.get_or_404(balance_id)
    form = LeaveBalanceForm(obj=balance)
    
    if form.validate_on_submit():
        balance.total_days = form.total_days.data
        
        db.session.add(balance)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='Leave Balance Updated',
            details=f'Updated {balance.leave_type} balance for {balance.user.username}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Leave balance updated successfully!', 'success')
        return redirect(url_for('admin.leave_balances'))
    
    return render_template('admin/edit_leave_balance.html',
                         title='Edit Leave Balance',
                         form=form,
                         balance=balance)


@bp.route('/reports')
def reports():
    form = ReportFilterForm()
    
    # Set default date range (current year)
    if not form.start_date.data:
        form.start_date.data = datetime.utcnow().replace(month=1, day=1).date()
    if not form.end_date.data:
        form.end_date.data = datetime.utcnow().date()
    
    return render_template('admin/reports.html', title='Reports', form=form)


@bp.route('/reports/generate', methods=['POST'])
def generate_report():
    form = ReportFilterForm()
    
    if form.validate_on_submit():
        # Build query based on filters
        query = db.session.query(LeaveRequest, User).join(User, LeaveRequest.employee_id == User.id)
        
        # Date filter
        if form.start_date.data:
            query = query.filter(LeaveRequest.applied_on >= form.start_date.data)
        if form.end_date.data:
            query = query.filter(LeaveRequest.applied_on <= form.end_date.data)
        
        # Department filter
        if form.department.data:
            query = query.filter(User.department == form.department.data)
        
        # Leave type filter
        if form.leave_type.data:
            query = query.filter(LeaveRequest.leave_type == form.leave_type.data)
        
        # Status filter
        if form.status.data:
            query = query.filter(LeaveRequest.status == form.status.data)
        
        results = query.order_by(LeaveRequest.applied_on.desc()).all()
        
        # Generate CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Employee Name', 'Username', 'Department', 'Leave Type',
            'Start Date', 'End Date', 'Total Days', 'Status',
            'Applied On', 'Approved By', 'Approved On', 'Reason'
        ])
        
        # Data rows
        for leave_request, user in results:
            approved_by = ''
            if leave_request.approved_by_user:
                approved_by = leave_request.approved_by_user.full_name
            
            writer.writerow([
                user.full_name,
                user.username,
                user.department or '',
                leave_request.leave_type,
                leave_request.start_date.strftime('%Y-%m-%d'),
                leave_request.end_date.strftime('%Y-%m-%d'),
                leave_request.total_days,
                leave_request.status,
                leave_request.applied_on.strftime('%Y-%m-%d %H:%M'),
                approved_by,
                leave_request.approved_on.strftime('%Y-%m-%d %H:%M') if leave_request.approved_on else '',
                leave_request.reason
            ])
        
        # Create response
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = 'attachment; filename=leave_report.csv'
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='Report Generated',
            details=f'Generated leave report for {len(results)} records',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return response
    
    flash('Please correct the errors in the form.', 'danger')
    return redirect(url_for('admin.reports'))


@bp.route('/audit-logs')
def audit_logs():
    page = request.args.get('page', 1, type=int)
    user_filter = request.args.get('user', '')
    action_filter = request.args.get('action', '')
    
    query = AuditLog.query
    
    if user_filter:
        query = query.join(User, AuditLog.user_id == User.id).filter(
            User.username.contains(user_filter) |
            User.first_name.contains(user_filter) |
            User.last_name.contains(user_filter)
        )
    
    if action_filter:
        query = query.filter(AuditLog.action.contains(action_filter))
    
    logs = query.order_by(AuditLog.timestamp.desc()).paginate(
        page=page, per_page=25, error_out=False
    )
    
    return render_template('admin/audit_logs.html',
                         title='Audit Logs',
                         logs=logs,
                         user_filter=user_filter,
                         action_filter=action_filter)
