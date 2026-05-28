from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
import shutil
import os
import bcrypt
from database import db
from models.hospital_model import HospitalCreate,HospitalLogin,BloodRequestCreate
from utils.dependencies import get_current_hospital
from utils.security import create_access_token, hash_password,verify_password
from utils.email_service import send_blood_request_email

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
    existing_hospital = db.hospitals.find_one({"reg_number": hospital.reg_number})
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
    hospital = db.hospitals.find_one({"reg_number": credentials.reg_number})
    
    if not hospital:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid registration number or password.")
    
    
    
    if not verify_password(credentials.password, hospital["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid registration number or password.")
    
    access_token = create_access_token(data={"sub": str(hospital["_id"]), "role": "hospital"})
    
    return {
        "message": "Login successful", 
        "hospital_id": str(hospital["_id"]),
        "access_token": access_token, 
        "token_type": "bearer"
    }

# create blood request endpoint for hospitals
@router.post("/request-blood", status_code=status.HTTP_200_OK)
def create_blood_request(request_data: BloodRequestCreate, current_hospital: dict = Depends(get_current_hospital)):
    """
    A hospital makes a blood request.
    This automatically sends email notifications to eligible donors in the relevant city with the required blood group.
    """
    
    # 🔴 New security measure: Check if the hospital is verified
    # (If not True, send a 403 Forbidden error)
    if current_hospital.get("is_verified") != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Your account has not been verified by administrators yet. Urgent blood requests can only be made by verified hospitals."
        )
    
    # 1. Find matching donors from the database (by City & Blood Group)
    # Only include donors where is_available is True (willing to donate)
    matching_donors = list(db.donors.find({
        "home_location": request_data.city,
        "blood_group": request_data.blood_group,
        "is_available": True
    }))

    # 2. If no matching donors, send a warning response
    if not matching_donors:
        return {
            "status": "warning",
            "message": f"There are currently no donors with blood group {request_data.blood_group} in {request_data.city}."
        }

    # 3. Send an emergency email to every matching donor
    emails_sent_count = 0
    for donor in matching_donors:
        success = send_blood_request_email(
            donor_email=donor["email"],
            donor_name=donor["full_name"],
            hospital_name=current_hospital["name"],  # Name of the logged-in hospital
            blood_group=request_data.blood_group,
            date=request_data.required_date,
            time=request_data.required_time,
            contact=request_data.contact_person
        )
        if success:
            emails_sent_count += 1

    # 4. Save this request as history in the database
    request_dict = request_data.model_dump(mode="json")
    request_dict["hospital_id"] = current_hospital["_id"]
    request_dict["hospital_name"] = current_hospital["name"]
    request_dict["matched_donors_count"] = len(matching_donors)
    request_dict["emails_sent"] = emails_sent_count
    
    db.blood_requests.insert_one(request_dict)

    # 5. Return a success response to the hospital
    return {
        "status": "success",
        "message": f"Success! Emergency messages have been sent to {emails_sent_count} {request_data.blood_group} donors in {request_data.city}."
    }