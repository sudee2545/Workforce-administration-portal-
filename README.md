# Workforce administration portal  (v2 — Manager Demo Edition)

A full-stack web application built with **Flask** for Workforce Technologies
Pvt Ltd (industrial electric motors & automation dealer, Bangalore —
www.Workforce.in) to manage employee records.

## What's new in v2

This upgrade turns the basic CRUD app into something presentable to a
company manager:

- 📊 **Dashboard charts** — department distribution & employee status (Chart.js)
- 🏢 **Departments management** — full add/edit CRUD (was hardcoded before)
- 🔍 **Search, filter & pagination** on the employee list
- 🧾 **Excel export** of all employees, and **PDF payslip generation** per employee
- 🗓️ **Attendance tracking** — mark daily attendance, view history + summary
- 🔐 **Role-based access** — Admin (full control) vs HR Viewer (read-only)
- 🖼️ **Employee photo upload** (collision-safe filenames)
- 📝 **Activity log** — audit trail of who did what, when
- ✅ **Password validation** when creating login accounts (min 8 chars, 1 uppercase, 1 number)
- 📋 **Minimum required fields** when adding an employee (Name, Email, Designation,
  Department, Date of Joining) — Phone, Salary, Photo are optional

## Folder Structure

```
Workforce-administration-portal/
├── run.py                          # Entry point — run this to start the server
├── seed_data.py                    # Run once to set up DB, admin + HR viewer logins, sample data
├── requirements.txt                 # Python dependencies
├── instance/                        # SQLite database gets created here (gitignored)
└── app/
    ├── __init__.py                  # App factory — creates & configures the Flask app
    ├── config.py                    # All settings (secret key, DB path, upload folder)
    ├── models.py                    # User, Department, Employee, Attendance, ActivityLog
    ├── utils.py                     # admin_required decorator, activity logging, password validation
    ├── routes/
    │   ├── auth.py                    # /login, /logout
    │   ├── dashboard.py                # / (stats + chart data)
    │   ├── employees.py                # /employees (CRUD, search, filter, pagination, photo)
    │   ├── departments.py              # /departments (CRUD)
    │   ├── attendance.py               # /attendance (mark + history)
    │   ├── reports.py                  # /reports (Excel export, PDF payslip)
    │   ├── users.py                    # /users (Admin creates login accounts)
    │   └── activity.py                 # /activity (audit trail)
    ├── templates/                   # One subfolder per feature, mirrors routes/
    └── static/
        ├── css/style.css              # Workforce brand styling
        └── uploads/employee_photos/    # Uploaded employee photos (gitignored)
```

## How to run in VS Code

1. Open the `Workforce-administration-portal` folder in VS Code.
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate        (Windows)
   source venv/bin/activate     (Mac/Linux)
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Set up the database:
   ```
   python seed_data.py
   ```
5. Start the server:
   ```
   python run.py
   ```
6. Open **http://127.0.0.1:5000**

## Login credentials

| Role | Username | Password | Access |
|---|---|---|---|
| Admin  | Full control (add/edit/delete everything) |
| HR Viewer | Read-only — can view but not modify |

## Demoing this to a manager — suggested flow

1. Log in as **admin** → show the dashboard charts first (visual impact)
2. Add a new employee with a photo → show it appears instantly in the list
3. Filter/search the employee list by department
4. Generate a **PDF payslip** for an employee — this is the standout feature
5. Export the full employee list to **Excel**
6. Mark today's attendance for a couple of employees, then show the history view
7. Log out, log back in as **hr_viewer** → try to add/delete something → show it's
   blocked. This demonstrates real access control, not just a UI toggle.
8. Show the **Activity Log** — proves every action is traceable

## Notes on what I verified before handing this to you

I ran this end-to-end myself (not just written, actually executed) before
delivering it:
- Admin can add/edit/delete employees & departments — confirmed
- HR Viewer is blocked from all write actions (add/edit/delete on employees,
  departments, and users) — confirmed via direct request testing, not just
  hiding the buttons in the UI
- Photo upload saves with a unique filename and displays correctly — confirmed
- Excel export produces a valid `.xlsx` file — confirmed
- PDF payslip produces a valid 1-page PDF — confirmed
- Weak passwords are rejected when creating a new login; strong ones succeed — confirmed
- Attendance marking saves correctly and shows up in history — confirmed
- Dashboard charts render using Chart.js — confirmed

## Exercises to extend this yourself

1. Add email notifications (e.g. via Flask-Mail) when a new employee is added.
2. Add monthly attendance % to each employee's profile page.
3. Add a "Leave Request" workflow — employee requests leave, admin approves/rejects.
4. Deploy this live on Render or PythonAnywhere so you have a real URL to share.
5. Add unit tests (`pytest`) for the RBAC logic — this is exactly the kind of
   thing a hiring manager likes to see in a portfolio project.
