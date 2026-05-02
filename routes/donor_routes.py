from fastapi import APIRouter, HTTPException, status, Depends
from models.donor_model import DonorCreate, DonorResponse, DonorUpdate
from database import db
from utils.security import hash_password
from utils.dependencies import get_current_user # For protected routes (if needed in the future)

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
        
        


@router.get("/me", response_model=DonorResponse)
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Login වී ඇති දායකයාගේ (Donor) තොරතුරු ලබා දීම (Protected Route).
    """
    # මෙතන අපිට මොකුත් ලොකු කෝඩ් එකක් ලියන්න ඕන නෑ!
    # Dependency එකෙන් (get_current_user) Token එක check කරලා, 
    # database එකෙන් user ව අරන් කෙලින්ම 'current_user' එකට දෙනවා.
    return current_user        


@router.put("/me", response_model=DonorResponse)
def update_my_profile(
    update_data: DonorUpdate, 
    current_user: dict = Depends(get_current_user)
):
    """
    Update the information of the logged-in donor.
    """
    # 1. Extract only the data sent by the frontend (exclude_unset=True)
    # This prevents fields not sent by the user from being set to 'None' in the database.
    update_dict = update_data.model_dump(exclude_unset=True)

    # 2. If no data was sent, return an error
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update."
        )

    # 3. Update only the relevant user's data in MongoDB ($set)
    # current_user["_id"] ensures we target exactly this user.
    db.donors.update_one(
        {"_id": current_user["_id"]},
        {"$set": update_dict}
    )

    # 4. Retrieve the updated data from the database and send it to the frontend
    updated_user = db.donors.find_one({"_id": current_user["_id"]})
    updated_user["id"] = str(updated_user["_id"])
    
    return updated_user


@router.delete("/me", status_code=status.HTTP_200_OK)
def delete_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Permanently delete the logged-in donor's account from the system (Hard Delete).
    """
    # 1. Completely delete the relevant user's document from MongoDB
    result = db.donors.delete_one({"_id": current_user["_id"]})

    # 2. Check if the deletion was successful
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sorry, an error occurred while deleting the account."
        )

    # 3. Return success message
    return {
        "message": "Your account has been successfully removed from the system.",
        "deleted_id": str(current_user["_id"])
    }