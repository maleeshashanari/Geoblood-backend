from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class HospitalCreate(BaseModel):
    """Data required when registering a hospital"""
    
    name: str = Field(..., description="Name of the hospital (e.g., Kandy General Hospital)")
    email: EmailStr = Field(..., description="Official email address")
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long")
    contact_number: str = Field(..., description="Hospital's phone number")
    
    city: str = Field(..., description="City where the hospital is located")
    district: str = Field(..., description="District")
    
    # 🔴 Newly added part: Document verifying the hospital
    verification_doc_url: str = Field(..., description="URL of the document verifying the registration")
    
    # This is initially False; an admin will set it to True
    is_verified: bool = Field(default=False, description="Whether the hospital has been verified by the system")
    
    created_at: Optional[str] = Field(default=None, description="Timestamp when the hospital was registered")