"""
Database models for ARGO float data
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base


class ArgoFloat(Base):
    """ARGO Float metadata"""
    __tablename__ = "argo_floats"
    
    id = Column(Integer, primary_key=True, index=True)
    float_id = Column(String(50), unique=True, index=True, nullable=False)
    platform_number = Column(String(50))
    wmo_id = Column(String(50), index=True)
    
    # Status
    status = Column(String(20), default="active")  # active, inactive, dead
    deployment_date = Column(DateTime)
    last_update = Column(DateTime)
    
    # Location (latest)
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Metadata
    program = Column(String(100))
    project = Column(String(100))
    data_center = Column(String(100))
    
    # Capabilities
    has_temperature = Column(Integer, default=1)
    has_salinity = Column(Integer, default=1)
    has_bgc = Column(Integer, default=0)
    
    # Relationships
    profiles = relationship("ArgoProfile", back_populates="float", cascade="all, delete-orphan")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_float_location', 'latitude', 'longitude'),
        Index('idx_float_status', 'status', 'last_update'),
    )


class ArgoProfile(Base):
    """ARGO Profile data"""
    __tablename__ = "argo_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(String(100), unique=True, index=True, nullable=False)
    float_id = Column(Integer, ForeignKey("argo_floats.id"), nullable=False)
    
    # Temporal
    cycle_number = Column(Integer)
    measurement_date = Column(DateTime, index=True)
    
    # Spatial
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Data quality
    position_qc = Column(Integer)
    data_mode = Column(String(1))  # R=realtime, D=delayed, A=adjusted
    
    # Data storage (JSON for flexibility)
    measurements = Column(JSON)  # {depth: [values], temp: [values], sal: [values], ...}
    
    # BGC parameters (if available)
    bgc_data = Column(JSON)  # {oxygen: [...], chlorophyll: [...], ...}
    
    # File reference
    netcdf_file = Column(String(500))
    parquet_file = Column(String(500))
    
    # Relationships
    float = relationship("ArgoFloat", back_populates="profiles")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_profile_location', 'latitude', 'longitude'),
        Index('idx_profile_date', 'measurement_date'),
        Index('idx_profile_float_date', 'float_id', 'measurement_date'),
    )


class DatasetMetadata(Base):
    """Metadata for vector embeddings and semantic search"""
    __tablename__ = "dataset_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Identifiers
    float_id = Column(String(50), index=True)
    profile_id = Column(String(100), index=True)
    
    # Descriptive text for embeddings
    description = Column(Text)
    region = Column(String(100))
    time_period = Column(String(100))
    parameters = Column(String(500))
    
    # Embedding reference
    embedding_id = Column(String(100), unique=True, index=True)
    
    # Statistics (for quick filtering)
    temp_min = Column(Float)
    temp_max = Column(Float)
    temp_mean = Column(Float)
    sal_min = Column(Float)
    sal_max = Column(Float)
    sal_mean = Column(Float)
    depth_min = Column(Float)
    depth_max = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_metadata_region', 'region'),
        Index('idx_metadata_params', 'parameters'),
    )


class QueryLog(Base):
    """Log of user queries for analytics"""
    __tablename__ = "query_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Query details
    query_text = Column(Text, nullable=False)
    query_type = Column(String(50))  # natural_language, sql, api
    
    # Results
    results_count = Column(Integer)
    execution_time_ms = Column(Float)
    
    # Context
    user_session = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # RAG details
    retrieved_contexts = Column(JSON)
    llm_response = Column(Text)
    
    success = Column(Integer, default=1)
    error_message = Column(Text)
