
from app.database import Base, engine

# Import all models
from app.models.user import User
from app.models.room import Room
from app.models.guest import Guest
from app.models.booking import Booking

print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("All database tables created successfully!")
