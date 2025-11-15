"""Configuration module for Ellie Backend"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""
    
    def __init__(self):
        self.port = int(os.getenv("PORT", "3001"))
        self.node_env = os.getenv("NODE_ENV", "development")
        
        # Test mode: enabled if TEST_MODE=true or no credentials provided
        test_mode_env = os.getenv("TEST_MODE", "true").lower()
        supabase_url = os.getenv("SUPABASE_URL", "")
        recall_api_key = os.getenv("RECALL_API_KEY", "")
        
        self.test_mode = (
            test_mode_env == "true" or 
            not supabase_url or 
            not recall_api_key
        )
        
        self.supabase = {
            "url": supabase_url,
            "key": os.getenv("SUPABASE_KEY", "")
        }
        
        self.recall = {
            "api_key": recall_api_key,
            "webhook_secret": os.getenv("WEBHOOK_SECRET", "")
        }
        
        self.groq = {
            "api_key": os.getenv("GROQ_API_KEY", "")
        }


# Global config instance
config = Config()

