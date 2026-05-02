from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm # <--- අලුතින් ගෙනාපු එක
from models.auth_model import TokenResponse
from database import db
from utils.security import verify_password, create_access_token

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication (Login)"]
)

# මෙතන credentials වලට ගන්නේ OAuth2PasswordRequestForm කියන එක
@router.post("/login", response_model=TokenResponse)
def login_user(credentials: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticate a user and return a JWT token (Using OAuth2 Form Data).
    """
    # 1. Swagger UI එකෙන් එවන්නේ 'username' කියලා වුණාට, අපි ඒක අපේ 'email' එක විදියට සලකනවා
    user = db.donors.find_one({"email": credentials.username})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
        
    # 2. Verify the password
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
        
    # 3. Create JWT Token
    token_data = {
        "sub": str(user["_id"]), 
        "role": user.get("role", "donor")
    }
    
    token = create_access_token(data=token_data)
    
    # 4. Return the Token
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(user["_id"]),
        "role": user.get("role", "donor")
    }