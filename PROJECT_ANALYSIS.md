# FloatChat - Complete Project Analysis

**Last Updated:** December 26, 2025  
**Project:** AI-Powered ARGO Ocean Data Explorer (SIH 2025)

---

## 📋 Project Overview

**FloatChat** is a conversational interface for exploring ARGO ocean float data using natural language queries. It combines RAG (Retrieval-Augmented Generation) with a database of oceanographic measurements.

### Core Purpose
- Allow users to query ARGO float data naturally (e.g., "Show me temperature profiles near the equator")
- Retrieve relevant data from SQLite database
- Generate responses using LLM (Ollama - Qwen 2.5 7B)
- Visualize results in an interactive Streamlit dashboard

---

## 🏗️ Architecture Overview

### Technology Stack
- **Backend:** FastAPI (Python) on uvicorn, port 8000
- **Frontend:** Streamlit, port 8501
- **Database:** SQLite (file-based at `backend/data/floatchat.db`)
- **LLM:** Ollama (qwen2.5:7b model at `http://localhost:11434`)
- **Embeddings:** SentenceTransformers (all-MiniLM-L6-v2, 384 dimensions)
- **Vector Store:** FAISS (local index at `backend/data/faiss_index`)
- **Data Processing:** Pandas, XArray, NetCDF4, GeoPandas

### Directory Structure

```
Float chat/
├── backend/                    # FastAPI server
│   ├── main.py               # App entry point, lifespan events
│   ├── core/
│   │   ├── config.py         # Settings (Pydantic)
│   │   └── database.py       # SQLite engine & session
│   ├── models/
│   │   └── argo.py           # 4 DB tables: ArgoFloat, ArgoProfile, DatasetMetadata, QueryLog
│   ├── api/routes/
│   │   ├── query.py          # POST /api/query/natural-language
│   │   ├── health.py         # GET /api/health, /api/status
│   │   ├── ingest.py         # Data ingestion endpoints
│   │   └── visualize.py      # Visualization endpoints
│   └── services/
│       ├── llm_client.py     # Ollama client (generate, chat, check_health)
│       ├── rag_pipeline.py   # RAG logic (analyze_query, query_database, generate_response)
│       ├── vector_store.py   # FAISS index (search, add_documents)
│       ├── data_processor.py # NetCDF processing
│       └── visualization.py  # Chart generation
│
├── frontend/                   # Streamlit app
│   ├── app.py                # Main app (sidebar, page routing)
│   ├── pages/
│   │   ├── home.py           # Dashboard with stats
│   │   ├── chat.py           # Chat interface
│   │   ├── map_view.py       # Geospatial visualization
│   │   ├── analytics.py      # Data analytics
│   │   └── settings.py       # Configuration page
│   └── utils/
│       └── api_client.py     # HTTP requests to backend
│
├── database/                  # SQL setup
│   └── init.sql
├── data/                      # Data storage
│   ├── floatchat.db          # SQLite database
│   ├── faiss_index.*         # Vector index
│   ├── netcdf/               # NetCDF files
│   ├── parquet/              # Parquet files
│   └── uploads/              # User uploads
│
├── .env                       # Configuration
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # (Not currently used - DB is SQLite)
└── [docs]                     # Markdown documentation
```

---

## 🗄️ Database Schema

### Tables (4 total, all in SQLite)

#### 1. `argo_floats` (Metadata for ARGO floats)
```
- id (PK)
- float_id (UNIQUE, indexed) - e.g., "2900000"
- platform_number, wmo_id
- status (active/inactive/dead)
- deployment_date, last_update
- latitude, longitude (latest position)
- program, project, data_center
- has_temperature, has_salinity, has_bgc (booleans)
- created_at, updated_at
- Index: (latitude, longitude), (status, last_update)
```

**Current Data:** 250 floats total (172 active, 72 with BGC)

#### 2. `argo_profiles` (Vertical measurements)
```
- id (PK)
- profile_id (UNIQUE, indexed)
- float_id (FK to argo_floats)
- cycle_number
- measurement_date (indexed)
- latitude, longitude
- position_qc, data_mode (R/D/A)
- measurements (JSON) - {depth: [...], temp: [...], sal: [...], ...}
- bgc_data (JSON) - {oxygen: [...], chlorophyll: [...], ...}
- netcdf_file, parquet_file (references)
- created_at
- Index: (latitude, longitude), (measurement_date), (float_id, measurement_date)
```

**Current Data:** 5,394 profiles

#### 3. `dataset_metadata` (For semantic search)
```
- id (PK)
- float_id, profile_id (indexed)
- description, region, time_period, parameters (for embeddings)
- embedding_id (unique)
- Statistics: temp_min/max/mean, sal_min/max/mean, depth_min/max
- created_at
```

#### 4. `query_logs` (Analytics & debugging)
```
- id (PK)
- query_text
- query_type (natural_language/sql/api)
- results_count, execution_time_ms
- user_session, timestamp (indexed)
- retrieved_contexts, llm_response (JSON/text)
- success (boolean), error_message
```

**Current Data:** 14 queries logged (all successful)

---

## 🔄 Query Processing Flow (RAG Pipeline)

### Endpoint: `POST /api/query/natural-language`

**Request:**
```json
{
  "query": "hi",
  "session_id": "test",
  "max_results": 10,
  "include_context": true
}
```

**Processing Steps (in `services/rag_pipeline.py`):**

1. **Analyze Query** → `analyze_query(query)`
   - Detects intent (search, plot, compare, list, greeting)
   - Extracts entities: parameters, location, time_period, float_id, depth_range
   - Falls back to keyword matching if LLM unavailable
   - **Recent addition:** Greeting detection for "hi", "hello", etc.

2. **Retrieve Contexts** → `retrieve_contexts(query)`
   - Generates embedding from SentenceTransformer
   - Searches FAISS index (currently empty unless seeded)
   - Returns top 5 similar documents (with metadata)

3. **Query Database** → `query_database(analysis, db)`
   - Filters ArgoFloat/ArgoProfile based on analysis
   - Returns data: float_ids, coordinates, measurement dates
   - Currently returns first 10 rows if no specific filter

4. **Generate Response** → `generate_response(query, contexts, data, analysis)`
   - If intent == "greeting": Returns friendly greeting
   - Otherwise: Calls LLM with context + data + analysis
   - **Fallback:** If LLM fails (Ollama down), returns template response based on intent
   - Returns answer string

**Response:**
```json
{
  "query": "hi",
  "answer": "Hi — I'm FloatChat, your ARGO ocean data assistant...",
  "data": [],
  "context": ["Salinity measurements...", "Deep ocean temperature..."],
  "execution_time_ms": 6411,
  "timestamp": "2025-12-26T15:44:28"
}
```

---

## 🚀 Key Services

### 1. LLM Client (`llm_client.py`)
**Dependency:** Ollama running at `http://localhost:11434`

```python
llm_client.generate(prompt, temperature=0.7, max_tokens=2048)
llm_client.chat(messages, temperature=0.7)
llm_client.check_health()  # Checks if model is available
```

**Current Issue:** Ollama not running → Returns empty string (gracefully)

### 2. RAG Pipeline (`rag_pipeline.py`)
- **Query Analysis:** Keyword detection + LLM analysis (intent, entities)
- **Vector Search:** FAISS (currently minimal data)
- **Database Query:** SQLAlchemy ORM to filter floats/profiles
- **LLM Generation:** Context-aware responses with fallback templates

### 3. Vector Store (`vector_store.py`)
**Status:** Lazy-loaded (no longer initialized on startup to avoid hang)
- Uses FAISS for similarity search
- SentenceTransformer for embeddings (384 dims)
- Metadata stored alongside vectors

### 4. Data Processor (`data_processor.py`)
- Reads NetCDF files from ARGO sources
- Extracts float metadata + vertical profiles
- Stores in SQLite + Parquet (for efficient querying)
- Generates embeddings for semantic search

### 5. Frontend Client (`frontend/utils/api_client.py`)
- `query_natural_language(query, session_id, max_results)`
- `get_system_status()` → Returns stats (with cache fallback)
- `get_floats(status, has_bgc, limit)` → List floats
- `get_float_map_data()`, `get_profile_data()` → Visualizations

---

## 🎨 Frontend Pages

### 1. **Home** (`pages/home.py`)
- Dashboard with ARGO float statistics
- Quick action buttons
- System health checks

### 2. **Chat Explorer** (`pages/chat.py`)
- Text input for natural language queries
- Chat history with message bubbles
- Display retrieved data in tables/charts
- Quick suggestion buttons
- Export chat history as JSON

### 3. **Map View** (`pages/map_view.py`)
- Interactive geospatial visualization
- Float trajectories
- Current locations with status

### 4. **Analytics** (`pages/analytics.py`)
- Statistical summaries
- Trend charts
- Data quality metrics

### 5. **Settings** (`pages/settings.py`)
- User preferences
- API configuration
- Display options

---

## ⚙️ Configuration (`config.py`)

### Database
- **URL:** `sqlite:///./data/floatchat.db`
- No PostgreSQL (simplified)

### LLM
- **Model:** `qwen2.5:7b` (7B parameters)
- **Ollama Base:** `http://localhost:11434`
- **Temperature:** 0.7 (default)
- **Max Tokens:** 2048

### Embeddings
- **Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Dimensions:** 384
- **Use:** Vector search in FAISS

### CORS
- **Allowed Origins:** `http://localhost:8501`, `http://localhost:3000`

### Feature Flags
- ENABLE_ADMIN_PANEL: True
- ENABLE_DATA_DOWNLOAD: True
- ENABLE_3D_VISUALIZATION: False

---

## 🐛 Known Issues & Bottlenecks

### 1. **Startup Hang** (FIXED - Vector Store Initialization)
**Problem:** `initialize_vector_store()` in `main.py` was blocking startup
- SentenceTransformer downloads embeddings model (~27MB) on first use
- FAISS index creation was slow

**Solution:** Disabled vector store initialization on startup
- Now uses lazy loading (initialized on first query)
- `main.py` now skips `await initialize_vector_store()` in lifespan

### 2. **Ollama Dependency**
**Problem:** Ollama not running → Query fails silently
**Status:** Graceful fallback in place
- LLM client returns empty string if Ollama unreachable
- RAG pipeline uses template responses as fallback
- Queries still succeed with data-based replies

**Fix Needed:** Document Ollama setup and auto-detect requirement

### 3. **Vector Store Empty**
**Problem:** FAISS index has no documents (never seeded)
- Context retrieval returns empty list
- Relies entirely on keyword-based analysis

**Fix Needed:** 
- Seed vector store with sample data descriptions
- Or make semantic search optional

### 4. **Database URL Mismatch**
**Config says:** PostgreSQL at `localhost:5432`
**Actual:** SQLite at `backend/data/floatchat.db`
- Frontend/setup docs reference PostgreSQL (outdated)
- SQLite is simpler, works fine for current scale

---

## 📊 Current Data

| Metric | Count |
|--------|-------|
| ARGO Floats | 250 |
| Active Floats | 172 |
| BGC-Equipped Floats | 72 |
| Vertical Profiles | 5,394 |
| Queries Logged | 14 |
| Vector Embeddings | 0 (not yet seeded) |

---

## 🔗 Dependencies (Key)

```
FastAPI==0.109.0
Streamlit==1.31.0
SQLAlchemy==2.0.25  (ORM, uses SQLite driver)
Sentence-Transformers==2.3.1  (Embeddings)
FAISS-CPU==1.7.4  (Vector search)
XArray, NetCDF4, Pandas  (Data processing)
Ollama (external service - not in pip)
```

---

## 🎯 Performance Characteristics

### Startup Time
- **Backend:** ~5-10 seconds (now that vector store init is skipped)
- **Frontend:** ~3-5 seconds
- **Total:** <20 seconds for full stack

### Query Latency
- **Analyze Query:** <1 second (LLM or keyword fallback)
- **Database Query:** <100ms (SQLite, simple filter)
- **LLM Generation:** 2-10 seconds (Ollama depends on hardware)
- **Total:** 3-15 seconds end-to-end

### Memory Usage
- **Backend Process:** ~200-400 MB (depends on LLM)
- **Frontend Process:** ~150-300 MB
- **Database File:** ~10 MB (SQLite)
- **Vector Index:** ~5 MB (empty FAISS index)

---

## 🔄 Data Flow Diagram

```
User Query (Chat)
    ↓
[Frontend - Streamlit]
    ↓
HTTP POST /api/query/natural-language
    ↓
[Backend - FastAPI]
    ├→ Analyze Query (LLM or Keywords)
    ├→ Retrieve Contexts (FAISS - empty)
    ├→ Query Database (SQLite - filter)
    └→ Generate Response (LLM or Template)
    ↓
QueryResponse JSON
    ↓
[Frontend Display]
    ├→ Answer text
    ├→ Data table
    ├→ Charts (if visualization)
    └→ Context snippets
```

---

## 🔧 Recent Changes

1. **Greeting Intent Detection** (Today)
   - Added "greeting" intent to query analysis
   - Detects "hi", "hello", etc.
   - Returns friendly greeting instead of searching for floats

2. **Vector Store Lazy Loading** (Today)
   - Removed blocking `initialize_vector_store()` from startup
   - Will initialize on first query that needs embeddings
   - Reduced startup hang from 30+ seconds to <10 seconds

3. **Improved Error Handling** (Today)
   - LLM client returns `""` instead of `None` on error
   - RAG pipeline has robust fallback responses
   - Queries succeed even if Ollama is down

---

## 📝 Next Steps / Recommendations

1. **Test Full Stack**
   - Start backend, frontend, verify greeting works
   - Test regular data queries (e.g., "List active floats")
   - Check visualizations (map, charts)

2. **Setup Ollama** (Optional but recommended)
   - Install Ollama: https://ollama.ai
   - Pull model: `ollama pull qwen2.5:7b`
   - Run: `ollama serve` (in another terminal)
   - Enables AI responses instead of template fallback

3. **Seed Vector Store** (If semantic search needed)
   - Generate descriptions for all float/profile combinations
   - Add to FAISS index via API or script
   - Will improve context retrieval

4. **Fix Documentation**
   - Update setup guides (PostgreSQL → SQLite)
   - Add Ollama as optional but recommended
   - Document greeting/fallback behavior

5. **Performance Optimization**
   - Add caching layer for frequent queries
   - Index the database tables (already done)
   - Consider query result pagination

---

## 🎓 Understanding the Codebase

**For Backend Developers:**
1. Start: `backend/main.py` → understand FastAPI lifespan events
2. Then: `backend/api/routes/query.py` → REST API endpoint
3. Then: `backend/services/rag_pipeline.py` → Core RAG logic
4. Deep dive: Individual services (llm_client, vector_store, data_processor)

**For Frontend Developers:**
1. Start: `frontend/app.py` → Streamlit layout and routing
2. Then: `frontend/pages/chat.py` → Chat interface
3. Then: `frontend/utils/api_client.py` → Backend communication

**For Database/Data:**
1. Start: `backend/models/argo.py` → DB schema
2. Then: `backend/core/database.py` → Connection + ORM setup
3. View data: `python view_database.py` (in root)

---

## 📞 Contact & Support

For questions about this analysis, refer to:
- Project README: `README.md`
- API Docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:8501`

---

**Analysis Complete ✓**
