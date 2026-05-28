from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from bson import ObjectId
from database import db
from utils.security import SECRET_KEY, ALGORITHM

# Gateway to capture the token sent by the frontend
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Verifies the token and, if valid, returns the corresponding user data from the database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="You do not have permission to view this information (Invalid Token)",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 1. Decode the token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            raise credentials_exception
            
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired. Please log in again.")
    except jwt.PyJWTError:
        raise credentials_exception

    # 2. Find the user in the database (convert to MongoDB ObjectId and search)
    user = db.donors.find_one({"_id": ObjectId(user_id)})
    
    if user is None:
        raise credentials_exception
        
    # Convert the database _id (ObjectId object) to a string to match the model
    user["id"] = str(user["_id"])
    
    return user


def get_current_hospital(token: str = Depends(oauth2_scheme)):
    """Verify the token and retrieve the logged-in hospital"""
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token has expired or is invalid. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 1. Decode the token and extract the ID (sub) inside it
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        hospital_id: str = payload.get("sub")
        
        if hospital_id is None:
            raise credentials_exception
            
    except jwt.PyJWTError:
        raise credentials_exception
        
    # 2. Find the corresponding hospital from the database (using ObjectId)
    hospital = db.hospitals.find_one({"_id": ObjectId(hospital_id)})
    
    if hospital is None:
        raise credentials_exception
        
    # 3. Return the hospital data
    return hospital