# Employee Leave Management System (ELMS) - Project Structure

## 📁 Project Directory Structure

```
leave_management_demo/
├── 📄 run.py                           # Main application entry point
├── 📄 setup_and_run.bat               # Windows setup and run script
├── 📄 requirements.txt                # Python dependencies
├── 📄 README.md                       # Project documentation
├── 📄 .env                           # Environment variables
└── leave_management/                   # Main application package
    └── app/                           # Flask application package
        ├── 📄 __init__.py             # App factory and configuration
        ├── 📄 models.py               # Database models
        ├── 📄 forms.py                # WTForms form classes
        ├── routes/                    # Route blueprints
        │   ├── 📄 __init__.py
        │   ├── 📄 auth.py             # Authentication routes
        │   ├── 📄 main.py             # Main dashboard routes
        │   ├── 📄 leave.py            # Leave management routes
        │   └── 📄 admin.py            # Admin panel routes
        └── templates/                 # Jinja2 templates
            ├── 📄 base.html           # Base template with navigation
            ├── auth/
            │   └── 📄 login.html      # Login page
            ├── main/
            │   ├── 📄 dashboard.html  # Main dashboard
            │   └── 📄 profile.html    # User profile page
            ├── leave/
            │   ├── 📄 apply.html      # Leave application form
            │   ├── 📄 my_requests.html # User's leave requests
            │   ├── 📄 requests.html   # Manager's approval page
            │   ├── 📄 approve.html    # Leave approval form
            │   └── 📄 edit.html       # Edit leave request
            └── admin/
                ├── 📄 dashboard.html  # Admin dashboard
                └── 📄 reports.html    # Report generation
```

## 🚀 Quick Start

### Method 1: Using Windows Batch Script (Recommended)
1. Double-click `setup_and_run.bat`
2. The script will install dependencies and start the application

### Method 2: Manual Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run the application: `python run.py`

## 👥 Default Login Credentials

| Role     | Username | Password   | Access Level |
|----------|----------|------------|--------------|
| Admin    | admin    | admin123   | Full system access |
| Manager  | manager  | manager123 | Team management |
| Employee | employee | employee123| Basic leave functions |

## 🔧 Key Features Implemented

### ✅ User Management
- Role-based access control (Admin, Manager, Employee)
- User registration and profile management
- Password hashing and secure authentication
- Manager-subordinate relationships

### ✅ Leave Management
- Leave application with validation
- Multiple leave types (Annual, Sick, Personal, Emergency)
- Leave balance tracking
- Approval workflow with manager authorization
- Request editing and cancellation

### ✅ Admin Features
- User management and role assignment
- Leave balance administration
- Comprehensive reporting (CSV export)
- System audit logs
- Dashboard with statistics

### ✅ UI/UX
- Responsive Bootstrap 5 design
- Role-specific navigation
- Real-time status updates
- Form validation and error handling
- Mobile-friendly interface

### ✅ Security
- CSRF protection
- SQL injection prevention
- Secure password storage
- Session management
- IP address logging

## 🗄️ Database Schema

### User Table
- Personal information and authentication
- Role assignment and department
- Manager relationships

### LeaveRequest Table
- Leave application details
- Approval status and workflow
- Date ranges and calculations

### LeaveBalance Table
- Annual leave allowances
- Usage tracking per leave type
- Year-based balance management

### AuditLog Table
- Complete action tracking
- User activity monitoring
- Security and compliance logging

## 🌐 Application Routes

### Authentication (`/auth`)
- `/auth/login` - User login
- `/auth/logout` - User logout

### Main Application (`/`)
- `/` - Dashboard (redirects based on role)
- `/dashboard` - Role-specific dashboard
- `/profile` - User profile and statistics
- `/team` - Team overview (Manager/Admin)

### Leave Management (`/leave`)
- `/leave/apply` - Apply for leave
- `/leave/my-requests` - View personal requests
- `/leave/requests` - Manage team requests (Manager/Admin)
- `/leave/approve/<id>` - Approve/reject requests
- `/leave/edit/<id>` - Edit pending requests
- `/leave/cancel/<id>` - Cancel requests

### Admin Panel (`/admin`)
- `/admin/` - Admin dashboard
- `/admin/users` - User management
- `/admin/users/add` - Add new users
- `/admin/users/edit/<id>` - Edit user details
- `/admin/leave-balances` - Manage leave balances
- `/admin/reports` - Generate reports
- `/admin/audit-logs` - View system logs

## 🛠️ Technical Stack

- **Backend**: Flask 2.3.3, SQLAlchemy, Flask-Login
- **Frontend**: Bootstrap 5, Jinja2 Templates, Font Awesome
- **Database**: SQLite (development), PostgreSQL ready
- **Security**: Flask-WTF (CSRF), Werkzeug (password hashing)
- **Reports**: Pandas, CSV export functionality

## 📊 Analytics & Reporting

- Department-wise leave statistics
- Monthly leave trends
- User activity tracking
- Leave balance utilization
- Approval workflow metrics

## 🔒 Security Features

- Password complexity requirements
- Session timeout management
- Role-based route protection
- SQL injection prevention
- XSS protection through template escaping
- CSRF token validation

## 🎯 Future Enhancements

- Email notifications for approvals
- PDF report generation with WeasyPrint
- Calendar integration
- Advanced analytics dashboard
- API endpoints for mobile app
- Multi-language support
- Leave policy automation

## 📱 Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile browsers (responsive design)

## 🐛 Troubleshooting

### Common Issues:
1. **Import errors**: Ensure all dependencies are installed
2. **Database errors**: Delete `leaves.db` to reset database
3. **Port conflicts**: Change port in `run.py` if 5000 is occupied
4. **Permission errors**: Run as administrator on Windows

### Debug Mode:
Set `FLASK_DEBUG=True` in `.env` for detailed error messages.

---

**Note**: This is a demonstration application. For production use, implement additional security measures, proper error handling, and comprehensive testing.
