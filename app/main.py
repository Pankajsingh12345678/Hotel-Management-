
from fastapi import FastAPI

from app.routers import (
    rooms,
    auth,
    guests,
    bookings,
    invoices,
    payments,
    staff,
    roles,
    permissions,
    role_permissions,
    user_roles
)

app = FastAPI(
    title="Hotel Management System",
    description="Backend API for Hotel Management System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to Hotel Management API"}


app.include_router(rooms.router)
app.include_router(auth.router)
app.include_router(guests.router)
app.include_router(bookings.router)
app.include_router(invoices.router)
app.include_router(payments.router)
app.include_router(staff.router)
app.include_router(roles.router)
app.include_router(permissions.router)
app.include_router(role_permissions.router)
app.include_router(user_roles.router)
