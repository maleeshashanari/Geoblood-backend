import bcrypt
# TODO 1: Import the 'jwt' library (PyJWT).
# 🔍 Hint: Google -> "python how to import jwt"
import ________
import os
from datetime import datetime, ________
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# TODO 2: Use the 'os' module to get the "JWT_SECRET_KEY" from the .env file.
# If it's not found, use "fallback_secret_key" as a default.
# 🔍 Hint: Google -> "python os.getenv default value"
SECRET_KEY = os.________("JWT_SECRET_KEY", "fallback_secret_key")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # Token is valid for 7 days


def hash_password(password: str) -> str:
    """
    Takes a plain text password and converts it into a securely hashed string.
    """
    # 1. Convert the password string into bytes
    pwd_bytes = password.encode('utf-8')
    
    # TODO 3: Generate a secure, random "salt" using bcrypt.
    # 🔍 Hint: Google -> "bcrypt generate salt python"
    salt = bcrypt.________()
    
    # TODO 4: Hash the password bytes using the generated salt.
    # 🔍 Hint: Google -> "bcrypt hashpw python"
    hashed_password = bcrypt.________(pwd_bytes, salt)
    
    # 3. Decode back to string so it can be easily saved in MongoDB
    return hashed_password.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify if the provided plain password matches the hashed password in the Database.
    """
    plain_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    
    # TODO 5: Use bcrypt to check if the plain password matches the hashed one.
    # It should return True if they match, or False if they don't.
    # 🔍 Hint: Google -> "bcrypt checkpw python"
    return bcrypt.________(plain_bytes, hashed_bytes)


def create_access_token(data: dict) -> str:
    """
    Generate a JSON Web Token (JWT) so the user stays logged in without needing 
    to enter their password for every request.
    """
    to_encode = data.copy()
    
    # TODO 6: Calculate the exact expiration time by adding the minutes to the current time.
    # 🔍 Hint: Google -> "python datetime add minutes timedelta"
    expire = datetime.utcnow() + ________(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # TODO 7: Generate the final encoded JWT token.
    # You need to pass the payload (to_encode), the SECRET_KEY, and the ALGORITHM.
    # 🔍 Hint: Google -> "pyjwt encode example"
    encoded_jwt = jwt.________(________, ________, algorithm=________)
    
    return encoded_jwt