# Ellie Backend - FastAPI

Backend server for Ellie project with Recall.ai integration and Supabase storage.

## 📚 Documentation

- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference with Postman guide
- **[Production Checklist](PRODUCTION_CHECKLIST.md)** - Production deployment guide
- **[Postman Collection](POSTMAN_COLLECTION.json)** - Import this into Postman for easy testing

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd bg
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the `bg` folder:

```env
# Test Mode (works without API keys - default)
TEST_MODE=true

# Server Configuration
PORT=3001
NODE_ENV=development

# Supabase Configuration (Required for production)
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here

# Recall.ai Configuration (Required for production)
RECALL_API_KEY=your_recall_api_key_here
WEBHOOK_SECRET=your_webhook_secret_here
```

**For Testing:** 
- Keep `TEST_MODE=true` and leave other keys empty
- Groq summarization works with mock data (no API key needed)

**For Production:** 
- Set `TEST_MODE=false` and add your actual API keys
- Add `GROQ_API_KEY` for real AI summarization (optional - works without it using mock data)

### 3. Run Server

```bash
# Development mode (with auto-reload)
uvicorn main:app --reload --port 3001

# Or production mode
uvicorn main:app --host 0.0.0.0 --port 3001
```

Server will start at: `http://localhost:3001`

---

## 📚 API Documentation

### Interactive API Docs

- **Swagger UI:** http://localhost:3001/docs
- **ReDoc:** http://localhost:3001/redoc

---

## 🔌 API Endpoints

### Health & Status

#### `GET /`
Get server information.

**Response:**
```json
{
  "message": "Ellie Backend API",
  "version": "1.0.0",
  "framework": "FastAPI",
  "testMode": true,
  "status": "running"
}
```

#### `GET /health` or `GET /api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-11-15T11:38:00.303413Z"
}
```

---

### Meetings

#### `GET /api/meetings`
Get all meetings.

**Response:**
```json
[
  {
    "id": "test-meeting-1",
    "recall_meeting_id": "test-recall-1",
    "title": "Meeting Title",
    "meeting_link": "https://zoom.us/meeting",
    "platform": "zoom",
    "status": "completed",
    "started_at": "2025-10-12T17:02:00Z",
    "ended_at": "2025-10-12T18:27:00Z",
    "duration_seconds": 5100,
    "participant_count": 9,
    "recording_url": "https://recall.ai/recording",
    "created_at": "2025-10-12T17:02:00Z",
    "updated_at": "2025-10-12T18:27:00Z"
  }
]
```

#### `GET /api/meetings/{meeting_id}`
Get meeting by ID.

**Path Parameters:**
- `meeting_id` (string) - Meeting ID

**Response:**
```json
{
  "id": "test-meeting-1",
  "title": "Meeting Title",
  "platform": "zoom",
  "status": "completed",
  "participant_count": 9
}
```

---

### Transcripts

#### `GET /api/meetings/{meeting_id}/transcripts`
Get transcripts for a meeting.

**Path Parameters:**
- `meeting_id` (string) - Meeting ID

**Response:**
```json
[
  {
    "id": "transcript-1",
    "meeting_id": "test-meeting-1",
    "speaker": "John Doe",
    "message": "Hello everyone, let's start the meeting.",
    "timestamp_seconds": 120,
    "created_at": "2025-10-12T17:04:00Z"
  }
]
```

---

### AI Notes

#### `GET /api/meetings/{meeting_id}/ai-notes`
Get AI notes (summaries, action items) for a meeting.

**Path Parameters:**
- `meeting_id` (string) - Meeting ID

**Response:**
```json
[
  {
    "id": "note-1",
    "meeting_id": "test-meeting-1",
    "type": "summary",
    "content": {
      "summary": "Meeting summary text..."
    },
    "created_at": "2025-10-12T18:27:00Z",
    "updated_at": "2025-10-12T18:27:00Z"
  },
  {
    "id": "note-2",
    "meeting_id": "test-meeting-1",
    "type": "action_items",
    "content": {
      "items": [
        {
          "text": "Action item 1",
          "owner": "John Doe",
          "due": "2025-11-01"
        }
      ]
    },
    "created_at": "2025-10-12T18:27:00Z",
    "updated_at": "2025-10-12T18:27:00Z"
  }
]
```

---

### Summarization

#### `POST /api/meetings/{meeting_id}/summarize`
Generate meeting summary using Groq API.

**Path Parameters:**
- `meeting_id` (string) - Meeting ID

**Response:**
```json
{
  "success": true,
  "message": "Summary generated and saved successfully",
  "summary": {
    "summary": "The team reviewed recent updates...",
    "highlights": ["Highlight 1", "Highlight 2"],
    "action_items": [
      {
        "text": "Action item text",
        "owner": "Person name",
        "due": "Date"
      }
    ]
  }
}
```

**Note:** 
- Works in test mode (uses mock data)
- For production, requires `GROQ_API_KEY` in `.env`
- Automatically saves summary, highlights, and action items to database

---

### Webhooks

#### `POST /webhooks/recall`
Recall.ai webhook endpoint for meeting events.

**Note:** When a meeting ends, Groq summarization is automatically triggered.

**Request Body:**
```json
{
  "event_type": "meeting.started",
  "meeting": {
    "id": "meeting-id",
    "bot_id": "bot-id",
    "title": "Meeting Title",
    "meeting_url": "https://zoom.us/meeting",
    "platform": "zoom",
    "status": "started",
    "started_at": "2025-11-15T10:00:00Z",
    "participant_count": 5
  }
}
```

**Event Types:**
- `meeting.started` - Meeting started
- `meeting.ended` - Meeting ended
- `meeting.transcription.updated` - Transcription updated
- `meeting.summary.updated` - AI summary updated

**Response:**
```json
{
  "success": true,
  "message": "Webhook received"
}
```

**To configure webhook in Recall.ai:**
1. Go to your Recall.ai dashboard
2. Navigate to Webhooks settings
3. Add webhook URL: `https://your-domain.com/webhooks/recall`
4. Select events to listen to

---

## 🔑 Required Keys

### For Test Mode (Default)
**No keys required!** Just set `TEST_MODE=true` and the server will use mock data:
- ✅ Mock meetings
- ✅ Mock transcripts  
- ✅ Mock summaries (Groq test mode)

### For Production

#### 1. Supabase Keys
Get from: https://supabase.com/dashboard

- **SUPABASE_URL:** Your Supabase project URL
  - Format: `https://xxxxx.supabase.co`
  - Found in: Project Settings → API → Project URL

- **SUPABASE_KEY:** Your Supabase anon/public key
  - Found in: Project Settings → API → Project API keys → `anon public`

#### 2. Recall.ai Keys
Get from: https://recall.ai/dashboard

- **RECALL_API_KEY:** Your Recall.ai API key
  - Found in: Account Settings → API Keys

- **WEBHOOK_SECRET:** Webhook secret for signature validation
  - Found in: Webhooks → Settings → Webhook Secret

#### 3. Groq API Key (For Summarization)
Get from: https://console.groq.com/keys

- **GROQ_API_KEY:** Your Groq API key
  - Found in: API Keys section
  - Used for automatic meeting summarization

**Note:** 
- Works in test mode without Groq key (uses mock summaries)
- Groq summarization automatically runs when meetings end via webhook

---

## 🗄️ Database Setup (Production)

If using Supabase, run this SQL in your Supabase SQL Editor:

```sql
-- Meetings table
CREATE TABLE IF NOT EXISTS meetings (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  recall_bot_id TEXT,
  recall_meeting_id TEXT UNIQUE,
  title TEXT,
  meeting_link TEXT,
  platform TEXT,
  status TEXT DEFAULT 'scheduled',
  started_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  duration_seconds INTEGER,
  participant_count INTEGER,
  recording_url TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Transcripts table
CREATE TABLE IF NOT EXISTS transcripts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  meeting_id UUID REFERENCES meetings(id) ON DELETE CASCADE,
  speaker TEXT,
  message TEXT,
  timestamp_seconds INTEGER,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI Notes table
CREATE TABLE IF NOT EXISTS ai_notes (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  meeting_id UUID REFERENCES meetings(id) ON DELETE CASCADE,
  type TEXT,
  content JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Webhook events log
CREATE TABLE IF NOT EXISTS webhook_events (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  event_type TEXT,
  payload JSONB,
  processed BOOLEAN DEFAULT false,
  error TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_meetings_recall_meeting_id ON meetings(recall_meeting_id);
CREATE INDEX IF NOT EXISTS idx_meetings_status ON meetings(status);
CREATE INDEX IF NOT EXISTS idx_transcripts_meeting_id ON transcripts(meeting_id);
CREATE INDEX IF NOT EXISTS idx_ai_notes_meeting_id ON ai_notes(meeting_id);
CREATE INDEX IF NOT EXISTS idx_webhook_events_processed ON webhook_events(processed);
```

---

## 🧪 Testing

### Test Summarization Endpoint:

```bash
# Generate summary for a meeting
curl -X POST http://localhost:3001/api/meetings/test-meeting-1/summarize

# Or with PowerShell:
Invoke-RestMethod -Uri "http://localhost:3001/api/meetings/test-meeting-1/summarize" -Method Post -ContentType "application/json"
```

**Expected Response:**
```json
{
  "success": true,
  "message": "Summary generated and saved successfully",
  "summary": {
    "summary": "The team reviewed...",
    "highlights": ["..."],
    "action_items": [...]
  }
}
```

### Test with curl or PowerShell:

```bash
# Health check
curl http://localhost:3001/api/health

# Get all meetings
curl http://localhost:3001/api/meetings

# Get specific meeting
curl http://localhost:3001/api/meetings/test-meeting-1

# Get transcripts
curl http://localhost:3001/api/meetings/test-meeting-1/transcripts

# Get AI notes
curl http://localhost:3001/api/meetings/test-meeting-1/ai-notes

# Test webhook
curl -X POST http://localhost:3001/webhooks/recall \
  -H "Content-Type: application/json" \
  -d '{"event_type":"meeting.started","meeting":{"id":"test-1","bot_id":"bot-1","title":"Test","meeting_url":"https://zoom.us/test","platform":"zoom"}}'
```

### Test with PowerShell:

```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:3001/api/health"

# Get meetings
Invoke-RestMethod -Uri "http://localhost:3001/api/meetings"
```

---

## 📁 Project Structure

```
bg/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── .env.example           # Environment template
└── src/
    ├── config.py          # Configuration management
    ├── db/
    │   └── supabase.py    # Supabase client
    ├── models/
    │   └── schemas.py     # Pydantic models
    ├── services/
    │   └── storage.py     # Storage service
    └── routes/
        ├── api.py         # API routes
        └── webhooks.py    # Webhook routes
```

---

## 🔄 Switching from Test to Production

### Step 1: Update `.env` file

```env
# Change this
TEST_MODE=false

# Add your keys
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=your_supabase_key
RECALL_API_KEY=your_recall_api_key
WEBHOOK_SECRET=your_webhook_secret
```

### Step 2: Set up Supabase Database

Run the SQL schema (see Database Setup section above) in your Supabase SQL Editor.

### Step 3: Restart Server

```bash
uvicorn main:app --reload --port 3001
```

That's it! The server will now use real Supabase and Recall.ai.

---

## 🛠️ Development

### Run with auto-reload:
```bash
uvicorn main:app --reload --port 3001
```

### Run in production:
```bash
uvicorn main:app --host 0.0.0.0 --port 3001 --workers 4
```

---

## ✅ Features

- ✅ FastAPI with automatic API documentation
- ✅ Test mode (works without API keys)
- ✅ Supabase integration for production
- ✅ Recall.ai webhook handling
- ✅ **Groq API summarization** - Automatic meeting summaries, highlights, and action items
- ✅ Type validation with Pydantic
- ✅ Async/await support
- ✅ CORS enabled
- ✅ Error handling

---

## 📝 Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `TEST_MODE` | No | Enable test mode (uses mock data) | `true` |
| `PORT` | No | Server port | `3001` |
| `NODE_ENV` | No | Environment | `development` |
| `SUPABASE_URL` | Yes (prod) | Supabase project URL | - |
| `SUPABASE_KEY` | Yes (prod) | Supabase API key | - |
| `RECALL_API_KEY` | Yes (prod) | Recall.ai API key | - |
| `WEBHOOK_SECRET` | No | Webhook signature secret | - |
| `GROQ_API_KEY` | No | Groq API key for summarization | - |

---

## 🚀 Deployment

### Deploy to any Python hosting:

1. Set environment variables on your hosting platform
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `uvicorn main:app --host 0.0.0.0 --port 3001`

### Example: Deploy to Railway/Render/Fly.io:

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables in hosting dashboard
# Run server
uvicorn main:app --host 0.0.0.0 --port $PORT
```

---

## 📖 API Usage Examples

### Frontend Integration

```typescript
// Get all meetings
const meetings = await fetch('http://localhost:3001/api/meetings')
  .then(res => res.json());

// Get meeting details
const meeting = await fetch('http://localhost:3001/api/meetings/test-meeting-1')
  .then(res => res.json());

// Get transcripts
const transcripts = await fetch('http://localhost:3001/api/meetings/test-meeting-1/transcripts')
  .then(res => res.json());

// Get AI notes
const notes = await fetch('http://localhost:3001/api/meetings/test-meeting-1/ai-notes')
  .then(res => res.json());
```

---

## 🐛 Troubleshooting

### Port already in use?
```bash
# Change PORT in .env file or kill process on port 3001
```

### Can't connect to Supabase?
- Check `SUPABASE_URL` and `SUPABASE_KEY` are correct
- Verify Supabase project is active
- Check network/firewall settings

### Webhooks not working?
- Verify webhook URL is accessible (not localhost)
- Check webhook secret matches
- View logs for error messages

### Test mode not working?
- Ensure `TEST_MODE=true` in `.env`
- Restart server after changing `.env`

---

## 📞 Support

For issues or questions:
1. Check API docs: http://localhost:3001/docs
2. Review logs in console
3. Check `.env` configuration

---

**Ready to use! Just change the keys in `.env` to switch from test to production mode.** 🎉

