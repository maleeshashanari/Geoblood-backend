import bcrypt
import jwt
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback_secret_key")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # Token is valid for 7 days


def hash_password(password: str) -> str:
    """
    Takes a plain text password and converts it into a securely hashed string.
    """
    # 1. Convert the password string into bytes
    pwd_bytes = password.encode('utf-8')
    
    
    salt = bcrypt.gensalt()
    
    
    hashed_password = bcrypt.hashpw(pwd_bytes, salt)
    
    # 3. Decode back to string so it can be easily saved in MongoDB
    return hashed_password.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify if the provided plain password matches the hashed password in the Database.
    """
    plain_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    
    
    return bcrypt.checkpw(plain_bytes, hashed_bytes)


def create_access_token(data: dict) -> str:
    """
    Generate a JSON Web Token (JWT) so the user stays logged in without needing 
    to enter their password for every request.
    """
    to_encode = data.copy()
    
   
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt