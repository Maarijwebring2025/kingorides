"""Supabase client initialization"""

from supabase import create_client, Client
from src.config import config

# Create Supabase client (returns None if in test mode or no credentials)
def create_supabase_client() -> Client | None:
    """Create Supabase client"""
    if config.test_mode or not config.supabase["url"] or not config.supabase["key"]:
        return None
    
    try:
        return create_client(config.supabase["url"], config.supabase["key"])
    except Exception as e:
        print(f"Warning: Could not create Supabase client: {e}")
        return None


# Global Supabase client
supabase: Client | None = create_supabase_client()

