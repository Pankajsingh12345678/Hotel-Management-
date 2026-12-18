
from fastapi import FastAPI

from app.routers import rooms, auth, guests


app = FastAPI(
    title="Hotel Management System",
    description="Backend API for Hotel Management System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Hotel Management API"
    }


# Register API routers

app.include_router(rooms.router)
app.include_router(auth.router)
app.include_router(guests.router)
