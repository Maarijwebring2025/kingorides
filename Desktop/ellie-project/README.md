# Ellie Project

Meeting recording and transcription platform with Recall.ai integration.

## 🚀 Quick Start

### Backend (FastAPI)

```bash
cd bg
pip install -r requirements.txt
cp .env.example .env
# Edit .env file if needed (works in test mode by default)
uvicorn main:app --reload --port 3001
```

**Backend runs at:** http://localhost:3001  
**API Docs:** http://localhost:3001/docs

### Frontend (React)

```bash
cd Invite-ellie-frontend
npm install
npm run dev
```

**Frontend runs at:** http://localhost:5173

---

## 📋 Configuration

### Backend Configuration

Edit `bg/.env`:

**For Testing (Default):**
```env
TEST_MODE=true
# No other keys needed - works with mock data
```

**For Production:**
```env
TEST_MODE=false
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
RECALL_API_KEY=your_recall_api_key
WEBHOOK_SECRET=your_webhook_secret
GROQ_API_KEY=your_groq_api_key  # Optional - for AI summarization
```

### Required Keys (Production)

1. **Supabase:**
   - `SUPABASE_URL` - From Supabase dashboard → Project Settings → API
   - `SUPABASE_KEY` - From Supabase dashboard → Project Settings → API keys

2. **Recall.ai:**
   - `RECALL_API_KEY` - From Recall.ai dashboard → Account Settings → API Keys
   - `WEBHOOK_SECRET` - From Recall.ai dashboard → Webhooks → Settings

3. **Groq (Optional - for AI summarization):**
   - `GROQ_API_KEY` - From https://console.groq.com/keys
   - Works without it (uses mock summaries in test mode)

---

## 📚 Documentation

- **Backend API:** See [bg/README.md](bg/README.md)
- **API Documentation:** http://localhost:3001/docs (when backend is running)

---

## 🏗️ Project Structure

```
ellie-project/
├── bg/                          # Backend (FastAPI)
│   ├── main.py                  # Application entry
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Configuration (create from .env.example)
│   └── src/                     # Source code
│
└── Invite-ellie-frontend/       # Frontend (React)
    ├── src/
    │   ├── components/          # React components
    │   ├── services/            # API services
    │   └── hooks/               # React hooks
    └── package.json
```

---

## ✅ Features

- ✅ Recall.ai integration for meeting recording
- ✅ Automatic transcription
- ✅ **Groq API summarization** - Automatic summaries, highlights, and action items
- ✅ Supabase storage (production)
- ✅ Test mode (works without API keys)
- ✅ FastAPI backend with automatic docs
- ✅ React frontend

---

## 🔄 Switching from Test to Production

1. Get API keys (Supabase + Recall.ai)
2. Update `bg/.env`:
   - Set `TEST_MODE=false`
   - Add your API keys
3. Set up Supabase database (see bg/README.md)
4. Restart backend server

That's it! 🎉

---

## 📖 API Endpoints

See [bg/README.md](bg/README.md) for complete API documentation.

Main endpoints:
- `GET /api/meetings` - Get all meetings
- `GET /api/meetings/{id}` - Get meeting details
- `GET /api/meetings/{id}/transcripts` - Get transcripts
- `GET /api/meetings/{id}/ai-notes` - Get AI notes
- `POST /webhooks/recall` - Recall.ai webhook

---

## 🧪 Testing

Test mode works immediately - no API keys needed!

Start backend and frontend, then visit:
- Frontend: http://localhost:5173/meeting-recordings
- API Docs: http://localhost:3001/docs

---

**For detailed documentation, see [bg/README.md](bg/README.md)**
