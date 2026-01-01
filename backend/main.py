"""
FloatChat Backend API
Main application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from core.config import settings
from core.database import engine, Base
from api.routes import ingest, query, visualize, health

# Create data directories
os.makedirs(settings.DATA_DIR, exist_ok=True)
os.makedirs(settings.NETCDF_DIR, exist_ok=True)
os.makedirs(settings.PARQUET_DIR, exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("🚀 Starting FloatChat Backend...")
    print(f"ℹ️ LLM Mode: {'Enabled' if settings.ENABLE_LLM else 'Disabled (Offline Mode)'}")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    
    # Skip vector store initialization on startup (lazy load on first query)
    # from services.vector_store import initialize_vector_store
    # await initialize_vector_store()
    print("✅ Vector store will initialize on first use")
    
    yield
    
    # Shutdown
    print("👋 Shutting down FloatChat Backend...")


# Initialize FastAPI app
app = FastAPI(
    title="FloatChat API",
    description="AI-Powered ARGO Ocean Data Discovery API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(ingest.router, prefix="/api/ingest", tags=["Data Ingestion"])
app.include_router(query.router, prefix="/api/query", tags=["Query & RAG"])
app.include_router(visualize.router, prefix="/api/visualize", tags=["Visualization"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FloatChat API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "operational"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
