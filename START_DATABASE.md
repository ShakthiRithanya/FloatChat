# How to Start PostgreSQL Database

## 🔴 Current Issue
The PostgreSQL database is **not running**. The database viewer and backend need PostgreSQL to be running on port 5432.

## ✅ Solution: Start PostgreSQL

### Option 1: Start PostgreSQL as a Windows Service (Recommended)

1. **Open Services** (Run as Administrator):
   - Press `Win + R`
   - Type: `services.msc`
   - Press Enter

2. **Find PostgreSQL Service**:
   - Look for a service named like:
     - `postgresql-x64-17`
     - `PostgreSQL 17 Server`
     - Or similar

3. **Start the Service**:
   - Right-click on the PostgreSQL service
   - Click "Start"
   - Set "Startup type" to "Automatic" if you want it to start automatically

### Option 2: Start PostgreSQL Manually

Open PowerShell as Administrator and run:

```powershell
# Start PostgreSQL server
& "C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe" start -D "C:\Program Files\PostgreSQL\17\data"
```

### Option 3: Use Docker (If Docker is installed)

If you have Docker installed, you can use the provided docker-compose.yml:

```powershell
# Start only the PostgreSQL container
docker compose up -d postgres

# Or start all services
docker compose up -d
```

## 🔍 Verify PostgreSQL is Running

After starting PostgreSQL, verify it's running:

```powershell
# Check if port 5432 is listening
Test-NetConnection -ComputerName localhost -Port 5432

# Or check the service status
Get-Service | Where-Object {$_.Name -like "*postgres*"}
```

## 📊 After PostgreSQL Starts

Once PostgreSQL is running:

1. **Refresh the Database Viewer**: Go to http://localhost:8502 and refresh the page
2. **The backend should connect**: The backend at http://localhost:8000 will connect to the database
3. **Check database tables**: You should see tables in the database viewer

## 🗄️ Database Connection Details

- **Host**: localhost
- **Port**: 5432
- **Database**: floatchat_db
- **Username**: floatchat
- **Password**: floatchat_password

## ⚠️ If Database Doesn't Exist

If the `floatchat_db` database doesn't exist yet, create it:

```powershell
# Connect to PostgreSQL
& "C:\Program Files\PostgreSQL\17\bin\psql.exe" -U postgres

# Then run these SQL commands:
CREATE DATABASE floatchat_db;
CREATE USER floatchat WITH PASSWORD 'floatchat_password';
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;
\q
```

Or run the provided setup script:

```powershell
cd backend
python scripts\seed_data.py
```

## 🚀 Quick Start Command

**The easiest way** (requires Administrator privileges):

```powershell
# Start PostgreSQL service
Start-Service -Name "postgresql-x64-17"

# Wait a few seconds, then refresh the database viewer
```

---

**Note**: You need to start PostgreSQL **before** the database viewer and backend can connect to it.
