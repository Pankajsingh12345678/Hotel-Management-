
from app.database import Base, engine

from app.models.user import User
from app.models.room import Room
from app.models.guest import Guest
from app.models.booking import Booking
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.staff import Staff


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("All database tables created successfully!")
