"""
models.py
Pydantic schemas for all API request and response bodies.
"""

from pydantic import BaseModel, Field
from typing import Optional


class AlumniCreate(BaseModel):
    alumni_id: Optional[str] = None
    name: str
    graduation_year: int = Field(..., ge=1990, le=2024)
    industry: str
    company: str
    job_title: str
    job_level: int = Field(..., ge=1, le=9)
    city: str
    latitude: float
    longitude: float
    years_since_graduation: int
    engagement_score: float = Field(..., ge=0.0, le=1.0)
    mentorship_hours: float = Field(..., ge=0.0, le=100.0)
    volunteer_activity: float = Field(..., ge=0.0, le=50.0)
    donation_history: float = Field(..., ge=0.0, le=10.0)
    linkedin_profile_url: Optional[str] = None
    benefactor_label: Optional[int] = None


class PredictRequest(BaseModel):
    years_since_graduation: int
    job_level: int = Field(..., ge=1, le=9)
    engagement_score: float = Field(..., ge=0.0, le=1.0)
    mentorship_hours: float = Field(..., ge=0.0, le=100.0)
    volunteer_activity: float = Field(..., ge=0.0, le=50.0)
    donation_history: float = Field(..., ge=0.0, le=10.0)


class LinkedInPostImport(BaseModel):
    alumni_name: str
    company: str
    linkedin_post_url: str
    post_text: str


class CareerUpdate(BaseModel):
    name: str
    company: str
    job_title: str
    location: str
    hiring: bool = False
    internships_available: bool = False


class ProfileUpdate(BaseModel):
    alumni_id: str
    company: Optional[str] = None
    job_title: Optional[str] = None
    city: Optional[str] = None
    engagement_score: Optional[float] = None
    mentorship_hours: Optional[float] = None
    volunteer_activity: Optional[float] = None
    donation_history: Optional[float] = None
