from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, PasswordField, BooleanField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, NumberRange
from wtforms.widgets import TextArea
from datetime import datetime, date
from .models import User


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')


class LeaveRequestForm(FlaskForm):
    leave_type = SelectField('Leave Type', 
                           choices=[('Annual', 'Annual Leave'),
                                  ('Sick', 'Sick Leave'),
                                  ('Personal', 'Personal Leave'),
                                  ('Emergency', 'Emergency Leave')],
                           validators=[DataRequired()])
    start_date = DateField('Start Date', validators=[DataRequired()])
    end_date = DateField('End Date', validators=[DataRequired()])
    reason = TextAreaField('Reason', validators=[DataRequired(), Length(min=10, max=500)],
                          render_kw={"rows": 4, "placeholder": "Please provide a detailed reason for your leave request"})
    is_emergency = BooleanField('Emergency Leave')
    
    def validate_start_date(self, field):
        if field.data < date.today():
            raise ValidationError('Start date cannot be in the past.')
    
    def validate_end_date(self, field):
        if hasattr(self, 'start_date') and self.start_date.data:
            if field.data < self.start_date.data:
                raise ValidationError('End date must be after start date.')


class LeaveApprovalForm(FlaskForm):
    status = SelectField('Status', 
                        choices=[('Approved', 'Approve'),
                               ('Rejected', 'Reject')],
                        validators=[DataRequired()])
    rejection_reason = TextAreaField('Rejection Reason (if rejecting)',
                                   render_kw={"rows": 3, "placeholder": "Please provide reason for rejection"})
    
    def validate_rejection_reason(self, field):
        if self.status.data == 'Rejected' and not field.data:
            raise ValidationError('Rejection reason is required when rejecting a leave request.')


class UserRegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=2, max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(min=2, max=100)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirm Password', 
                             validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', 
                      choices=[('Employee', 'Employee'),
                             ('Manager', 'Manager'),
                             ('Admin', 'Admin')],
                      validators=[DataRequired()])
    department = StringField('Department', validators=[Length(max=100)])
    manager_id = SelectField('Manager', coerce=int, validators=[])
    
    def __init__(self, *args, **kwargs):
        super(UserRegistrationForm, self).__init__(*args, **kwargs)
        # Populate manager choices
        self.manager_id.choices = [(0, 'No Manager')] + [
            (u.id, f"{u.first_name} {u.last_name} ({u.username})")
            for u in User.query.filter(User.role.in_(['Manager', 'Admin'])).all()
        ]
    
    def validate_username(self, field):
        user = User.query.filter_by(username=field.data).first()
        if user:
            raise ValidationError('Username already exists.')
    
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user:
            raise ValidationError('Email already registered.')


class UserEditForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=2, max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(min=2, max=100)])
    role = SelectField('Role', 
                      choices=[('Employee', 'Employee'),
                             ('Manager', 'Manager'),
                             ('Admin', 'Admin')],
                      validators=[DataRequired()])
    department = StringField('Department', validators=[Length(max=100)])
    manager_id = SelectField('Manager', coerce=int, validators=[])
    is_active = BooleanField('Active User')
    
    def __init__(self, user_id=None, *args, **kwargs):
        super(UserEditForm, self).__init__(*args, **kwargs)
        self.user_id = user_id
        # Populate manager choices
        self.manager_id.choices = [(0, 'No Manager')] + [
            (u.id, f"{u.first_name} {u.last_name} ({u.username})")
            for u in User.query.filter(User.role.in_(['Manager', 'Admin'])).all()
        ]
    
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if user and user.id != self.user_id:
            raise ValidationError('Email already registered.')


class LeaveBalanceForm(FlaskForm):
    user_id = SelectField('Employee', coerce=int, validators=[DataRequired()])
    leave_type = SelectField('Leave Type', 
                           choices=[('Annual', 'Annual Leave'),
                                  ('Sick', 'Sick Leave'),
                                  ('Personal', 'Personal Leave')],
                           validators=[DataRequired()])
    total_days = IntegerField('Total Days', validators=[DataRequired(), NumberRange(min=0, max=365)])
    
    def __init__(self, *args, **kwargs):
        super(LeaveBalanceForm, self).__init__(*args, **kwargs)
        # Populate user choices
        self.user_id.choices = [
            (u.id, f"{u.first_name} {u.last_name} ({u.username})")
            for u in User.query.filter_by(is_active=True).all()
        ]


class ReportFilterForm(FlaskForm):
    start_date = DateField('Start Date', validators=[DataRequired()])
    end_date = DateField('End Date', validators=[DataRequired()])
    department = SelectField('Department', choices=[('', 'All Departments')])
    leave_type = SelectField('Leave Type', 
                           choices=[('', 'All Types'),
                                  ('Annual', 'Annual Leave'),
                                  ('Sick', 'Sick Leave'),
                                  ('Personal', 'Personal Leave'),
                                  ('Emergency', 'Emergency Leave')])
    status = SelectField('Status', 
                        choices=[('', 'All Status'),
                               ('Pending', 'Pending'),
                               ('Approved', 'Approved'),
                               ('Rejected', 'Rejected'),
                               ('Cancelled', 'Cancelled')])
    
    def __init__(self, *args, **kwargs):
        super(ReportFilterForm, self).__init__(*args, **kwargs)
        # Populate department choices
        from sqlalchemy import distinct
        from . import db
        from .models import User
        departments = db.session.query(distinct(User.department)).filter(User.department.isnot(None)).all()
        self.department.choices.extend([(d[0], d[0]) for d in departments])
    
    def validate_end_date(self, field):
        if hasattr(self, 'start_date') and self.start_date.data:
            if field.data < self.start_date.data:
                raise ValidationError('End date must be after start date.')
