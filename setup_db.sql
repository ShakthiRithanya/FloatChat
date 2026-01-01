-- Create FloatChat database and user
CREATE DATABASE floatchat_db;
CREATE USER floatchat WITH PASSWORD 'floatchat_password';
GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;
