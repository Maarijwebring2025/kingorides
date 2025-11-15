"""API routes for meetings, transcripts, and AI notes"""

from fastapi import APIRouter, HTTPException
from typing import List
from src.services.storage import storage_service
from src.services.groq_service import groq_service
from src.models.schemas import Meeting, Transcript, AINote

router = APIRouter()


@router.get("/meetings", response_model=List[Meeting])
async def get_meetings():
    """Get all meetings"""
    try:
        meetings = await storage_service.get_meetings()
        return meetings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/{meeting_id}", response_model=Meeting)
async def get_meeting(meeting_id: str):
    """Get meeting by ID"""
    try:
        meeting = await storage_service.get_meeting(meeting_id)
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return meeting
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/{meeting_id}/transcripts", response_model=List[Transcript])
async def get_transcripts(meeting_id: str):
    """Get transcripts for a meeting"""
    try:
        transcripts = await storage_service.get_transcripts(meeting_id)
        return transcripts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/{meeting_id}/ai-notes", response_model=List[AINote])
async def get_ai_notes(meeting_id: str):
    """Get AI notes for a meeting"""
    try:
        notes = await storage_service.get_ai_notes(meeting_id)
        return notes
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/meetings/{meeting_id}/summarize")
async def summarize_meeting(meeting_id: str):
    """Generate meeting summary using Groq API"""
    try:
        # Get meeting
        meeting = await storage_service.get_meeting(meeting_id)
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Get transcripts
        transcripts = await storage_service.get_transcripts(meeting_id)
        if not transcripts:
            raise HTTPException(status_code=400, detail="No transcripts available for this meeting")
        
        # Generate summary using Groq
        summary_result = await groq_service.summarize_meeting(
            transcripts,
            meeting.get("title")
        )
        
        # Save summary
        summary_note = await storage_service.save_ai_note({
            "meeting_id": meeting_id,
            "type": "summary",
            "content": {
                "summary": summary_result.get("summary", ""),
                "highlights": summary_result.get("highlights", []),
                "generated_by": "groq"
            }
        })
        
        # Save highlights (if not already in summary)
        if summary_result.get("highlights"):
            await storage_service.save_ai_note({
                "meeting_id": meeting_id,
                "type": "highlights",
                "content": {
                    "highlights": summary_result.get("highlights", []),
                    "generated_by": "groq"
                }
            })
        
        # Save action items
        if summary_result.get("action_items"):
            await storage_service.save_ai_note({
                "meeting_id": meeting_id,
                "type": "action_items",
                "content": {
                    "items": summary_result.get("action_items", []),
                    "generated_by": "groq"
                }
            })
        
        return {
            "success": True,
            "message": "Summary generated and saved successfully",
            "summary": summary_result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

