"""Storage service for meetings, transcripts, and AI notes"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from src.db.supabase import supabase
from src.config import config
from src.models.schemas import Meeting, Transcript, AINote

# In-memory storage for test mode
test_storage: Dict[str, Any] = {
    "meetings": {},
    "transcripts": {},
    "ai_notes": {}
}

initialized = False


def initialize_test_data():
    """Initialize test data for test mode"""
    global initialized
    
    if initialized:
        return
    
    test_meeting_id = "test-meeting-1"
    test_meeting = {
        "id": test_meeting_id,
        "recall_meeting_id": "test-recall-1",
        "title": "Invite Ellie UX/UI Design Discussion & Project Timeline",
        "meeting_link": "https://zoom.us/test-meeting-1",
        "platform": "zoom",
        "status": "completed",
        "started_at": datetime(2025, 10, 12, 17, 2, 0),
        "ended_at": datetime(2025, 10, 12, 18, 27, 0),
        "duration_seconds": 5100,
        "participant_count": 9,
        "recording_url": "https://recall.ai/recordings/test-1",
        "created_at": datetime(2025, 10, 12, 17, 2, 0),
        "updated_at": datetime(2025, 10, 12, 18, 27, 0),
    }
    
    test_storage["meetings"][test_meeting_id] = test_meeting
    
    test_storage["transcripts"][test_meeting_id] = [
        {
            "id": "transcript-1",
            "meeting_id": test_meeting_id,
            "speaker": "Theresa Webb",
            "message": "I'll review the latest changes and share an update before our next meeting.",
            "timestamp_seconds": 120,
            "created_at": datetime(2025, 10, 12, 17, 4, 0),
        },
        {
            "id": "transcript-2",
            "meeting_id": test_meeting_id,
            "speaker": "Theresa Webb",
            "message": "Can we confirm the final list of priorities for this week?",
            "timestamp_seconds": 300,
            "created_at": datetime(2025, 10, 12, 17, 7, 0),
        },
        {
            "id": "transcript-3",
            "meeting_id": test_meeting_id,
            "speaker": "Theresa Webb",
            "message": "I'll follow up with the team and make sure everything stays on track.",
            "timestamp_seconds": 600,
            "created_at": datetime(2025, 10, 12, 17, 12, 0),
        },
    ]
    
    test_storage["ai_notes"][test_meeting_id] = [
        {
            "id": "note-1",
            "meeting_id": test_meeting_id,
            "type": "summary",
            "content": {
                "summary": "The team reviewed recent updates and agreed on the next set of tasks."
            },
            "created_at": datetime(2025, 10, 12, 18, 27, 0),
            "updated_at": datetime(2025, 10, 12, 18, 27, 0),
        },
        {
            "id": "note-2",
            "meeting_id": test_meeting_id,
            "type": "action_items",
            "content": {
                "items": [
                    {
                        "text": "Finalize the home dashboard layout",
                        "owner": "UX Designer - Maria",
                        "due": "Oct 30"
                    },
                    {
                        "text": "Create wireframes of the interface",
                        "owner": "UI Designer - Ravi",
                        "due": "Oct 28"
                    }
                ]
            },
            "created_at": datetime(2025, 10, 12, 18, 27, 0),
            "updated_at": datetime(2025, 10, 12, 18, 27, 0),
        }
    ]
    
    initialized = True


class StorageService:
    """Storage service for managing meetings, transcripts, and AI notes"""
    
    def __init__(self):
        self.is_test_mode = config.test_mode or supabase is None
        
        if self.is_test_mode:
            initialize_test_data()
    
    async def save_meeting(self, meeting: Dict[str, Any]) -> Dict[str, Any]:
        """Save or update meeting"""
        if self.is_test_mode:
            meeting_id = meeting.get("id") or f"test-{int(datetime.now().timestamp() * 1000)}"
            meeting["id"] = meeting_id
            meeting["updated_at"] = datetime.now()
            test_storage["meetings"][meeting_id] = meeting
            return meeting
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        # Upsert meeting
        result = supabase.table("meetings").upsert(
            meeting,
            on_conflict="recall_meeting_id"
        ).execute()
        
        return result.data[0] if result.data else meeting
    
    async def get_meetings(self) -> List[Dict[str, Any]]:
        """Get all meetings"""
        if self.is_test_mode:
            return list(test_storage["meetings"].values())
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("meetings").select("*").order("created_at", desc=True).execute()
        return result.data or []
    
    async def get_meeting(self, meeting_id: str) -> Optional[Dict[str, Any]]:
        """Get meeting by ID"""
        if self.is_test_mode:
            return test_storage["meetings"].get(meeting_id)
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("meetings").select("*").eq("id", meeting_id).execute()
        return result.data[0] if result.data else None
    
    async def get_meeting_by_recall_id(self, recall_meeting_id: str) -> Optional[Dict[str, Any]]:
        """Get meeting by Recall meeting ID"""
        if self.is_test_mode:
            for meeting in test_storage["meetings"].values():
                if meeting.get("recall_meeting_id") == recall_meeting_id:
                    return meeting
            return None
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("meetings").select("*").eq("recall_meeting_id", recall_meeting_id).execute()
        return result.data[0] if result.data else None
    
    async def save_transcript(self, transcript: Dict[str, Any]) -> Dict[str, Any]:
        """Save transcript"""
        if self.is_test_mode:
            transcript_id = transcript.get("id") or f"transcript-{int(datetime.now().timestamp() * 1000)}"
            transcript["id"] = transcript_id
            meeting_id = transcript.get("meeting_id", "")
            if meeting_id not in test_storage["transcripts"]:
                test_storage["transcripts"][meeting_id] = []
            test_storage["transcripts"][meeting_id].append(transcript)
            return transcript
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("transcripts").insert(transcript).execute()
        return result.data[0] if result.data else transcript
    
    async def get_transcripts(self, meeting_id: str) -> List[Dict[str, Any]]:
        """Get transcripts for a meeting"""
        if self.is_test_mode:
            return test_storage["transcripts"].get(meeting_id, [])
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("transcripts").select("*").eq("meeting_id", meeting_id).order("timestamp_seconds").execute()
        return result.data or []
    
    async def save_ai_note(self, note: Dict[str, Any]) -> Dict[str, Any]:
        """Save AI note"""
        if self.is_test_mode:
            note_id = note.get("id") or f"note-{int(datetime.now().timestamp() * 1000)}"
            note["id"] = note_id
            note["updated_at"] = datetime.now()
            meeting_id = note.get("meeting_id", "")
            if meeting_id not in test_storage["ai_notes"]:
                test_storage["ai_notes"][meeting_id] = []
            test_storage["ai_notes"][meeting_id].append(note)
            return note
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("ai_notes").upsert(note, on_conflict="id").execute()
        return result.data[0] if result.data else note
    
    async def get_ai_notes(self, meeting_id: str) -> List[Dict[str, Any]]:
        """Get AI notes for a meeting"""
        if self.is_test_mode:
            return test_storage["ai_notes"].get(meeting_id, [])
        
        if not supabase:
            raise Exception("Supabase client not initialized")
        
        result = supabase.table("ai_notes").select("*").eq("meeting_id", meeting_id).order("created_at", desc=True).execute()
        return result.data or []
    
    async def log_webhook_event(self, event_type: str, payload: Dict[str, Any], error: Optional[str] = None):
        """Log webhook event for debugging"""
        if self.is_test_mode:
            print(f"[WEBHOOK] {event_type}: {payload}")
            if error:
                print(f"[WEBHOOK ERROR] {error}")
            return
        
        if not supabase:
            return
        
        try:
            supabase.table("webhook_events").insert({
                "event_type": event_type,
                "payload": payload,
                "processed": error is None,
                "error": error
            }).execute()
        except Exception as e:
            print(f"Error logging webhook event: {e}")


# Global storage service instance
storage_service = StorageService()

