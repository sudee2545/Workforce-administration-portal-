"""
seed_data.py
------------
Run this ONCE to set up the database:
    python seed_data.py

It will:
1. Create all database tables (if they don't exist)
2. Create a default admin login (admin / admin123)
3. Add sample departments relevant to Workforce-administration-portal (a motors/automation dealer)
4. Add a few sample employees so the dashboard isn't empty
"""

from datetime import date
from app import create_app, db
from app.models import User, Department, Employee

app = create_app()

with app.app_context():
    db.create_all()

    # --- Create admin user (only if it doesn't already exist) ---
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)
        print("✅ Created default admin user (admin / Admin@123)")
    else:
        print("ℹ️  Admin user already exists, skipping.")

    # --- Create a sample HR Viewer (read-only) account for the demo ---
    if not User.query.filter_by(username="hr_viewer").first():
        viewer = User(username="hr_viewer", role="hr_viewer")
        viewer.set_password("Viewer@123")
        db.session.add(viewer)
        print("✅ Created HR Viewer demo user (hr_viewer / Viewer@123)")
    else:
        print("ℹ️  hr_viewer user already exists, skipping.")

    # --- Create departments relevant to Workforce's business ---
    department_names = ["Sales", "Service & Support", "Accounts", "Store & Logistics", "Administration"]
    dept_objects = {}

    for dept_name in department_names:
        existing = Department.query.filter_by(name=dept_name).first()
        if existing:
            dept_objects[dept_name] = existing
        else:
            new_dept = Department(name=dept_name)
            db.session.add(new_dept)
            dept_objects[dept_name] = new_dept

    db.session.commit()
    print(f"✅ Departments ready: {', '.join(department_names)}")

    # --- Sample employees (only added if the table is currently empty) ---
    if Employee.query.count() == 0:
        sample_employees = [
            Employee(
                name="Girish Kumar",
                email="Girish.kumar@Workforce.in",
                phone="9880000333",
                designation="Sales Executive",
                department_id=dept_objects["Sales"].id,
                salary=100000,
                date_of_joining=date(2022, 6, 1),
                status="Active",
            ),
            Employee(
                name="Dhanvi Nair",
                email="Dhanvi.nair@Workforce.in",
                phone="9880000016",
                designation="Service Engineer",
                department_id=dept_objects["Service & Support"].id,
                salary=600000,
                date_of_joining=date(2021, 3, 15),
                status="Active",
            ),
            Employee(
                name="Karthik Rao",
                email="Karthik.rao@Workforce.in",
                phone="9880000017",
                designation="Accountant",
                department_id=dept_objects["Accounts"].id,
                salary=350000,
                date_of_joining=date(2020, 11, 20),
                status="Active",
            ),
        ]
        db.session.add_all(sample_employees)
        db.session.commit()
        print("✅ Added 3 sample employees.")
    else:
        print("ℹ️  Employees already exist, skipping sample data.")

    print("\n🎉 Database setup complete! Run 'python run.py' to start the portal.")
