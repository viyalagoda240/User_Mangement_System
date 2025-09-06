from app import app, db
from models import Role, Title, Department, User
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        # Clear and create tables
        db.drop_all()
        db.create_all()

        # Add Roles
        roles = ['Student', 'Lecturer', 'Administrator', 'Non-Academic Staff', 'Visitor/External', 'Other']
        for r in roles:
            db.session.add(Role(role=r))

        # Add Titles
        titles = ['Mr.', 'Mrs.', 'Miss', 'Dr.', 'Prof.']
        for t in titles:
            db.session.add(Title(title=t))

        # Add Departments
        departments = ['Computer Science', 'Electrical Engineering', 'Faculty of Engineering', 'Mathematics', 'Administration']
        for d in departments:
            db.session.add(Department(department=d))

        # Commit Roles, Titles, Departments first
        db.session.commit()

        # Get the administrator role
        admin_role = Role.query.filter_by(role='Administrator').first()
        
        # Add a default admin user using the new set_password method
        admin = User(
            fullName="System Admin",
            nameWithInitials="S. Admin",
            registrationNo="ADMIN-001",
            email="admin@university.edu",
            telNo="0770000000",
            role_id=admin_role.role_id,
            userStatus=1,
            accessStatus='Approved'
        )
        admin.set_password("adminpassword")  # Use the new method
        db.session.add(admin)
        
        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()