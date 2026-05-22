from fastapi import FastAPI
from database import db # Ensure the database connection is established at startup
from routes import hospital_routes, test_routes , donor_routes, auth_routes # අර හදපු රවුටර් එක ගේනවා
import os
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="GeoBlood API",
    description="Backend API for Smart Blood Donor Matching System",
    version="1.0.0"
)

os.makedirs("uploads/hospitals", exist_ok=True)

# Router එක ප්‍රධාන ඇප් එකට සම්බන්ඳ කිරීම
app.include_router(test_routes.router)
app.include_router(donor_routes.router)
app.include_router(auth_routes.router)
app.include_router(hospital_routes.router)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
def read_root():
    return {"message": "Welcome to GeoBlood API!"}