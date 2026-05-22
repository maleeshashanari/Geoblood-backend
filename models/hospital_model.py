from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class HospitalCreate(BaseModel):
    """Data required when registering a hospital"""
    
    name: str = Field(..., description="Name of the hospital")
    req_number : str = Field(...,max_length=20, description="Ministry of Health or PHSRC registration number (e.g. PHSRC/PH/123)")
    password: str = Field(..., min_length=8, description="Password for hospital account")
    contact_number: str = Field(..., max_length=15, description="Contact number of the hospital")
    contact_email: Optional[EmailStr] = Field(..., description="Contact email of the hospital")
    
    city: str = Field(..., description="City where the hospital is located")
    district: str = Field(..., description="District where the hospital is located")
    
    verification_document_url: str = Field(description="URL or path to the hospital's verification document")
    is_verified: bool = Field(default=False, description="Indicates whether the hospital has been verified by the admin")
    
    created_at: Optional[str] = Field(default=None, description="Timestamp when the hospital was registered")
    updated_at: Optional[str] = Field(default=None, description="Timestamp when the hospital information was last updated")
