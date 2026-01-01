# 🚀 FloatChat - Quick Start Guide

## Current Status

✅ **Frontend is running** at http://localhost:8501  
❌ **Backend is NOT running** (this is causing the "no data" errors)

---

## How to Fix the "No Data" Error

The frontend is trying to connect to the backend at `localhost:8000`, but the backend server is not running. Here's how to start it:

### Option 1: Start Backend (Recommended)

Open a **new terminal** and run:

```powershell
# Navigate to backend directory
cd "C:\Users\5530\OneDrive\Desktop\Float chat\backend"

# Activate virtual environment
..\venv\Scripts\activate

# Start the backend server
uvicorn main:app --reload --port 8000
```

### Option 2: Use Without Backend (Demo Mode)

The frontend will work in "demo mode" without the backend, showing:
- Cached/default statistics in the sidebar
- "No Data Available" messages on Analytics and Map pages
- Chat will show connection errors

This is fine for viewing the **UI/UX design**, but you won't have real data.

---

## Full Startup Sequence

For the complete FloatChat experience, you need 3 services running:

### 1. **Database** (PostgreSQL)
```powershell
# Make sure PostgreSQL service is running
# Check Windows Services or start it manually
```

### 2. **Backend** (FastAPI)
```powershell
cd "C:\Users\5530\OneDrive\Desktop\Float chat\backend"
..\venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

### 3. **Frontend** (Streamlit) ✅ Already Running
```powershell
# Already running at http://localhost:8501
```

---

## What You Can Do Right Now

Even without the backend, you can:

✅ **View the Premium UI/UX** - All pages have the new design  
✅ **Navigate Between Pages** - Home, Chat, Map, Analytics, Settings  
✅ **See the Glassmorphic Design** - Modern cards, gradients, animations  
✅ **Experience Smooth Animations** - Hover effects, transitions  
✅ **Explore the Dark Theme** - Professional color scheme  

---

## Troubleshooting

### Error: "Connection refused" or "No data"
**Cause**: Backend is not running  
**Solution**: Start the backend server (see Option 1 above)

### Error: "Database connection failed"
**Cause**: PostgreSQL is not running  
**Solution**: Start PostgreSQL service

### Error: HTML/Markdown rendering issues
**Cause**: Browser caching or Streamlit cache  
**Solution**: 
1. Refresh the page (Ctrl+F5)
2. Clear Streamlit cache: Click "☰" → "Clear cache"
3. Restart Streamlit server

---

## Quick Commands

### Stop Current Frontend
Press `Ctrl+C` in the terminal running Streamlit

### Restart Frontend
```powershell
cd "C:\Users\5530\OneDrive\Desktop\Float chat\frontend"
..\venv\Scripts\python.exe -m streamlit run app.py
```

### Check if Backend is Running
Open http://localhost:8000/docs in your browser  
If it loads, backend is running!

---

## For SIH 2025 Demo

If you're demoing the UI/UX transformation:
1. ✅ Frontend is enough to show the design
2. ✅ Navigate through all pages to showcase the premium UI
3. ✅ Highlight the glassmorphism, gradients, and animations
4. ❌ Don't try to use chat or analytics without backend

If you're demoing the full functionality:
1. ✅ Start all 3 services (Database, Backend, Frontend)
2. ✅ Upload sample ARGO data via Settings page
3. ✅ Use chat to query the data
4. ✅ View analytics and maps

---

## Current Frontend URL

**http://localhost:8501**

Open this in your browser to see the transformed UI! 🎨✨
