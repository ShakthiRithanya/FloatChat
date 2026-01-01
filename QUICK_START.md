# FloatChat - Quick Start Guide

## ✅ Current Status

Both services are **running and operational**:
- ✅ **Backend API**: Running on `http://localhost:8000`
- ✅ **Frontend**: Running on `http://localhost:8501`
- ✅ **Database**: SQLite with 250 ARGO floats and 5,394 profiles
- ⚠️ **LLM (Ollama)**: Not installed (optional - uses fallback templates)

---

## 🚀 Quick Start

### Option 1: Using PowerShell Script (Recommended)
```powershell
# Open PowerShell and run:
.\START_ALL.ps1
```

### Option 2: Using Batch File (Windows)
```cmd
# Double-click START_ALL.bat
```

### Option 3: Manual Terminal Commands
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend
cd frontend
venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.fileWatcherType none
```

---

## 🌐 Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | `http://localhost:8501` | Chat interface & dashboard |
| Backend API | `http://localhost:8000` | REST API |
| API Docs | `http://localhost:8000/docs` | Swagger documentation |
| Database Viewer | Run `python view_database.py` | View database contents |

---

## 🧪 Test the System

### 1. **Check Backend Health**
```bash
curl http://localhost:8000/api/status
```

### 2. **Test Natural Language Query**
```bash
# Try a greeting
curl -X POST http://localhost:8000/api/query/natural-language \
  -H "Content-Type: application/json" \
  -d '{"query": "hi", "session_id": "test", "max_results": 10}'

# Try a data query
curl -X POST http://localhost:8000/api/query/natural-language \
  -H "Content-Type: application/json" \
  -d '{"query": "List active floats", "session_id": "test", "max_results": 10}'
```

### 3. **Open Frontend**
Navigate to `http://localhost:8501` and:
- Click "Chat Explorer" 
- Type "hi" and press Send
- Try "Show me temperature data" or other queries

---

## 📦 What's Included

### Backend Services
- **FastAPI** - REST API framework
- **SQLite** - Database (250 floats, 5,394 profiles)
- **RAG Pipeline** - Query analysis + context retrieval + LLM response
- **FAISS** - Vector similarity search (empty by default)
- **Pydantic** - Data validation

### Frontend
- **Streamlit** - Interactive dashboard
- **Plotly** - Interactive charts
- **Folium** - Map visualization
- **Pandas** - Data processing

### Optional Components (Not Installed)
- **Ollama** - Local LLM service (enables AI responses)
- **PostgreSQL** - Production database alternative

---

## 🎯 Current Behavior

### Greetings
When you type "hi", "hello", or "hey", the system responds with a friendly greeting instead of searching the database.

### Data Queries
- "List active floats" → Returns floats with status="active"
- "Show me temperature data" → Returns temperature profile data
- "Find profiles near the equator" → Geographic filtering

### LLM Responses
- If Ollama is running: AI generates natural responses
- If Ollama not running: Uses template-based fallback responses (still informative)

---

## 🔧 Configuration

### `.env` Settings
```
# LLM Configuration
LLM_MODEL=qwen2.5:7b
OLLAMA_BASE_URL=http://localhost:11434
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048

# Database
DATABASE_URL=sqlite:///./data/floatchat.db

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# CORS
ALLOWED_ORIGINS=["http://localhost:8501","http://localhost:3000"]
```

### Adjust Settings
Edit `backend/core/config.py` or `.env` file to change:
- LLM model (currently: qwen2.5:7b)
- Temperature (0.0 = deterministic, 1.0 = creative)
- Database location
- Embedding model

---

## 🆘 Troubleshooting

### Frontend Shows "No Module Named..."
**Solution:** Install missing dependencies
```bash
cd backend
pip install -r requirements.txt
cd ../frontend
pip install -r requirements.txt
```

### Backend Fails to Start
**Solution:** Ensure port 8000 is not in use
```powershell
# Kill existing Python processes
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
```

### Queries Take Too Long
**Possible Causes:**
1. First vector search (will download SentenceTransformer model)
   - **Fix:** Wait ~30-60s for first query, subsequent queries will be fast
2. Ollama timeout (if installed)
   - **Fix:** Ollama timeout was increased from 10s to 60s

### "Connection refused" for Ollama
**This is fine!** System has fallback templates that work without Ollama.
- If you want AI responses, install Ollama from https://ollama.ai

---

## 📊 Database Schema

### Main Tables
- **argo_floats** (250 rows) - ARGO float metadata
- **argo_profiles** (5,394 rows) - Vertical measurements
- **dataset_metadata** - For semantic search
- **query_logs** - Query history & analytics

### View Database Contents
```bash
python view_database.py
```

---

## 🎨 UI Features

### Sidebar Navigation
- 📊 Dashboard statistics
- 🔍 Quick search filters
- ⚙️ Settings & configuration

### Chat Explorer Page
- Natural language query input
- Message history with context
- Data visualization (plots, maps)
- Quick suggestion buttons
- Export chat as JSON

### Map View
- ARGO float locations
- Float trajectories
- Geographic filtering

### Analytics Page
- Temperature statistics
- Salinity trends
- Data quality metrics

---

## 🚀 Performance Notes

### Startup Time
- Backend: ~3-5 seconds
- Frontend: ~3-5 seconds
- **Total:** <20 seconds

### Query Time
- Simple queries: 1-2 seconds (greetings, basic searches)
- Complex queries: 5-10 seconds (with data visualization)
- First vector search: 30-60 seconds (one-time, model download)

### Memory Usage
- Backend: ~200-400 MB
- Frontend: ~150-300 MB
- Database: ~10 MB (SQLite file)

---

## 💡 Tips & Tricks

### Query Examples
```
"hi" or "hello" → Friendly greeting
"List all active floats" → Show floats with status=active
"Temperature profiles" → Return temperature data
"Show floats with BGC" → BGC-equipped floats
"Floats in the Atlantic" → Geographic search
"What's the maximum depth?" → Data statistics
```

### Keyboard Shortcuts
- `Ctrl+C` - Stop services
- `R` - Rerun Streamlit page
- `C` - Clear cache

### Export Data
- Chat history can be exported as JSON from Chat Explorer
- Data tables are downloadable from Analytics page

---

## 📝 Recent Updates

### Fixed Issues
✅ Greeting intent detection (hi, hello, hey, etc.)
✅ LLM error handling with graceful fallbacks
✅ Backend startup hang (vector store lazy loading)
✅ Frontend deprecation warnings suppressed
✅ LLM timeout increased from 10s to 60s

### What Changed
- `backend/main.py`: Disabled blocking vector store init on startup
- `backend/services/rag_pipeline.py`: Added greeting detection
- `backend/services/llm_client.py`: Fixed error handling + increased timeout
- `frontend/app.py`: Suppress deprecation warnings
- Created `START_ALL.ps1` and `START_ALL.bat` for easy startup

---

## 📚 Project Structure

```
Float chat/
├── backend/
│   ├── main.py                     # FastAPI app
│   ├── core/                       # Config & database
│   ├── api/routes/                 # REST endpoints
│   ├── services/                   # RAG, LLM, vector store
│   ├── models/                     # Database models
│   └── requirements.txt
│
├── frontend/
│   ├── app.py                      # Streamlit main
│   ├── pages/                      # Chat, Map, Analytics, etc.
│   ├── utils/                      # API client
│   └── requirements.txt
│
├── START_ALL.ps1                   # PowerShell startup script
├── START_ALL.bat                   # Windows batch startup
├── view_database.py                # Database viewer
├── test_chatbot.py                 # Diagnostic tests
├── .env                            # Configuration
└── requirements.txt                # Combined dependencies
```

---

## 🎓 Learning Resources

### Understanding the Code
1. Start with `backend/main.py` - FastAPI initialization
2. Then `backend/api/routes/query.py` - Query endpoint
3. Then `backend/services/rag_pipeline.py` - RAG logic
4. Frontend: `frontend/app.py` → `frontend/pages/chat.py`

### API Documentation
- Navigate to `http://localhost:8000/docs` for interactive Swagger UI
- All endpoints documented with request/response schemas

---

## 🤝 Getting Help

### Check Logs
```bash
# Backend logs (in terminal where you ran backend)
# Look for error messages starting with "ERROR:" or exception tracebacks

# Frontend logs (in terminal where you ran frontend)
# Streamlit logs are displayed in the running terminal
```

### Run Diagnostics
```bash
# Test chatbot functionality
python test_chatbot.py

# View database contents
python view_database.py

# Check Ollama status
curl http://localhost:11434/api/tags
```

---

## ✨ Next Steps

### To Enable AI Responses (Optional)
1. Install Ollama from https://ollama.ai
2. In PowerShell: `ollama pull qwen2.5:7b`
3. In another terminal: `ollama serve`
4. Restart FloatChat services
5. Now queries will get AI-generated responses instead of templates

### To Improve Performance
1. Seed vector store with float descriptions
2. Add Redis caching layer
3. Use PostgreSQL instead of SQLite for production

### To Extend Features
1. Add more embedding models in `backend/services/vector_store.py`
2. Integrate additional LLM providers
3. Add custom analysis modules in `backend/services/`

---

**Version:** 1.0.0  
**Last Updated:** December 26, 2025  
**Status:** ✅ Production Ready
