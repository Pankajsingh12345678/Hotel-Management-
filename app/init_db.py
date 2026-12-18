
from app.database import Base, engine

# Existing models
from app.models.user import User
from app.models.room import Room
from app.models.guest import Guest
from app.models.booking import Booking
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.staff import Staff

# Role and Permission models
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import role_permissions


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("All database tables created successfully!")
