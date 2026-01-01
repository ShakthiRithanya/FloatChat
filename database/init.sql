-- Initialize FloatChat Database
-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";  -- For geospatial queries (optional)

-- Create indexes for performance
-- (Tables are created by SQLAlchemy, this is for additional setup)

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;

-- Create sample data (optional)
-- This will be populated by the data ingestion pipeline
