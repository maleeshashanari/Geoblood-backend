from fastapi import APIRouter, HTTPException, status
from models.donor_model import DonorCreate
from database import db
from utils.security import hash_password

# Configure the Router (Prefix and Swagger UI tag)
router = APIRouter(
    prefix="/api/donors",
    tags=["Donor Registration"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_donor(donor: DonorCreate):
    """
    Register a new blood donor in the system.
    """
    # 1. Check if a user with this email already exists in the database
    existing_user = db.donors.find_one({"email": donor.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="This email address is already registered."
        )

    # 2. Convert the Pydantic model to a Python dictionary
    donor_dict = donor.model_dump() 

    # 3. Hash the raw password, remove the raw one, and store the hash
    raw_password = donor_dict.pop("password")
    donor_dict["password_hash"] = hash_password(raw_password)
    
    # Note: We do NOT hash the phone_number because the backend needs 
    # the actual number to send SMS alerts via Twilio later.

    try:
        # 4. Insert the processed data into the 'donors' collection
        result = db.donors.insert_one(donor_dict)
        
        # 5. Return a success response to the frontend client
        return {
            "message": "Donor registered successfully!",
            "donor_id": str(result.inserted_id)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Database error occurred: {str(e)}"
        )