from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    """
    Model for validating incoming login credentials.
    """
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """
    Model for the successful login response.
    """
    access_token: str
    token_type: str = "bearer"
    user_id: str
    role: str