from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import and_, or_
from datetime import datetime, date, timedelta
from ..models import User, LeaveRequest, AuditLog, LeaveBalance
from ..forms import LeaveRequestForm, LeaveApprovalForm
from .. import db

bp = Blueprint('leave', __name__, url_prefix='/leave')


@bp.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    form = LeaveRequestForm()
    
    if form.validate_on_submit():
        # Calculate total days
        start_date = form.start_date.data
        end_date = form.end_date.data
        total_days = (end_date - start_date).days + 1
        
        # Check leave balance
        leave_balance = LeaveBalance.query.filter_by(
            user_id=current_user.id,
            leave_type=form.leave_type.data,
            year=datetime.utcnow().year
        ).first()
        
        if leave_balance and leave_balance.remaining_days < total_days:
            flash(f'Insufficient leave balance. You have {leave_balance.remaining_days} days remaining for {form.leave_type.data} leave.', 'danger')
            return render_template('leave/apply.html', title='Apply for Leave', form=form)
        
        # Create leave request
        leave_request = LeaveRequest(
            employee_id=current_user.id,
            leave_type=form.leave_type.data,
            start_date=start_date,
            end_date=end_date,
            total_days=total_days,
            reason=form.reason.data,
            is_emergency=form.is_emergency.data
        )
        
        db.session.add(leave_request)
        db.session.commit()
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='Leave Request Applied',
            details=f'Applied for {form.leave_type.data} leave from {start_date} to {end_date}',
            ip_address=request.remote_addr,
            related_leave_id=leave_request.id
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Leave request submitted successfully!', 'success')
        return redirect(url_for('leave.my_requests'))
    
    return render_template('leave/apply.html', title='Apply for Leave', form=form)


@bp.route('/my-requests')
@login_required
def my_requests():
    page = request.args.get('page', 1, type=int)
    requests = LeaveRequest.query.filter_by(employee_id=current_user.id).order_by(
        LeaveRequest.applied_on.desc()
    ).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('leave/my_requests.html', 
                         title='My Leave Requests', 
                         requests=requests)


@bp.route('/requests')
@login_required
def requests():
    if current_user.role not in ['Manager', 'Admin']:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    # Filter requests based on role
    if current_user.role == 'Admin':
        # Admin can see all requests
        query = LeaveRequest.query
    else:
        # Manager can see their subordinates' requests
        subordinate_ids = [u.id for u in current_user.subordinates]
        query = LeaveRequest.query.filter(LeaveRequest.employee_id.in_(subordinate_ids))
    
    # Apply filters
    status_filter = request.args.get('status')
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    leave_type_filter = request.args.get('leave_type')
    if leave_type_filter:
        query = query.filter_by(leave_type=leave_type_filter)
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    requests = query.order_by(LeaveRequest.applied_on.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('leave/requests.html', 
                         title='Leave Requests', 
                         requests=requests)


@bp.route('/approve/<int:request_id>', methods=['GET', 'POST'])
@login_required
def approve(request_id):
    leave_request = LeaveRequest.query.get_or_404(request_id)
    
    # Check if user can approve this request
    if not current_user.can_approve_leave(leave_request):
        flash('You are not authorized to approve this leave request.', 'danger')
        return redirect(url_for('leave.requests'))
    
    if leave_request.status != 'Pending':
        flash('This leave request has already been processed.', 'warning')
        return redirect(url_for('leave.requests'))
    
    form = LeaveApprovalForm()
    
    if form.validate_on_submit():
        leave_request.status = form.status.data
        leave_request.approved_by_id = current_user.id
        leave_request.approved_on = datetime.utcnow()
        
        if form.status.data == 'Rejected':
            leave_request.rejection_reason = form.rejection_reason.data
        else:
            # If approved, update leave balance
            leave_balance = LeaveBalance.query.filter_by(
                user_id=leave_request.employee_id,
                leave_type=leave_request.leave_type,
                year=datetime.utcnow().year
            ).first()
            
            if leave_balance:
                leave_balance.used_days += leave_request.total_days
                db.session.add(leave_balance)
        
        db.session.add(leave_request)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action=f'Leave Request {form.status.data}',
            details=f'{form.status.data} leave request for {leave_request.employee.username}',
            ip_address=request.remote_addr,
            related_leave_id=leave_request.id
        )
        db.session.add(log)
        db.session.commit()
        
        flash(f'Leave request {form.status.data.lower()} successfully!', 'success')
        return redirect(url_for('leave.requests'))
    
    return render_template('leave/approve.html', 
                         title='Approve Leave Request', 
                         form=form, 
                         leave_request=leave_request)


@bp.route('/cancel/<int:request_id>')
@login_required
def cancel(request_id):
    leave_request = LeaveRequest.query.get_or_404(request_id)
    
    # Check if user can cancel this request
    if leave_request.employee_id != current_user.id and current_user.role != 'Admin':
        flash('You can only cancel your own leave requests.', 'danger')
        return redirect(url_for('leave.my_requests'))
    
    if not leave_request.can_be_cancelled:
        flash('This leave request cannot be cancelled.', 'warning')
        return redirect(url_for('leave.my_requests'))
    
    # If the request was approved, restore leave balance
    if leave_request.status == 'Approved':
        leave_balance = LeaveBalance.query.filter_by(
            user_id=leave_request.employee_id,
            leave_type=leave_request.leave_type,
            year=datetime.utcnow().year
        ).first()
        
        if leave_balance:
            leave_balance.used_days = max(0, leave_balance.used_days - leave_request.total_days)
            db.session.add(leave_balance)
    
    leave_request.status = 'Cancelled'
    db.session.add(leave_request)
    
    # Log the action
    log = AuditLog(
        user_id=current_user.id,
        action='Leave Request Cancelled',
        details=f'Cancelled leave request #{leave_request.id}',
        ip_address=request.remote_addr,
        related_leave_id=leave_request.id
    )
    db.session.add(log)
    db.session.commit()
    
    flash('Leave request cancelled successfully!', 'success')
    return redirect(url_for('leave.my_requests'))


@bp.route('/edit/<int:request_id>', methods=['GET', 'POST'])
@login_required
def edit(request_id):
    leave_request = LeaveRequest.query.get_or_404(request_id)
    
    # Check if user can edit this request
    if leave_request.employee_id != current_user.id:
        flash('You can only edit your own leave requests.', 'danger')
        return redirect(url_for('leave.my_requests'))
    
    if not leave_request.can_be_edited:
        flash('This leave request cannot be edited.', 'warning')
        return redirect(url_for('leave.my_requests'))
    
    form = LeaveRequestForm(obj=leave_request)
    
    if form.validate_on_submit():
        # Calculate new total days
        start_date = form.start_date.data
        end_date = form.end_date.data
        total_days = (end_date - start_date).days + 1
        
        # Check leave balance for the difference
        if total_days != leave_request.total_days:
            leave_balance = LeaveBalance.query.filter_by(
                user_id=current_user.id,
                leave_type=form.leave_type.data,
                year=datetime.utcnow().year
            ).first()
            
            if leave_balance:
                days_difference = total_days - leave_request.total_days
                if leave_balance.remaining_days < days_difference:
                    flash(f'Insufficient leave balance for the additional days.', 'danger')
                    return render_template('leave/edit.html', title='Edit Leave Request', form=form, leave_request=leave_request)
        
        # Update leave request
        leave_request.leave_type = form.leave_type.data
        leave_request.start_date = start_date
        leave_request.end_date = end_date
        leave_request.total_days = total_days
        leave_request.reason = form.reason.data
        leave_request.is_emergency = form.is_emergency.data
        
        db.session.add(leave_request)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action='Leave Request Edited',
            details=f'Edited leave request #{leave_request.id}',
            ip_address=request.remote_addr,
            related_leave_id=leave_request.id
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Leave request updated successfully!', 'success')
        return redirect(url_for('leave.my_requests'))
    
    return render_template('leave/edit.html', 
                         title='Edit Leave Request', 
                         form=form, 
                         leave_request=leave_request)
