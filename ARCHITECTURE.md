# Leave Management System — Architecture & Flow

## Purpose
A concise explanation of the project's structure, data model, request flow, and where to look for core logic. Use this as a quick onboarding and reference document.

## Top-level layout
- `run.py` — application launcher (creates app and runs dev server).
- `instance/leaves.db` — SQLite database (created at runtime).
- `app/` — main Flask application package
  - `__init__.py` — app factory, extension init (db, login, csrf), DB create and default data seeds
  - `models.py` — SQLAlchemy ORM models (User, LeaveRequest, LeaveBalance, AuditLog)
  - `forms.py` — WTForms definitions used by routes
  - `routes/` — Blueprints (modular route groups)
    - `auth.py` — login, logout, registration, password handling
    - `main.py` — dashboard, profile, team pages and general views
    - `leave.py` — leave application, status viewing, cancellation
    - `admin.py` — admin-only management (user management, settings)
  - `templates/` — Jinja2 templates
    - `base.html` — main layout
    - `main/` — pages like `dashboard.html`, `profile.html`, `team.html`
    - `auth/` — login/register templates
    - `leave/` — leave apply/view templates
  - `static/` — CSS, JS, images, vendor assets

## Data model (core entities)
- User
  - id, username, email, first_name, last_name, role (Employee/Manager/Admin), department, manager_id, created_at, is_active
  - relationships: `subordinates`, `leave_requests`, `approved_requests`, `audit_logs`
- LeaveRequest
  - id, employee_id (FK -> User), leave_type, start_date, end_date, days, status (Pending/Approved/Rejected/Cancelled), applied_on, approved_by_id (FK -> User), approved_on, reason
  - business logic: status changes trigger audit logs and updates to LeaveBalance when approved
- LeaveBalance
  - user_id, leave_type, year, total_days, used_days, remaining computed property
- AuditLog
  - id, user_id, action, details, timestamp, ip_address

## Request flow (happy path examples)
1. User logs in via `auth.login`.
2. Authenticated user opens Dashboard (`main.dashboard`) showing stats populated with queries (counts, recent requests, balances).
3. Employee submits a leave via `leave.apply`:
   - Form validated (dates, remaining balance check)
   - New `LeaveRequest` created with status `Pending` and `applied_on` timestamp
   - `AuditLog` entry created for the application
4. Manager/Admin reviews pending requests via `main.dashboard` or `admin` pages and approves/rejects:
   - On approval: `LeaveRequest.status` -> `Approved`, `approved_by_id` set, `approved_on` timestamp
   - `LeaveBalance.used_days` updated accordingly
   - `AuditLog` entry created for approval action

## Template rendering notes
- Templates use Jinja2 and rely on variables provided by the routes (e.g., `stats`, `recent_requests`, `leave_balances`).
- Avoid invoking client-side libraries (e.g., moment.js) in server templates. Format dates server-side (Python) when used in Jinja2.
- For inline CSS values, prefer data attributes + small JS to avoid template-linter conflicts when inserting numeric values into CSS.

## Blueprint responsibility
- `auth` — session and identity
- `main` — UI pages, summary statistics, team views
- `leave` — core leave lifecycle endpoints (apply, view, cancel)
- `admin` — user management and admin-only operations

## Important files to inspect when debugging
- `app/models.py` — schema & relationships (source of most DB constraint issues)
- `app/__init__.py` — app factory and DB initialization (seeding users)
- `app/routes/*.py` — each blueprint contains permission checks and the SQLAlchemy queries used by pages
- `app/templates/*` — look for Jinja expressions that expect certain variables from routes

## Running locally (dev)
1. Create & activate virtualenv and install deps (example):

```powershell
.venv\Scripts\activate;
pip install -r requirements.txt
```

2. Run the app:

```powershell
python run.py
```

3. If you change models, delete `instance/leaves.db` then restart the app to let `db.create_all()` recreate and re-seed the DB.

## Common pitfalls & debugging tips
- Ambiguous foreign keys with SQLAlchemy: when multiple FK paths exist between models, explicitly specify `foreign_keys=` in relationships or provide explicit join conditions in queries.
- Jinja2 `UndefinedError` for objects like `moment`: that indicates server-side template tried to call a client-side function — format on server or include the JS in the client.
- Linter flags for Jinja inside inline CSS: move dynamic CSS values into `data-` attributes and apply them via a small client-side script (keeps CSS parsers happy).

## Next steps / improvements
- Add unit tests for model relationships and leave approval workflows (`tests/`).
- Move small inline scripts into `static/js/app.js` and bundle/minify with a build tool.
- Add role-based tests and CI checks.

---

If you want, I can also create a `README.md` with run steps or add a visual sequence diagram file (PlantUML) to this repo.

## Role hierarchy (plain English)

This section explains the three user roles in simple terms and where the app enforces them.

- Admin (top-level)
  - What they do: full control. Create, edit, or delete users. See and manage all leave requests. Fix things if managers are missing.
  - Where to look: `app/models.py` (`User.role`), `app/routes/admin.py` (admin pages and actions).

- Manager (middle)
  - What they do: supervise a team. Approve or reject leave requests from people who report to them. View team stats and recent requests.
  - Where to look: `User.manager_id` and `User.subordinates` in `app/models.py`, team/dashboard logic in `app/routes/main.py`.

- Employee (base)
  - What they do: apply for leave, view their own balances and request history, cancel pending requests.
  - Where to look: `app/routes/leave.py` (apply/cancel), `main.profile` for personal view.

How the app enforces approvals
- Employees create a `LeaveRequest` with status `Pending`.
- Managers can approve requests for users where `user.manager_id == manager.id`.
- Admins can act on any request.

If you'd like, I can add a small ASCII diagram or a short flow chart image to visualize this hierarchy.


The roles of admin,manager and employee in this project:

Admin:

The admin runs the system. They can add or remove users, change roles, and fix mistakes.
They see everything: all leave requests, all balances, and audit logs.
Use case: if a manager is missing or data is wrong, the admin steps in and corrects it.

Manager:

The manager looks after their team. They review and approve or reject leave requests from people who report to them.
They can view team stats and recent activity, but not change global settings or user roles.
Use case: someone on the team asks for time off — the manager checks the request and approves if it’s OK.

Employee:

The employee applies for leave, checks their own leave balances, and sees the status of their requests.
They can cancel pending requests and view their personal activity and history.
Use case: an employee requests vacation days and waits for their manager’s decision.

FOLDER STRUCTURE-YOUR folder should contains all the below mentioned files

Leave_management_demo:
    .venv
    instance->leaves.db
    leave_management
    run.py
    requirements.txt
    
leavemanagement->app,docs
    app-->
        1.routes
        2.templates
        forms.py,
        models.py,
        __init__.py

    routes->
      admin.py,
      auth.py,
      leave.py,
      main.py,
      __init__.py

    templates->
        admin->
            add_user,audit_logs,dashboard,leave_balances,reports,users   
        main->
            dashboard,profile,team    
        leave->
            apply,approve,edit,my_requests,requests    
        auth->login    
        base.html





    
