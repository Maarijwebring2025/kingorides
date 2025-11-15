"""Groq API service for meeting summarization"""

import os
from typing import List, Dict, Any, Optional
from src.config import config


class GroqService:
    """Service for Groq API summarization"""
    
    def __init__(self):
        groq_key = os.getenv("GROQ_API_KEY", "")
        self.api_key = groq_key
        self.is_test_mode = config.test_mode or not self.api_key
        
        if not self.is_test_mode:
            try:
                from groq import Groq
                if self.api_key:
                    self.client = Groq(api_key=self.api_key)
                else:
                    self.client = None
                    self.is_test_mode = True
            except ImportError:
                print("Warning: groq package not installed. Install with: pip install groq")
                self.client = None
                self.is_test_mode = True
        else:
            self.client = None
    
    async def summarize_meeting(
        self,
        transcripts: List[Dict[str, Any]],
        meeting_title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Summarize meeting transcripts using Groq API
        
        Returns:
            {
                "summary": str,
                "highlights": List[str],
                "action_items": List[Dict[str, str]]
            }
        """
        if self.is_test_mode or not self.client:
            return self._get_mock_summary(transcripts, meeting_title)
        
        try:
            # Combine all transcripts into text
            transcript_text = "\n".join([
                f"{t.get('speaker', 'Unknown')}: {t.get('message', '')}"
                for t in transcripts
            ])
            
            if not transcript_text.strip():
                return self._get_empty_summary()
            
            # Create prompt for Groq
            prompt = f"""Summarize the following meeting transcript.

Meeting Title: {meeting_title or 'Untitled Meeting'}

Transcript:
{transcript_text}

Please provide:
1. A concise summary of the meeting (2-3 sentences)
2. Key highlights/bullet points (3-5 items)
3. Action items with owners and due dates (if mentioned)

Format your response as JSON:
{{
  "summary": "brief summary text",
  "highlights": ["highlight 1", "highlight 2", ...],
  "action_items": [
    {{"text": "action item text", "owner": "person name", "due": "date"}},
    ...
  ]
}}"""

            # Call Groq API
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes meeting transcripts. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="mixtral-8x7b-32768",
                temperature=0.3,
                max_tokens=2000
            )
            
            response_text = chat_completion.choices[0].message.content
            
            # Parse JSON response
            import json
            import re
            
            # Extract JSON from response (in case there's extra text)
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(response_text)
            
            # Ensure all fields exist
            return {
                "summary": result.get("summary", ""),
                "highlights": result.get("highlights", []),
                "action_items": result.get("action_items", [])
            }
            
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            # Fallback to mock summary on error
            return self._get_mock_summary(transcripts, meeting_title)
    
    def _get_mock_summary(
        self,
        transcripts: List[Dict[str, Any]],
        meeting_title: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate mock summary for test mode"""
        return {
            "summary": "The team reviewed recent updates and agreed on the next set of tasks. Everyone confirmed their responsibilities, and the plan is to continue progress before the next check-in.",
            "highlights": [
                "Reviewed latest changes and updates",
                "Confirmed responsibilities and next steps",
                "Agreed on timeline for upcoming tasks"
            ],
            "action_items": [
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
        }
    
    def _get_empty_summary(self) -> Dict[str, Any]:
        """Return empty summary when no transcripts"""
        return {
            "summary": "No transcripts available for summarization.",
            "highlights": [],
            "action_items": []
        }


# Global instance
groq_service = GroqService()

