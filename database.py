"""
database.py
Supabase (PostgreSQL) database layer using supabase-py client.
All alumni and opportunity data is persisted in Supabase tables.

Required environment variables (set in .env):
  SUPABASE_URL   = https://your-project-id.supabase.co
  SUPABASE_KEY   = your-anon-or-service-role-key
"""

import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL: str = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY: str = os.environ.get("SUPABASE_KEY", "")

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise EnvironmentError(
                "Missing SUPABASE_URL or SUPABASE_KEY. "
                "Copy .env.example → .env and fill in your credentials."
            )
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ── Alumni ─────────────────────────────────────────────────────────────────

def add_alumni(record: Dict) -> Dict:
    sb = get_client()
    res = sb.table("alumni").insert(record).execute()
    return res.data[0] if res.data else record


def get_all_alumni(skip: int = 0, limit: int = 2000) -> List[Dict]:
    sb = get_client()
    res = sb.table("alumni").select("*").range(skip, skip + limit - 1).execute()
    return res.data or []


def count_alumni() -> int:
    sb = get_client()
    res = sb.table("alumni").select("alumni_id", count="exact").execute()
    return res.count or 0


def get_alumni_by_id(alumni_id: str) -> Optional[Dict]:
    sb = get_client()
    res = sb.table("alumni").select("*").eq("alumni_id", alumni_id).execute()
    return res.data[0] if res.data else None


def update_alumni(alumni_id: str, updates: Dict) -> Optional[Dict]:
    sb = get_client()
    updates.pop("alumni_id", None)
    res = sb.table("alumni").update(updates).eq("alumni_id", alumni_id).execute()
    return res.data[0] if res.data else None


def get_top_alumni_by_impact(n: int = 10) -> List[Dict]:
    sb = get_client()
    res = (
        sb.table("alumni")
        .select("*")
        .order("impact_score", desc=True)
        .limit(n)
        .execute()
    )
    return res.data or []


def get_alumni_locations() -> List[Dict]:
    sb = get_client()
    res = (
        sb.table("alumni")
        .select("alumni_id, name, city, latitude, longitude, company, impact_score")
        .execute()
    )
    return res.data or []


def bulk_insert_alumni(records: List[Dict]) -> int:
    """Used by the seeder script to load the CSV dataset into Supabase."""
    sb = get_client()
    chunk_size = 500
    inserted = 0
    for i in range(0, len(records), chunk_size):
        chunk = records[i: i + chunk_size]
        res = sb.table("alumni").upsert(chunk, on_conflict="alumni_id").execute()
        inserted += len(res.data or [])
    return inserted


# ── Opportunities ──────────────────────────────────────────────────────────

def add_opportunity(record: Dict) -> Dict:
    sb = get_client()
    res = sb.table("opportunities").insert(record).execute()
    return res.data[0] if res.data else record


def get_all_opportunities() -> List[Dict]:
    sb = get_client()
    res = sb.table("opportunities").select("*").order("id", desc=True).execute()
    return res.data or []
