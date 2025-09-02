from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///leaves.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = True
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from .models import User
        return User.query.get(int(user_id))
    
    # Register blueprints
    from .routes import auth, main, leave, admin
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(leave.bp)
    app.register_blueprint(admin.bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default users if they don't exist
        from .models import User, LeaveBalance
        from werkzeug.security import generate_password_hash
        
        if not User.query.first():
            # Create admin user
            admin = User(
                username='admin',
                email='admin@company.com',
                first_name='System',
                last_name='Administrator',
                role='Admin',
                department='IT'
            )
            admin.set_password('admin123')
            
            # Create manager user
            manager = User(
                username='manager',
                email='manager@company.com',
                first_name='John',
                last_name='Manager',
                role='Manager',
                department='Human Resources'
            )
            manager.set_password('manager123')
            
            # Create employee user
            employee = User(
                username='employee',
                email='employee@company.com',
                first_name='Jane',
                last_name='Employee',
                role='Employee',
                department='Engineering',
                manager_id=2  # Managed by the manager
            )
            employee.set_password('employee123')
            
            # Create additional employees across different departments
            employees_data = [
                {
                    'username': 'alice_smith',
                    'email': 'alice.smith@company.com',
                    'first_name': 'Alice',
                    'last_name': 'Smith',
                    'department': 'Engineering',
                    'manager_id': 2
                },
                {
                    'username': 'bob_johnson',
                    'email': 'bob.johnson@company.com',
                    'first_name': 'Bob',
                    'last_name': 'Johnson',
                    'department': 'Marketing',
                    'manager_id': 2
                },
                {
                    'username': 'carol_wilson',
                    'email': 'carol.wilson@company.com',
                    'first_name': 'Carol',
                    'last_name': 'Wilson',
                    'department': 'Sales',
                    'manager_id': 2
                },
                {
                    'username': 'david_brown',
                    'email': 'david.brown@company.com',
                    'first_name': 'David',
                    'last_name': 'Brown',
                    'department': 'Engineering',
                    'manager_id': 2
                },
                {
                    'username': 'eva_davis',
                    'email': 'eva.davis@company.com',
                    'first_name': 'Eva',
                    'last_name': 'Davis',
                    'department': 'Finance',
                    'manager_id': 2
                },
                {
                    'username': 'frank_miller',
                    'email': 'frank.miller@company.com',
                    'first_name': 'Frank',
                    'last_name': 'Miller',
                    'department': 'Operations',
                    'manager_id': 2
                },
                {
                    'username': 'grace_taylor',
                    'email': 'grace.taylor@company.com',
                    'first_name': 'Grace',
                    'last_name': 'Taylor',
                    'department': 'Marketing',
                    'manager_id': 2
                },
                {
                    'username': 'henry_anderson',
                    'email': 'henry.anderson@company.com',
                    'first_name': 'Henry',
                    'last_name': 'Anderson',
                    'department': 'Engineering',
                    'manager_id': 2
                },
                {
                    'username': 'iris_thomas',
                    'email': 'iris.thomas@company.com',
                    'first_name': 'Iris',
                    'last_name': 'Thomas',
                    'department': 'Human Resources',
                    'manager_id': 2
                },
                {
                    'username': 'jack_white',
                    'email': 'jack.white@company.com',
                    'first_name': 'Jack',
                    'last_name': 'White',
                    'department': 'Sales',
                    'manager_id': 2
                }
            ]
            
            # Create additional employee objects
            additional_employees = []
            for emp_data in employees_data:
                emp = User(
                    username=emp_data['username'],
                    email=emp_data['email'],
                    first_name=emp_data['first_name'],
                    last_name=emp_data['last_name'],
                    role='Employee',
                    department=emp_data['department'],
                    manager_id=emp_data['manager_id']
                )
                emp.set_password('employee123')
                additional_employees.append(emp)
            
            # Add all users to the database
            all_users = [admin, manager, employee] + additional_employees
            db.session.add_all(all_users)
            db.session.commit()
            
            # Create default leave balances
            leave_types = ['Annual', 'Sick', 'Personal']
            for user in all_users:
                for leave_type in leave_types:
                    if leave_type == 'Annual':
                        total_days = 25
                    elif leave_type == 'Sick':
                        total_days = 10
                    else:  # Personal
                        total_days = 5
                    
                    balance = LeaveBalance(
                        user_id=user.id,
                        leave_type=leave_type,
                        total_days=total_days,
                        used_days=0
                    )
                    db.session.add(balance)
            
            db.session.commit()
    
    return app
