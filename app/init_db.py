
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine

# Import all existing models
from app.models.user import User
from app.models.room import Room
from app.models.guest import Guest
from app.models.booking import Booking
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.staff import Staff

# Import RBAC models
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import role_permissions


# --------------------------------------------------
# 1. CREATE DATABASE TABLES
# --------------------------------------------------

def create_tables():
    print("\nCreating database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


# --------------------------------------------------
# 2. SAFE DATABASE MIGRATION
# --------------------------------------------------

def migrate_user_role_column():
    print("\nChecking users.role_id column...")

    with engine.begin() as connection:

        # Add role_id only if it does not already exist.
        connection.execute(
            text("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS role_id INTEGER
            """)
        )

        # Add foreign key only if it does not already exist.
        connection.execute(
            text("""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1
                        FROM pg_constraint
                        WHERE conname = 'fk_users_role_id'
                    ) THEN
                        ALTER TABLE users
                        ADD CONSTRAINT fk_users_role_id
                        FOREIGN KEY (role_id)
                        REFERENCES roles(id)
                        ON DELETE SET NULL;
                    END IF;
                END
                $$;
            """)
        )

    print("users.role_id migration completed!")


# --------------------------------------------------
# 3. DEFAULT ROLES
# --------------------------------------------------

DEFAULT_ROLES = {
    "Admin": "Full system administration access",
    "Manager": "Hotel operations and management access",
    "Receptionist": "Guest, booking and front desk operations",
    "Accountant": "Invoice and payment management",
    "Housekeeping": "Room-related operational access",
    "Staff": "Basic hotel staff access"
}


# --------------------------------------------------
# 4. DEFAULT PERMISSIONS
# --------------------------------------------------

DEFAULT_PERMISSIONS = {
    "rooms.create": ("rooms", "Create rooms"),
    "rooms.view": ("rooms", "View rooms"),
    "rooms.update": ("rooms", "Update rooms"),
    "rooms.delete": ("rooms", "Delete rooms"),
    "rooms.manage": ("rooms", "Manage room availability"),

    "guests.create": ("guests", "Create guests"),
    "guests.view": ("guests", "View guests"),
    "guests.update": ("guests", "Update guests"),
    "guests.delete": ("guests", "Delete guests"),

    "bookings.create": ("bookings", "Create bookings"),
    "bookings.view": ("bookings", "View bookings"),
    "bookings.update": ("bookings", "Update bookings"),
    "bookings.manage": ("bookings", "Manage booking status"),
    "bookings.cancel": ("bookings", "Cancel bookings"),

    "invoices.create": ("invoices", "Create invoices"),
    "invoices.view": ("invoices", "View invoices"),

    "payments.create": ("payments", "Create payments"),
    "payments.view": ("payments", "View payments"),
    "payments.manage": ("payments", "Manage payment status"),

    "staff.create": ("staff", "Create staff members"),
    "staff.view": ("staff", "View staff members"),
    "staff.update": ("staff", "Update staff details"),
    "staff.manage": ("staff", "Activate or deactivate staff")
}


# --------------------------------------------------
# 5. ROLE-PERMISSION MAPPING
# --------------------------------------------------

ROLE_PERMISSIONS = {

    "Admin": list(DEFAULT_PERMISSIONS.keys()),

    "Manager": [
        "rooms.create",
        "rooms.view",
        "rooms.update",
        "rooms.manage",

        "guests.create",
        "guests.view",
        "guests.update",

        "bookings.create",
        "bookings.view",
        "bookings.update",
        "bookings.manage",
        "bookings.cancel",

        "invoices.create",
        "invoices.view",

        "payments.create",
        "payments.view",
        "payments.manage",

        "staff.create",
        "staff.view",
        "staff.update",
        "staff.manage"
    ],

    "Receptionist": [
        "rooms.view",
        "guests.create",
        "guests.view",
        "guests.update",
        "bookings.create",
        "bookings.view",
        "bookings.update",
        "bookings.cancel",
        "invoices.create",
        "invoices.view",
        "payments.create",
        "payments.view"
    ],

    "Accountant": [
        "invoices.create",
        "invoices.view",
        "payments.create",
        "payments.view",
        "payments.manage",
        "bookings.view",
        "guests.view"
    ],

    "Housekeeping": [
        "rooms.view",
        "rooms.manage"
    ],

    "Staff": [
        "rooms.view",
        "guests.view",
        "bookings.view"
    ]
}


# --------------------------------------------------
# 6. SEED ROLES AND PERMISSIONS
# --------------------------------------------------

def seed_roles_and_permissions():

    print("\nSeeding roles and permissions...")

    db = Session(bind=engine)

    try:

        # Create roles if they do not exist.
        roles = {}

        for role_name, description in DEFAULT_ROLES.items():

            role = db.query(Role).filter(
                Role.role_name.ilike(role_name)
            ).first()

            if not role:
                role = Role(
                    role_name=role_name,
                    description=description,
                    is_active=True
                )

                db.add(role)
                db.flush()

                print(f"Created role: {role_name}")

            roles[role_name] = role

        # Create permissions if they do not exist.
        permissions = {}

        for permission_name, details in DEFAULT_PERMISSIONS.items():

            module_name, description = details

            permission = db.query(Permission).filter(
                Permission.permission_name == permission_name
            ).first()

            if not permission:
                permission = Permission(
                    permission_name=permission_name,
                    module_name=module_name,
                    description=description,
                    is_active=True
                )

                db.add(permission)
                db.flush()

                print(f"Created permission: {permission_name}")

            permissions[permission_name] = permission

        # Assign permissions to roles.
        for role_name, permission_names in ROLE_PERMISSIONS.items():

            role = roles[role_name]

            for permission_name in permission_names:

                permission = permissions[permission_name]

                if permission not in role.permissions:
                    role.permissions.append(permission)

        db.commit()

        print("\nRoles and permissions seeded successfully!")

    except Exception:
        db.rollback()
        print("Error while seeding roles and permissions.")
        raise

    finally:
        db.close()


# --------------------------------------------------
# 7. INITIALIZE DATABASE
# --------------------------------------------------

if __name__ == "__main__":

    create_tables()

    migrate_user_role_column()

    seed_roles_and_permissions()

    print("\n====================================")
    print("HOTEL MANAGEMENT DATABASE READY")
    print("====================================")
