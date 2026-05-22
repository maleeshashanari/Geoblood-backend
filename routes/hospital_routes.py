from fastapi import APIRouter, HTTPException, status, UploadFile, File
import shutil
import os
import bcrypt
from database import db
from models.hospital_model import HospitalCreate,HospitalLogin
from utils.security import hash_password

router = APIRouter(prefix="/api/hospitals", tags=["Hospitals"])

UPLOAD_DIR = "uploads/hospitals"

@router.post("/upload_document", status_code=status.HTTP_201_CREATED)
async def upload_verification_document(file: UploadFile = File(...)):
    allow_extensions = [".pdf", ".jpg", ".jpeg", ".png"]
    if not any(file.filename.endswith(ext) for ext in allow_extensions):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file type. Allowed types: PDF, JPG, JPEG, PNG.")
    
    try:
        # Create upload directory if it doesn't exist
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        
        file_extension = file.filename.split(".")[-1]
        unique_filename = f"{file.filename.split('.')[0]}_{bcrypt.gensalt().decode('utf-8')}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        file_url = f"/static/hospitals/{unique_filename}"
        return {"message": "File uploaded successfully", "document_url": file_url}    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"File upload failed: {str(e)}")
    
    
    
    # Hospital registration endpoint
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_hospital(hospital: HospitalCreate):
    
    # check if hospital with same registration number already exists
    existing_hospital = db.hospitals.find_one({"req_number": hospital.req_number})
    if existing_hospital:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Hospital with this registration number already exists.")
    
    try:
        password_bytes = hospital.password.encode('utf-8')
        hashed_password = hash_password(hospital.password)
        
        hospital_dict = hospital.model_dump()
        hospital_dict.pop("password")  # Remove raw password
        hospital_dict["password_hash"] = hashed_password
        result = db.hospitals.insert_one(hospital_dict)
        
        return {"message": "Hospital registered successfully", "hospital_id": str(result.inserted_id)}
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Database error: {str(e)}")
    

# create login endpoint for hospitals
@router.post("/login")
def login_hospital(credentials: HospitalLogin):
    hospital = db.hospitals.find_one({"req_number": credentials.req_number})
    if not hospital:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid registration number or password.")
    
    if not bcrypt.checkpw(credentials.password.encode('utf-8'), hospital["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid registration number or password.")
    
    return {"message": "Login successful", "hospital_id": str(hospital["_id"])}    