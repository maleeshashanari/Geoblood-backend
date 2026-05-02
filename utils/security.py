import bcrypt
import jwt
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

# .env ෆයිල් එකේ තියෙන දත්ත කියවීම
load_dotenv()


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback_secret_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # Token එක දවස් 7ක් වලංගුයි (විනාඩි වලින්)


def hash_password(password: str) -> str:
    """
    සාමාන්‍ය මුරපදයක් ලබාගෙන එය hashed මුරපදයක් බවට පත් කරයි (passlib නොමැතිව).
    """
    # 1. Password එක bytes බවට පත් කිරීම
    pwd_bytes = password.encode('utf-8')
    
    # 2. අහඹු Salt එකක් සාදා මුරපදය Hash කිරීම
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(pwd_bytes, salt)
    
    # 3. Database එකේ Save කරන්න පහසු වීමට නැවත String එකක් බවට පත් කිරීම
    return hashed_password.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify if the provided plain password matches the hashed password in DB.
    """
    # Convert both to bytes before checking
    plain_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(plain_bytes, hashed_bytes)


def create_access_token(data: dict) -> str:
    """
    Generate a JSON Web Token (JWT) with an expiration time.
    """
    to_encode = data.copy()
    
    # Set expiration time
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # Generate the token using the secret key
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt