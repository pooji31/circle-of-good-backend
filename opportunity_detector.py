"""
opportunity_detector.py
Detects job / internship opportunities from LinkedIn post text or career update forms.
"""

import re
from typing import Dict

KEYWORDS = {
    "Job Opening": ["hiring", "opening", "vacancy", "job opportunity", "we are looking",
                    "join our team", "full-time", "full time", "position available"],
    "Internship": ["internship", "intern", "summer intern", "winter intern", "trainee"],
    "Referral": ["referral", "refer", "dm me", "reach out", "ping me", "connect with me"],
    "Mentorship": ["mentor", "mentoring", "guidance", "happy to help", "ama"],
}


def detect_from_post(post_text: str) -> str:
    """
    Scans post text for opportunity keywords.
    Returns the first matched category, or 'General Update'.
    """
    lower = post_text.lower()
    for opportunity_type, kws in KEYWORDS.items():
        if any(kw in lower for kw in kws):
            return opportunity_type
    return "General Update"


def build_opportunity_from_post(alumni_name: str, company: str,
                                 linkedin_post_url: str, post_text: str) -> Dict:
    opp_type = detect_from_post(post_text)
    return {
        "alumni": alumni_name,
        "company": company,
        "opportunity_type": opp_type,
        "linkedin_post_url": linkedin_post_url,
        "post_text": post_text[:200],
        "source": "linkedin_post",
    }


def build_opportunity_from_career_update(name: str, company: str,
                                          job_title: str, location: str,
                                          hiring: bool, internships_available: bool) -> Dict:
    if hiring and internships_available:
        opp_type = "Job Opening & Internship"
    elif hiring:
        opp_type = "Job Opening"
    elif internships_available:
        opp_type = "Internship"
    else:
        opp_type = "Profile Update"

    return {
        "alumni": name,
        "company": company,
        "opportunity_type": opp_type,
        "job_title": job_title,
        "location": location,
        "linkedin_post_url": None,
        "source": "career_update",
    }
