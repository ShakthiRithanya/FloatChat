# FloatChat - Quick Start Guide

## 🚀 Quick Setup (Windows)

### 1. Install Prerequisites

**Python 3.10+**
```powershell
# Check Python version
python --version
```

**PostgreSQL 14+**
- Download from: https://www.postgresql.org/download/windows/
- Install and remember your password

**Ollama (for LLM)**
- Download from: https://ollama.ai/download
- Install and run: `ollama pull qwen2.5:7b`

### 2. Setup Project

```powershell
# Navigate to project directory
cd "C:\Users\5530\OneDrive\Desktop\Float chat"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```powershell
# Copy environment template
copy .env.example .env

# Edit .env file with your settings
notepad .env
```

**Important settings to update:**
- `DATABASE_URL`: Update with your PostgreSQL credentials
- `POSTGRES_PASSWORD`: Your PostgreSQL password

### 4. Initialize Database

```powershell
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE floatchat_db;
CREATE USER floatchat WITH PASSWORD 'floatchat_password';
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;
\q

# Seed sample data
cd backend
python scripts\seed_data.py
```

### 5. Start Services

**Terminal 1 - Backend:**
```powershell
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
streamlit run app.py
```

**Terminal 3 - Ollama (if not running):**
```powershell
ollama serve
```

### 6. Access Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🐳 Docker Setup (Alternative)

```powershell
# Start all services with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📊 Upload Data

1. Go to **Settings** page in the frontend
2. Upload ARGO NetCDF files (.nc)
3. Wait for processing to complete
4. Explore data in **Chat** or **Map View**

## 🔍 Example Queries

Try these in the Chat Explorer:

- "Show me all active ARGO floats"
- "List floats with BGC sensors"
- "Plot temperature profiles in the Indian Ocean"
- "Show me salinity data near the equator"

## 🛠️ Troubleshooting

**Backend won't start:**
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Check port 8000 is not in use

**Frontend can't connect:**
- Ensure backend is running on port 8000
- Check BACKEND_URL in frontend

**LLM not responding:**
- Verify Ollama is running: `ollama list`
- Pull model: `ollama pull qwen2.5:7b`
- Check OLLAMA_BASE_URL in .env

## 📚 Next Steps

1. **Upload Real Data**: Get ARGO NetCDF files from:
   - ftp://ftp.ifremer.fr/ifremer/argo
   - https://incois.gov.in/OON/

2. **Customize**: Modify prompts in `backend/services/rag_pipeline.py`

3. **Deploy**: Use Docker Compose for production deployment

## 🤝 Support

For issues or questions:
- Check logs in `logs/floatchat.log`
- Review API docs at http://localhost:8000/docs
- Contact your team

---

**Happy Exploring! 🌊**
