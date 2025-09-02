# Employee Leave Management System (ELMS)

A comprehensive Flask web application for managing employee leave requests with role-based access control.

## 🔧 Recent Fixes Applied

**SQLAlchemy Relationship Error Fixed**: Resolved ambiguous foreign key errors by explicitly specifying join conditions in all database queries. The system now properly handles multiple foreign key relationships between User and LeaveRequest tables.

## Features

- **User Roles**: Admin, Manager, Employee
- **Authentication**: Secure login system using Flask-Login
- **Leave Management**: Apply, approve, reject, and track leave requests
- **Real-time Status**: Live updates on leave request status
- **Audit Logs**: Complete activity tracking
- **Reports**: CSV generation for analytics
- **Responsive UI**: Bootstrap-powered responsive design

## Installation

### Quick Setup (Windows)
1. Double-click `setup_and_run.bat`
2. The application will install dependencies and start automatically

### Manual Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Test the setup (optional):
   ```bash
   python test_relationships.py
   ```
3. Run the application:
   ```bash
   python run.py
   ```

## Default Users

- **Admin**: admin/admin123
- **Manager**: manager/manager123
- **Employee**: employee/employee123

## Tech Stack

- Flask, Flask-Login, Flask-WTF
- SQLAlchemy with SQLite
- Jinja2 Templates
- Bootstrap 5
- Python 3.7+

## Troubleshooting

If you encounter database relationship errors:
1. Delete the `leaves.db` file (if it exists)
2. Run `python test_relationships.py` to verify fixes
3. Start the application with `python run.py`

The application will automatically create the database and default users on first run.
