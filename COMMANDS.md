# 🚀 FloatChat - Quick Start Commands

## Windows PowerShell Commands

### 1️⃣ Initial Setup (One-time)

```powershell
# Navigate to project
cd "C:\Users\5530\OneDrive\Desktop\Float chat"

# Run automated setup
.\setup.ps1

# OR Manual setup:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

### 2️⃣ Database Setup (One-time)

```powershell
# Start PostgreSQL (if not running)
# Then create database:
psql -U postgres
```

```sql
CREATE DATABASE floatchat_db;
CREATE USER floatchat WITH PASSWORD 'floatchat_password';
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;
\q
```

```powershell
# Seed sample data
cd backend
python scripts\seed_data.py
cd ..
```

### 3️⃣ Install Ollama & LLM (One-time)

```powershell
# Download Ollama from: https://ollama.ai/download
# After installation:
ollama pull qwen2.5:7b

# Verify
ollama list
```

### 4️⃣ Start Application (Every time)

**Option A: Three Terminals**

```powershell
# Terminal 1 - Backend
cd "C:\Users\5530\OneDrive\Desktop\Float chat\backend"
..\venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000

# Terminal 2 - Frontend
cd "C:\Users\5530\OneDrive\Desktop\Float chat\frontend"
..\venv\Scripts\Activate.ps1
streamlit run app.py

# Terminal 3 - Ollama (if not auto-started)
ollama serve
```

**Option B: Docker (Recommended for production)**

```powershell
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### 5️⃣ Access Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📝 Common Commands

### Development

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install new package
pip install package-name
pip freeze > requirements.txt

# Run tests (when implemented)
cd backend
pytest tests/ -v

# Format code
black .
isort .
```

### Database

```powershell
# Connect to database
psql -U floatchat -d floatchat_db

# Reset database (WARNING: Deletes all data)
psql -U postgres
DROP DATABASE floatchat_db;
CREATE DATABASE floatchat_db;
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;
\q

# Re-seed data
cd backend
python scripts\seed_data.py
```

### Docker

```powershell
# Build images
docker-compose build

# Start specific service
docker-compose up backend

# View service logs
docker-compose logs -f backend

# Execute command in container
docker-compose exec backend python scripts/seed_data.py

# Remove all containers and volumes
docker-compose down -v
```

### Data Management

```powershell
# Create data directories
mkdir data\netcdf, data\parquet, data\uploads, data\faiss_index, logs

# Clear uploaded files
Remove-Item data\uploads\* -Force

# Clear vector index
Remove-Item data\faiss_index\* -Force
```

---

## 🐛 Troubleshooting Commands

### Check Services

```powershell
# Check if ports are in use
netstat -ano | findstr :8000
netstat -ano | findstr :8501
netstat -ano | findstr :5432

# Check PostgreSQL status
Get-Service -Name postgresql*

# Check Ollama
ollama list
curl http://localhost:11434/api/tags
```

### Fix Common Issues

```powershell
# Port already in use - Kill process
# Find PID from netstat output, then:
taskkill /PID <PID> /F

# Python module not found
pip install -r requirements.txt --force-reinstall

# Database connection error
# Check .env file has correct DATABASE_URL
notepad .env

# Clear Python cache
Get-ChildItem -Path . -Include __pycache__ -Recurse -Force | Remove-Item -Force -Recurse
Get-ChildItem -Path . -Include *.pyc -Recurse -Force | Remove-Item -Force
```

---

## 📊 Useful Queries

### Test Backend

```powershell
# Health check
curl http://localhost:8000/api/health

# System status
curl http://localhost:8000/api/status

# Get floats
curl http://localhost:8000/api/query/floats?limit=10
```

### Test Frontend

```powershell
# Just open browser to:
start http://localhost:8501
```

---

## 🔄 Update & Maintenance

```powershell
# Pull latest changes (if using Git)
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Backup database
pg_dump -U floatchat floatchat_db > backup_$(Get-Date -Format "yyyyMMdd_HHmmss").sql

# Restore database
psql -U floatchat floatchat_db < backup_20251224_120000.sql
```

---

## 📦 Production Deployment

```powershell
# Build for production
docker-compose -f docker-compose.yml build

# Start in production mode
docker-compose -f docker-compose.yml up -d

# View production logs
docker-compose logs -f --tail=100

# Monitor resources
docker stats
```

---

## 💡 Tips

1. **Always activate virtual environment** before running Python commands
2. **Keep terminals organized**: Label them (Backend, Frontend, Ollama)
3. **Check logs** if something doesn't work: `logs\floatchat.log`
4. **Use Docker** for easier deployment and consistency
5. **Seed sample data** before demo to have something to show

---

## 🆘 Quick Help

**Backend won't start?**
```powershell
cd backend
python -c "from core.config import settings; print(settings.DATABASE_URL)"
```

**Frontend can't connect?**
```powershell
curl http://localhost:8000/api/health
```

**Database issues?**
```powershell
psql -U floatchat -d floatchat_db -c "SELECT COUNT(*) FROM argo_floats;"
```

**LLM not responding?**
```powershell
ollama run qwen2.5:7b "Hello"
```

---

**Need more help?** Check:
- `README.md` - Project overview
- `QUICKSTART.md` - Detailed setup guide
- `API_DOCUMENTATION.md` - API reference
- `PROJECT_STRUCTURE.md` - File organization

**Happy coding! 🌊**
