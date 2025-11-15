"""Pydantic models for API requests and responses"""

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class Meeting(BaseModel):
    """Meeting model"""
    id: Optional[str] = None
    recall_bot_id: Optional[str] = None
    recall_meeting_id: Optional[str] = None
    title: Optional[str] = None
    meeting_link: Optional[str] = None
    platform: Optional[str] = None
    status: Optional[str] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    participant_count: Optional[int] = None
    recording_url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z" if v else None
        }


class Transcript(BaseModel):
    """Transcript model"""
    id: Optional[str] = None
    meeting_id: Optional[str] = None
    speaker: Optional[str] = None
    message: Optional[str] = None
    timestamp_seconds: Optional[int] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z" if v else None
        }


class AINote(BaseModel):
    """AI Note model"""
    id: Optional[str] = None
    meeting_id: Optional[str] = None
    type: Optional[str] = None
    content: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z" if v else None
        }


class WebhookEvent(BaseModel):
    """Recall.ai webhook event model"""
    event_type: str
    meeting: Optional[dict] = None
    transcript: Optional[dict] = None
    summary: Optional[dict] = None

