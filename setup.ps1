# FloatChat - Complete Setup Script for Windows
# Run this script to set up the entire project

Write-Host "🌊 FloatChat Setup Script" -ForegroundColor Cyan
Write-Host "=========================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "⚠️  Virtual environment already exists" -ForegroundColor Yellow
} else {
    python -m venv venv
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements.txt
Write-Host "✅ Dependencies installed" -ForegroundColor Green

# Create .env file
Write-Host ""
Write-Host "Setting up environment variables..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "⚠️  .env file already exists" -ForegroundColor Yellow
} else {
    Copy-Item ".env.example" ".env"
    Write-Host "✅ .env file created from template" -ForegroundColor Green
    Write-Host "⚠️  Please edit .env file with your settings" -ForegroundColor Yellow
}

# Create data directories
Write-Host ""
Write-Host "Creating data directories..." -ForegroundColor Yellow
$directories = @(
    "data",
    "data\netcdf",
    "data\parquet",
    "data\uploads",
    "data\faiss_index",
    "logs"
)

foreach ($dir in $directories) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
        Write-Host "✅ Created $dir" -ForegroundColor Green
    }
}

# Check PostgreSQL
Write-Host ""
Write-Host "Checking PostgreSQL..." -ForegroundColor Yellow
$pgCheck = Get-Command psql -ErrorAction SilentlyContinue
if ($pgCheck) {
    Write-Host "✅ PostgreSQL found" -ForegroundColor Green
    Write-Host ""
    Write-Host "To create the database, run:" -ForegroundColor Cyan
    Write-Host "  psql -U postgres" -ForegroundColor White
    Write-Host "  CREATE DATABASE floatchat_db;" -ForegroundColor White
    Write-Host "  CREATE USER floatchat WITH PASSWORD 'floatchat_password';" -ForegroundColor White
    Write-Host "  GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;" -ForegroundColor White
    Write-Host "  \q" -ForegroundColor White
} else {
    Write-Host "⚠️  PostgreSQL not found in PATH" -ForegroundColor Yellow
    Write-Host "   Please install PostgreSQL 14+ from https://www.postgresql.org/download/windows/" -ForegroundColor Yellow
}

# Check Ollama
Write-Host ""
Write-Host "Checking Ollama..." -ForegroundColor Yellow
$ollamaCheck = Get-Command ollama -ErrorAction SilentlyContinue
if ($ollamaCheck) {
    Write-Host "✅ Ollama found" -ForegroundColor Green
    Write-Host ""
    Write-Host "To pull the LLM model, run:" -ForegroundColor Cyan
    Write-Host "  ollama pull qwen2.5:7b" -ForegroundColor White
} else {
    Write-Host "⚠️  Ollama not found" -ForegroundColor Yellow
    Write-Host "   Please install Ollama from https://ollama.ai/download" -ForegroundColor Yellow
}

# Summary
Write-Host ""
Write-Host "=========================" -ForegroundColor Cyan
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "=========================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your database credentials" -ForegroundColor White
Write-Host "2. Create PostgreSQL database (see instructions above)" -ForegroundColor White
Write-Host "3. Install and configure Ollama (see instructions above)" -ForegroundColor White
Write-Host "4. Seed the database:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   python scripts\seed_data.py" -ForegroundColor Gray
Write-Host "5. Start the backend:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   uvicorn main:app --reload --port 8000" -ForegroundColor Gray
Write-Host "6. Start the frontend (in new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   streamlit run app.py" -ForegroundColor Gray
Write-Host ""
Write-Host "📚 For detailed instructions, see QUICKSTART.md" -ForegroundColor Cyan
Write-Host ""
