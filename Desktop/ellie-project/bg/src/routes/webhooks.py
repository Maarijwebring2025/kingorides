"""Webhook routes for Recall.ai"""

from fastapi import APIRouter, Request
from src.services.storage import storage_service
from src.services.groq_service import groq_service
from src.models.schemas import WebhookEvent
from datetime import datetime

router = APIRouter()


@router.post("/recall")
async def recall_webhook(request: Request):
    """Recall.ai webhook endpoint"""
    try:
        event_data = await request.json()
        event_type = event_data.get("event_type", "unknown")
        
        # Log the event
        await storage_service.log_webhook_event(event_type, event_data)
        
        # Process different event types
        if event_type == "meeting.started":
            await handle_meeting_started(event_data)
        elif event_type == "meeting.ended":
            await handle_meeting_ended(event_data)
        elif event_type == "meeting.transcription.updated":
            await handle_transcription_updated(event_data)
        elif event_type == "meeting.summary.updated":
            await handle_summary_updated(event_data)
        else:
            print(f"Unhandled event type: {event_type}")
        
        return {"success": True, "message": "Webhook received"}
    except Exception as e:
        await storage_service.log_webhook_event("error", {}, str(e))
        raise


async def handle_meeting_started(event_data: dict):
    """Handle meeting started event"""
    meeting_data = event_data.get("meeting")
    if not meeting_data:
        return
    
    meeting = {
        "recall_meeting_id": meeting_data.get("id"),
        "recall_bot_id": meeting_data.get("bot_id"),
        "title": meeting_data.get("title"),
        "meeting_link": meeting_data.get("meeting_url"),
        "platform": meeting_data.get("platform"),
        "status": "started",
        "started_at": datetime.fromisoformat(meeting_data["started_at"].replace("Z", "+00:00")) if meeting_data.get("started_at") else datetime.now(),
        "participant_count": meeting_data.get("participant_count"),
    }
    
    await storage_service.save_meeting(meeting)


async def handle_transcription_updated(event_data: dict):
    """Handle transcription updated event"""
    transcript_data = event_data.get("transcript")
    meeting_data = event_data.get("meeting")
    
    if not transcript_data or not meeting_data:
        return
    
    meeting = await storage_service.get_meeting_by_recall_id(meeting_data.get("id"))
    if not meeting or not meeting.get("id"):
        return
    
    transcript = {
        "meeting_id": meeting["id"],
        "speaker": transcript_data.get("speaker"),
        "message": transcript_data.get("text"),
        "timestamp_seconds": transcript_data.get("timestamp_seconds"),
    }
    
    await storage_service.save_transcript(transcript)


async def handle_summary_updated(event_data: dict):
    """Handle summary updated event"""
    summary_data = event_data.get("summary")
    meeting_data = event_data.get("meeting")
    
    if not summary_data or not meeting_data:
        return
    
    meeting = await storage_service.get_meeting_by_recall_id(meeting_data.get("id"))
    if not meeting or not meeting.get("id"):
        return
    
    # Save summary
    if summary_data.get("summary"):
        await storage_service.save_ai_note({
            "meeting_id": meeting["id"],
            "type": "summary",
            "content": {"summary": summary_data["summary"]}
        })
    
    # Save action items
    if summary_data.get("action_items"):
        await storage_service.save_ai_note({
            "meeting_id": meeting["id"],
            "type": "action_items",
            "content": {"items": summary_data["action_items"]}
        })
    
    # Save conclusion
    if summary_data.get("conclusion"):
        await storage_service.save_ai_note({
            "meeting_id": meeting["id"],
            "type": "conclusion",
            "content": {"conclusion": summary_data["conclusion"]}
        })


async def handle_meeting_ended(event_data: dict):
    """Handle meeting ended event - generate summary with Groq"""
    meeting_data = event_data.get("meeting")
    if not meeting_data:
        return
    
    # Get or create meeting
    existing = await storage_service.get_meeting_by_recall_id(meeting_data.get("id"))
    
    meeting = {
        "recall_meeting_id": meeting_data.get("id"),
        "recall_bot_id": meeting_data.get("bot_id"),
        "title": meeting_data.get("title") or (existing.get("title") if existing else None),
        "meeting_link": meeting_data.get("meeting_url") or (existing.get("meeting_link") if existing else None),
        "platform": meeting_data.get("platform") or (existing.get("platform") if existing else None),
        "status": "completed",
        "ended_at": datetime.fromisoformat(meeting_data["ended_at"].replace("Z", "+00:00")) if meeting_data.get("ended_at") else datetime.now(),
        "duration_seconds": meeting_data.get("duration_seconds"),
        "participant_count": meeting_data.get("participant_count"),
        "recording_url": meeting_data.get("recording_url"),
    }
    
    if existing:
        meeting["id"] = existing.get("id")
    
    saved_meeting = await storage_service.save_meeting(meeting)
    meeting_id = saved_meeting.get("id")
    
    if meeting_id:
        # Get all transcripts for this meeting
        transcripts = await storage_service.get_transcripts(meeting_id)
        
        # Generate summary using Groq
        if transcripts:
            summary_result = await groq_service.summarize_meeting(
                transcripts,
                meeting.get("title")
            )
            
            # Save summary
            await storage_service.save_ai_note({
                "meeting_id": meeting_id,
                "type": "summary",
                "content": {
                    "summary": summary_result.get("summary", ""),
                    "highlights": summary_result.get("highlights", []),
                    "generated_by": "groq"
                }
            })
            
            # Save highlights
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

