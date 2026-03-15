"""
main.py
FastAPI application — Circle of Good backend (Supabase edition).
Run: uvicorn backend.main:app --reload
"""

import uuid
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.models import (
    AlumniCreate, PredictRequest, LinkedInPostImport,
    CareerUpdate, ProfileUpdate,
)
from backend import database as db
from backend.ml_model import predict_benefactor, calculate_impact_score
from backend.opportunity_detector import (
    build_opportunity_from_post,
    build_opportunity_from_career_update,
)

app = FastAPI(
    title="Circle of Good API",
    description="Alumni Beneficiary → Benefactor Prediction Platform (Supabase)",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class LoginData(BaseModel):
    email: str
    password: str


@app.post("/login")
def login(data: LoginData):
    
    # Simple demo login
    if data.email == "admin@example.com" and data.password == "admin123":
        return {"access_token": "demo-token"}

    return {"error": "Invalid credentials"}



# ── Alumni endpoints ────────────────────────────────────────────────────────

@app.post("/add_alumni", summary="Register a new alumni")
def add_alumni(payload: AlumniCreate):
    record = payload.dict()
    if not record.get("alumni_id"):
        record["alumni_id"] = f"ALM{uuid.uuid4().hex[:6].upper()}"
    record["impact_score"] = calculate_impact_score(record)
    return db.add_alumni(record)


@app.get("/alumni_list", summary="List alumni with pagination")
def alumni_list(skip: int = 0, limit: int = 50):
    alumni = db.get_all_alumni(skip=skip, limit=limit)
    total = db.count_alumni()
    return {"total": total, "alumni": alumni}


@app.post("/predict_benefactor", summary="Predict benefactor probability")
def predict(payload: PredictRequest):
    try:
        return predict_benefactor(payload.dict())
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="ML model not trained yet. Run: python -m backend.ml_model"
        )


@app.get("/top_benefactors", summary="Top alumni by impact score")
def top_benefactors(n: int = 10):
    return {"top_benefactors": db.get_top_alumni_by_impact(n)}


@app.post("/update_profile", summary="Update an alumni profile")
def update_profile(payload: ProfileUpdate):
    updates = {k: v for k, v in payload.dict().items() if v is not None and k != "alumni_id"}
    updated = db.update_alumni(payload.alumni_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail="Alumni not found")
    updated["impact_score"] = calculate_impact_score(updated)
    db.update_alumni(payload.alumni_id, {"impact_score": updated["impact_score"]})
    return updated


# ── Opportunity endpoints ───────────────────────────────────────────────────

@app.post("/add_linkedin_post", summary="Detect opportunity from LinkedIn post")
def add_linkedin_post(payload: LinkedInPostImport):
    opp = build_opportunity_from_post(
        payload.alumni_name, payload.company,
        payload.linkedin_post_url, payload.post_text,
    )
    return db.add_opportunity(opp)


@app.post("/career_update", summary="Career update → detect opportunity")
def career_update(payload: CareerUpdate):
    opp = build_opportunity_from_career_update(
        payload.name, payload.company, payload.job_title,
        payload.location, payload.hiring, payload.internships_available,
    )
    return db.add_opportunity(opp)


@app.get("/opportunity_feed", summary="All detected opportunities")
def opportunity_feed():
    return {"opportunities": db.get_all_opportunities()}


# ── Map endpoint ──────────────────────────────────────────────────────────

@app.get("/alumni_locations", summary="Alumni coordinates for map")
def alumni_locations():
    locations = db.get_alumni_locations()
    return {"count": len(locations), "locations": locations}


# ── Health ────────────────────────────────────────────────────────────────

@app.get("/", summary="Health check")
def root():
    return {"status": "ok", "project": "Circle of Good", "db": "Supabase"}
