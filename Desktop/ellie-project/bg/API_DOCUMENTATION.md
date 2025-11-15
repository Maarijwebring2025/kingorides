# Ellie Backend API Documentation

Complete API documentation with Postman testing guide for production use.

## 📋 Table of Contents

1. [Production Readiness](#production-readiness)
2. [Base URL](#base-url)
3. [Authentication](#authentication)
4. [API Endpoints](#api-endpoints)
5. [Postman Collection](#postman-collection)
6. [Webhook Testing](#webhook-testing)
7. [Error Handling](#error-handling)

---

## 🚀 Production Readiness

### ✅ Production Ready Features

- **Environment-based configuration**: Automatically switches between test and production mode
- **Database integration**: Uses Supabase PostgreSQL in production
- **Error handling**: Comprehensive error handling with proper HTTP status codes
- **CORS enabled**: Configured for cross-origin requests
- **Webhook security**: Ready for webhook secret validation
- **Groq API integration**: Production-ready with fallback to mock data
- **Automatic summarization**: Triggers on meeting end events

### 🔧 Production Setup Checklist

1. **Environment Variables** (set in `.env` or production environment):
   ```env
   TEST_MODE=false
   SUPABASE_URL=your_supabase_url
   SUPABASE_KEY=your_supabase_anon_key
   RECALL_API_KEY=your_recall_api_key
   WEBHOOK_SECRET=your_webhook_secret
   GROQ_API_KEY=your_groq_api_key
   PORT=3001
   NODE_ENV=production
   ```

2. **Database Setup**: Run SQL schema in Supabase (see `bg/src/db/schema.sql`)

3. **Deploy Backend**: 
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 3001
   ```

4. **Configure Recall.ai Webhook**: Point to `https://your-domain.com/webhooks/recall`

---

## 🌐 Base URL

- **Development**: `http://localhost:3001`
- **Production**: `https://your-domain.com`

All API endpoints are prefixed with `/api` except webhooks.

---

## 🔐 Authentication

Currently, the API does not require authentication for testing. In production, you may want to add:
- API key authentication
- JWT tokens
- OAuth2

**Note**: Webhook endpoints should be secured with webhook secret validation (implemented in `webhooks.py`).

---

## 📡 API Endpoints

### 1. Health Check

**GET** `/health` or `/api/health`

Check if the server is running.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-01-15T12:00:00Z"
}
```

**Postman Setup:**
- Method: `GET`
- URL: `{{base_url}}/api/health`
- Headers: None required

---

### 2. Get All Meetings

**GET** `/api/meetings`

Retrieve all meetings from the database.

**Response:**
```json
[
  {
    "id": "meeting-123",
    "recall_meeting_id": "recall-abc",
    "recall_bot_id": "bot-xyz",
    "title": "Team Standup Meeting",
    "meeting_link": "https://zoom.us/j/123456789",
    "platform": "zoom",
    "status": "completed",
    "started_at": "2025-01-15T10:00:00Z",
    "ended_at": "2025-01-15T11:00:00Z",
    "duration_seconds": 3600,
    "participant_count": 5,
    "recording_url": "https://recall.ai/recordings/abc123",
    "created_at": "2025-01-15T10:00:00Z",
    "updated_at": "2025-01-15T11:00:00Z"
  }
]
```

**Postman Setup:**
- Method: `GET`
- URL: `{{base_url}}/api/meetings`
- Headers: `Content-Type: application/json`

---

### 3. Get Meeting by ID

**GET** `/api/meetings/{meeting_id}`

Retrieve a specific meeting by its ID.

**Path Parameters:**
- `meeting_id` (string, required): The meeting ID

**Response:**
```json
{
  "id": "meeting-123",
  "recall_meeting_id": "recall-abc",
  "title": "Team Standup Meeting",
  "meeting_link": "https://zoom.us/j/123456789",
  "platform": "zoom",
  "status": "completed",
  "started_at": "2025-01-15T10:00:00Z",
  "ended_at": "2025-01-15T11:00:00Z",
  "duration_seconds": 3600,
  "participant_count": 5,
  "recording_url": "https://recall.ai/recordings/abc123"
}
```

**Postman Setup:**
- Method: `GET`
- URL: `{{base_url}}/api/meetings/meeting-123`
- Headers: `Content-Type: application/json`

**Example:**
```
GET http://localhost:3001/api/meetings/test-meeting-1
```

---

### 4. Get Transcripts for Meeting

**GET** `/api/meetings/{meeting_id}/transcripts`

Retrieve all transcripts for a specific meeting.

**Path Parameters:**
- `meeting_id` (string, required): The meeting ID

**Response:**
```json
[
  {
    "id": "transcript-1",
    "meeting_id": "meeting-123",
    "speaker": "John Doe",
    "message": "Let's start the meeting.",
    "timestamp_seconds": 10,
    "created_at": "2025-01-15T10:00:10Z"
  },
  {
    "id": "transcript-2",
    "meeting_id": "meeting-123",
    "speaker": "Jane Smith",
    "message": "I agree with that approach.",
    "timestamp_seconds": 45,
    "created_at": "2025-01-15T10:00:45Z"
  }
]
```

**Postman Setup:**
- Method: `GET`
- URL: `{{base_url}}/api/meetings/meeting-123/transcripts`
- Headers: `Content-Type: application/json`

**Example:**
```
GET http://localhost:3001/api/meetings/test-meeting-1/transcripts
```

---

### 5. Get AI Notes for Meeting

**GET** `/api/meetings/{meeting_id}/ai-notes`

Retrieve all AI-generated notes (summaries, highlights, action items) for a meeting.

**Path Parameters:**
- `meeting_id` (string, required): The meeting ID

**Response:**
```json
[
  {
    "id": "note-1",
    "meeting_id": "meeting-123",
    "type": "summary",
    "content": {
      "summary": "The team discussed project updates and next steps.",
      "highlights": ["Project milestone reached", "New features planned"],
      "generated_by": "groq"
    },
    "created_at": "2025-01-15T11:00:00Z",
    "updated_at": "2025-01-15T11:00:00Z"
  },
  {
    "id": "note-2",
    "meeting_id": "meeting-123",
    "type": "action_items",
    "content": {
      "items": [
        {
          "text": "Complete feature X by Friday",
          "owner": "John Doe",
          "due": "2025-01-17"
        }
      ],
      "generated_by": "groq"
    },
    "created_at": "2025-01-15T11:00:00Z"
  }
]
```

**Postman Setup:**
- Method: `GET`
- URL: `{{base_url}}/api/meetings/meeting-123/ai-notes`
- Headers: `Content-Type: application/json`

**Example:**
```
GET http://localhost:3001/api/meetings/test-meeting-1/ai-notes
```

---

### 6. Generate Meeting Summary (Groq)

**POST** `/api/meetings/{meeting_id}/summarize`

Manually trigger Groq API to generate a summary, highlights, and action items for a meeting.

**Path Parameters:**
- `meeting_id` (string, required): The meeting ID

**Request Body:** None required

**Response:**
```json
{
  "success": true,
  "message": "Summary generated and saved successfully",
  "summary": {
    "summary": "The team reviewed recent updates and agreed on next steps.",
    "highlights": [
      "Project milestone reached",
      "New features planned for Q2"
    ],
    "action_items": [
      {
        "text": "Complete feature X by Friday",
        "owner": "John Doe",
        "due": "2025-01-17"
      }
    ]
  }
}
```

**Postman Setup:**
- Method: `POST`
- URL: `{{base_url}}/api/meetings/meeting-123/summarize`
- Headers: `Content-Type: application/json`
- Body: None (empty body)

**Example:**
```
POST http://localhost:3001/api/meetings/test-meeting-1/summarize
```

**Note**: Requires transcripts to exist for the meeting. Works in test mode with mock data if Groq API key is not provided.

---

### 7. Recall.ai Webhook

**POST** `/webhooks/recall`

Endpoint for Recall.ai to send meeting events (started, ended, transcription updates, etc.).

**Request Body:**
```json
{
  "event_type": "meeting.ended",
  "meeting": {
    "id": "recall-meeting-123",
    "bot_id": "bot-xyz",
    "title": "Team Meeting",
    "meeting_url": "https://zoom.us/j/123456789",
    "platform": "zoom",
    "status": "completed",
    "started_at": "2025-01-15T10:00:00Z",
    "ended_at": "2025-01-15T11:00:00Z",
    "duration_seconds": 3600,
    "participant_count": 5,
    "recording_url": "https://recall.ai/recordings/abc123"
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Webhook received"
}
```

**Supported Event Types:**
- `meeting.started` - Meeting has started
- `meeting.ended` - Meeting has ended (triggers Groq summarization)
- `meeting.transcription.updated` - New transcript available
- `meeting.summary.updated` - Summary updated by Recall.ai

**Postman Setup:**
- Method: `POST`
- URL: `{{base_url}}/webhooks/recall`
- Headers: 
  - `Content-Type: application/json`
  - `X-Recall-Signature: <webhook_secret>` (if webhook secret validation is enabled)
- Body: JSON (see examples below)

**Example Webhook Payloads:**

**Meeting Started:**
```json
{
  "event_type": "meeting.started",
  "meeting": {
    "id": "recall-meeting-123",
    "bot_id": "bot-xyz",
    "title": "Team Standup",
    "meeting_url": "https://zoom.us/j/123456789",
    "platform": "zoom",
    "status": "started",
    "started_at": "2025-01-15T10:00:00Z",
    "participant_count": 5
  }
}
```

**Meeting Ended (triggers Groq summarization):**
```json
{
  "event_type": "meeting.ended",
  "meeting": {
    "id": "recall-meeting-123",
    "bot_id": "bot-xyz",
    "title": "Team Standup",
    "meeting_url": "https://zoom.us/j/123456789",
    "platform": "zoom",
    "status": "completed",
    "ended_at": "2025-01-15T11:00:00Z",
    "duration_seconds": 3600,
    "participant_count": 5,
    "recording_url": "https://recall.ai/recordings/abc123"
  }
}
```

**Transcription Updated:**
```json
{
  "event_type": "meeting.transcription.updated",
  "meeting": {
    "id": "recall-meeting-123"
  },
  "transcript": {
    "speaker": "John Doe",
    "text": "Let's discuss the project updates.",
    "timestamp_seconds": 120
  }
}
```

---

## 📬 Postman Collection

### Setup Instructions

1. **Create Environment Variables in Postman:**
   - `base_url`: `http://localhost:3001` (or your production URL)
   - `meeting_id`: `test-meeting-1` (or any meeting ID)

2. **Import Collection:**
   - Create a new collection named "Ellie Backend API"
   - Add all requests below

3. **Test Requests:**

#### Request 1: Health Check
```
GET {{base_url}}/api/health
```

#### Request 2: Get All Meetings
```
GET {{base_url}}/api/meetings
```

#### Request 3: Get Meeting by ID
```
GET {{base_url}}/api/meetings/{{meeting_id}}
```

#### Request 4: Get Transcripts
```
GET {{base_url}}/api/meetings/{{meeting_id}}/transcripts
```

#### Request 5: Get AI Notes
```
GET {{base_url}}/api/meetings/{{meeting_id}}/ai-notes
```

#### Request 6: Generate Summary
```
POST {{base_url}}/api/meetings/{{meeting_id}}/summarize
```

#### Request 7: Webhook - Meeting Started
```
POST {{base_url}}/webhooks/recall
Body (raw JSON):
{
  "event_type": "meeting.started",
  "meeting": {
    "id": "test-webhook-{{$timestamp}}",
    "bot_id": "test-bot-1",
    "title": "Test Meeting",
    "meeting_url": "https://zoom.us/test",
    "platform": "zoom",
    "status": "started",
    "started_at": "2025-01-15T10:00:00Z",
    "participant_count": 3
  }
}
```

#### Request 8: Webhook - Meeting Ended
```
POST {{base_url}}/webhooks/recall
Body (raw JSON):
{
  "event_type": "meeting.ended",
  "meeting": {
    "id": "test-webhook-{{$timestamp}}",
    "bot_id": "test-bot-1",
    "title": "Test Meeting",
    "meeting_url": "https://zoom.us/test",
    "platform": "zoom",
    "status": "completed",
    "ended_at": "2025-01-15T11:00:00Z",
    "duration_seconds": 3600,
    "participant_count": 5,
    "recording_url": "https://recall.ai/recordings/test-1"
  }
}
```

#### Request 9: Webhook - Transcription Updated
```
POST {{base_url}}/webhooks/recall
Body (raw JSON):
{
  "event_type": "meeting.transcription.updated",
  "meeting": {
    "id": "test-webhook-1"
  },
  "transcript": {
    "speaker": "John Doe",
    "text": "This is a test transcript message.",
    "timestamp_seconds": 120
  }
}
```

---

## 🧪 Testing Guide

### Quick Test Sequence

1. **Start Backend:**
   ```bash
   cd bg
   uvicorn main:app --reload --port 3001
   ```

2. **Test Health:**
   ```bash
   curl http://localhost:3001/api/health
   ```

3. **Get Meetings:**
   ```bash
   curl http://localhost:3001/api/meetings
   ```

4. **Get Specific Meeting:**
   ```bash
   curl http://localhost:3001/api/meetings/test-meeting-1
   ```

5. **Get Transcripts:**
   ```bash
   curl http://localhost:3001/api/meetings/test-meeting-1/transcripts
   ```

6. **Generate Summary:**
   ```bash
   curl -X POST http://localhost:3001/api/meetings/test-meeting-1/summarize
   ```

7. **Test Webhook:**
   ```bash
   curl -X POST http://localhost:3001/webhooks/recall \
     -H "Content-Type: application/json" \
     -d '{
       "event_type": "meeting.started",
       "meeting": {
         "id": "test-123",
         "title": "Test Meeting",
         "platform": "zoom"
       }
     }'
   ```

### PowerShell Testing (Windows)

```powershell
# Health Check
Invoke-RestMethod -Uri "http://localhost:3001/api/health" -Method Get

# Get Meetings
Invoke-RestMethod -Uri "http://localhost:3001/api/meetings" -Method Get

# Generate Summary
Invoke-RestMethod -Uri "http://localhost:3001/api/meetings/test-meeting-1/summarize" -Method Post -ContentType "application/json"

# Webhook Test
$body = @{
    event_type = "meeting.started"
    meeting = @{
        id = "test-123"
        title = "Test Meeting"
        platform = "zoom"
    }
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:3001/webhooks/recall" -Method Post -Body $body -ContentType "application/json"
```

---

## ⚠️ Error Handling

### Common Error Responses

**404 Not Found:**
```json
{
  "detail": "Meeting not found"
}
```

**400 Bad Request:**
```json
{
  "detail": "No transcripts available for this meeting"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Internal server error message"
}
```

### Error Codes

- `200` - Success
- `400` - Bad Request (missing/invalid data)
- `404` - Not Found (resource doesn't exist)
- `500` - Internal Server Error

---

## 🔄 Production Workflow

1. **Meeting Starts** → Recall.ai sends `meeting.started` webhook
2. **Transcriptions Arrive** → Recall.ai sends `meeting.transcription.updated` webhooks
3. **Meeting Ends** → Recall.ai sends `meeting.ended` webhook
4. **Auto-Summarization** → Backend automatically triggers Groq API
5. **Summary Saved** → AI notes (summary, highlights, action items) stored in database
6. **Frontend Fetches** → Frontend calls `/api/meetings/{id}/ai-notes` to display

---

## 📝 Notes

- **Test Mode**: Works without API keys using mock data
- **Production Mode**: Requires all API keys (Supabase, Recall.ai, Groq)
- **Groq API**: Optional but recommended for AI summarization
- **Webhook Security**: Implement webhook secret validation in production
- **CORS**: Currently allows all origins (`*`). Restrict in production.

---

## 🚀 Production Deployment

1. Set environment variables
2. Run database migrations
3. Deploy backend (e.g., using Docker, Heroku, AWS, etc.)
4. Configure Recall.ai webhook URL
5. Test all endpoints
6. Monitor logs for errors

---

**Last Updated**: January 2025
**API Version**: 1.0.0

