from datetime import timedelta, datetime
from fastapi import APIRouter, HTTPException, status, Depends
from models.donor_model import DonorCreate, DonorResponse, DonorUpdate, OTPVerify
from database import db
from utils.security import hash_password
from utils.dependencies import get_current_user  # For protected routes (if needed in the future)
# from utils.sms import send_otp_sms, generate_otp  # For sending OTP SMS to donors
# sms වෙනුවට email_service ගෙනෙන්න
from utils.email_service import generate_otp, send_otp_email

# Configure the Router (Prefix and Swagger UI tag)
router = APIRouter(
    prefix="/api/donors",
    tags=["Donor Registration"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_donor(donor: DonorCreate):
    # 1. Check email (same as before)
    existing_user = db.donors.find_one({"email": donor.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="This email address is already registered.")

    donor_dict = donor.model_dump()
    raw_password = donor_dict.pop("password")
    donor_dict["password_hash"] = hash_password(raw_password)

    # 🔴 New addition: Generate OTP and set a 5‑minute expiry time
    otp_code = generate_otp()
    otp_expiry_time = datetime.utcnow() + timedelta(minutes=5)

    donor_dict["otp_code"] = otp_code
    donor_dict["otp_expiry"] = otp_expiry_time

    try:
       # After inserting into the database... (inside the try block)
        result = db.donors.insert_one(donor_dict)
        
        # 🔴 New change: Send an email instead of SMS
        send_otp_email(donor.email, otp_code)
        
        return {
            "message": "Donor registered! Please enter the OTP code sent to your email account.",
            "donor_id": str(result.inserted_id)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.get("/me", response_model=DonorResponse)
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Return the information of the logged‑in donor (protected route).
    """
    # We don't need any complex code here!
    # The dependency (get_current_user) checks the token and returns the user from the database.
    return current_user


# TODO 1: Use the correct HTTP method decorator for UPDATING data.
@router.put("/me", response_model=DonorResponse)
def update_my_profile(
    update_data: DonorUpdate,
    # TODO 2: Inject the dependency function that extracts and verifies the logged-in user's token.
    # 🔍 Hint: Google -> "fastapi Depends"
    current_user: dict = Depends(get_current_user)
):
    """
    Update the information of the logged-in donor.
    """
    # TODO 3: Convert the Pydantic model to a dictionary.
    # CRITICAL: We ONLY want to include fields the user actually sent, not the 'None' values.
    # 🔍 Hint: Google -> "pydantic model_dump exclude_unset"
    update_dict = update_data.model_dump(exclude_unset=True)

    # If no data was sent, return an error
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update."
        )

    # TODO 4: Use the MongoDB operator that modifies specific fields without replacing the entire document.
    # 🔍 Hint: Google -> "mongodb update set operator"
    db.donors.update_one(
        {"_id": current_user["_id"]},
        {"$set": update_dict}
    )

    # Retrieve the updated data from the database and send it to the frontend
    updated_user = db.donors.find_one({"_id": current_user["_id"]})
    updated_user["id"] = str(updated_user["_id"])

    return updated_user


# TODO 5: Use the correct HTTP method decorator for DELETING data.
@router.delete("/me", status_code=status.HTTP_200_OK)
def delete_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Permanently delete the logged-in donor's account from the system (Hard Delete).
    """
    # TODO 6: Call the PyMongo method to delete exactly one document that matches the given query.
    # 🔍 Hint: Google -> "pymongo delete one document"
    result = db.donors.delete.one({"_id": current_user["_id"]})

    # TODO 7: Check the property of the result object to see how many documents were actually deleted.
    # If it's 0, it means the deletion failed.
    # 🔍 Hint: Google -> "pymongo DeleteResult count"
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sorry, an error occurred while deleting the account."
        )

    # Return success message
    return {
        "message": "Your account has been successfully removed from the system.",
        "deleted_id": str(current_user["_id"])
    }


@router.post("/verify-otp", status_code=status.HTTP_200_OK)
def verify_phone_number(data: OTPVerify):
    """
    Verify the phone number by checking the OTP code provided by the user.
    """
    # 1. Find the user by email
    user = db.donors.find_one({"email": data.email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    # 2. Check if already verified
    if user.get("is_phone_verified"):
        return {"message": "This account is already verified."}

    # 3. Check if OTP matches
    if user.get("otp_code") != data.otp_code:
        raise HTTPException(status_code=400, detail="The OTP code you entered is incorrect.")

    # 4. Check if the 5 minutes have expired
    if datetime.utcnow() > user.get("otp_expiry", datetime.utcnow()):
        raise HTTPException(status_code=400, detail="The OTP code has expired. Please request a new code.")

    # 5. If everything is correct, set is_phone_verified = True in the database and remove OTP data
    # db.donors.update_one(
    #     {"_id": user["_id"]},
    #     {
    #         "$set": {"is_phone_verified": True},
    #         "$unset": {"otp_code": "", "otp_expiry": ""}  # Remove for security
    #     }
    # )

    # return {"message": "Phone number successfully verified!"}
    
    # 5. If everything is correct, set is_email_verified = True in the database
    db.donors.update_one(
        {"_id": user["_id"]},
        {
            "$set": {"is_email_verified": True},
            "$unset": {"otp_code": "", "otp_expiry": ""}
        }
    )

    return {"message": "Email address successfully verified!"}