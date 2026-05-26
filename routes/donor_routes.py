from datetime import timedelta, datetime
from fastapi import APIRouter, HTTPException, status, Depends
from models.donor_model import DonorCreate, DonorResponse, DonorUpdate, OTPVerify, PasswordChangeRequest
from database import db
from utils.security import hash_password,verify_password
from utils.dependencies import get_current_user  # For protected routes (if needed in the future)
# from utils.sms import send_otp_sms, generate_otp  # For sending OTP SMS to donors

from utils.email_service import generate_otp, send_otp_email,send_password_change_email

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



@router.put("/me", response_model=DonorResponse)
def update_my_profile(
    update_data: DonorUpdate,

    current_user: dict = Depends(get_current_user)
):
    """
    Update the information of the logged-in donor.
    """

    update_dict = update_data.model_dump(exclude_unset=True)

    # If no data was sent, return an error
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update."
        )

    db.donors.update_one(
        {"_id": current_user["_id"]},
        {"$set": update_dict}
    )

    # Retrieve the updated data from the database and send it to the frontend
    updated_user = db.donors.find_one({"_id": current_user["_id"]})
    updated_user["id"] = str(updated_user["_id"])

    return updated_user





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


    
    # 5. If everything is correct, set is_email_verified = True in the database
    db.donors.update_one(
        {"_id": user["_id"]},
        {
            "$set": {"is_email_verified": True},
            "$unset": {"otp_code": "", "otp_expiry": ""}
        }
    )

    return {"message": "Email address successfully verified!"}


# donor delete function (hard delete)
@router.delete("/hard-delete", status_code=status.HTTP_200_OK)
def hard_delete_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Permanently delete the logged-in donor's account from the system.
    """
    result = db.donors.delete_one(
        {"_id": current_user["_id"]}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sorry, an error occurred while deleting the account."
        )

    return {
        "message": "Your account has been permanently deleted from the system.",
        "hard_deleted_id": str(current_user["_id"])
    }
    
    # donor soft delete function (set is_active to False instead of deleting the document)
@router.delete("/soft-delete", status_code=status.HTTP_200_OK)
def soft_delete_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Soft delete the logged-in donor's account by setting is_active to False.
    This way, the account can be reactivated later if needed.
    """
    result = db.donors.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"is_active": False}}
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sorry, an error occurred while deactivating the account."
        )

    return {
        "message": "Your account has been deactivated. You can reactivate it by logging in again.",
        "soft_deleted_id": str(current_user["_id"])
    }
    
    
    # donor password change request function
@router.post("/me/request-password-change", status_code=status.HTTP_200_OK)
def request_password_change_otp(current_user: dict = Depends(get_current_user)):
    """Send an OTP to the email before changing the password"""
    
    # 1. Generate an OTP
    new_otp = generate_otp()
    
    # 2. Temporarily save it in the user's document in the database
    db.donors.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"password_reset_otp": new_otp}}
    )
    
    # 3. Send the OTP to the user's email
    email_sent = send_otp_email(current_user["email"], new_otp)
    
    if not email_sent:
        raise HTTPException(status_code=500, detail="Failed to send the OTP email.")
        
    return {"message": "The OTP code has been sent to your email address."}


# donor password change function    
@router.post("/me/change-password", status_code=status.HTTP_200_OK)
def change_my_password(data: PasswordChangeRequest, current_user: dict = Depends(get_current_user)):
  
    """
    Change the password of the logged-in donor after verifying the OTP and old password.
    """
    # 1. Check if the OTP matches
    if current_user.get("password_reset_otp") != data.otp_code:
        raise HTTPException(status_code=400, detail="The OTP code you entered is incorrect.")
    
    # 2. Check if the old password is correct
    if not verify_password(data.old_password, current_user.get("password_hash")):
        raise HTTPException(status_code=400, detail="The old password you entered is incorrect.")
    
    # 3. If everything is correct, update the password in the database and remove the temporary OTP
    new_password_hash = hash_password(data.new_password)
    
    db.donors.update_one(
        {"_id": current_user["_id"]},
        {
            "$set": {"password_hash": new_password_hash},
            "$unset": {"password_reset_otp": ""}
        }
    )
    send_password_change_email(current_user["email"])
    return {"message": "Your password has been successfully changed!"}