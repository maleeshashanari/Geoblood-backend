from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import datetime


class HospitalCreate(BaseModel):
    """Data required when registering a hospital"""
    
    name: str = Field(..., description="Name of the hospital")
    reg_number : str = Field(...,max_length=20, description="Ministry of Health or PHSRC registration number (e.g. PHSRC/PH/123)")
    password: str = Field(..., min_length=8, description="Password for hospital account")
    contact_number: str = Field(..., max_length=15, description="Contact number of the hospital")
    contact_email: Optional[EmailStr] = Field(..., description="Contact email of the hospital")
    
    city: str = Field(..., description="City where the hospital is located")
    district: str = Field(..., description="District where the hospital is located")
    
    verification_document_url: str = Field(description="URL or path to the hospital's verification document")
    is_verified: bool = Field(default=False, description="Indicates whether the hospital has been verified by the admin")
    
    created_at: Optional[str] = Field(default=datetime.datetime.now(), description="Timestamp when the hospital was registered")
    updated_at: Optional[str] = Field(default=datetime.datetime.now(), description="Timestamp when the hospital information was last updated")

# hospital login part
class HospitalLogin(BaseModel):
    reg_number: str = Field(..., description="Registration number of the hospital")
    password: str = Field(..., description="Password for hospital account")
    
 # blood request model
class BloodRequestCreate(BaseModel):  
    blood_group: str = Field(..., description="Blood group needed (e.g. A+, O-)")
    city: str = Field(..., description="City where the blood is needed")
    required_date : datetime.date= Field(..., description="Date when the blood is needed")
    required_time : datetime.time = Field(..., description="Time when the blood is needed")
    urgency: str = Field(default="High", description="Urgency level of the request (e.g. High, Medium, Low)")
    contact_person: str = Field(..., description='Name of the contact person for this request/Number')