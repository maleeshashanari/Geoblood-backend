from fastapi import APIRouter, HTTPException, status
from models.auth_model import LoginRequest, TokenResponse
from database import db
from utils.security import verify_password, create_access_token

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication (Login)"]
)

@router.post("/login", response_model=TokenResponse)
def login_user(credentials: LoginRequest):
    """
    Authenticate a user (Donor, Hospital, or Admin) and return a JWT token.
    """
    # 1. Find the user by email in the database
    user = db.donors.find_one({"email": credentials.email})
    
    # If not found in donors, you can later check in 'hospitals' or 'admins' collections
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password." # Never specify which one is wrong (Security Rule)
        )
        
    # 2. Verify the password
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
        
    # 3. If valid, create JWT Token
    # We store their ID and Role inside the token
    token_data = {
        "sub": str(user["_id"]), 
        "role": user.get("role", "donor")
    }
    
    token = create_access_token(data=token_data)
    
    # 4. Return the Token and basic info to the frontend
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(user["_id"]),
        "role": user.get("role", "donor")
    }