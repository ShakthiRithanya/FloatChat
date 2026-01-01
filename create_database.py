"""
Quick database setup script
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Connect to PostgreSQL server
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    user="postgres",
    password="floatchat_password"  # Change if you used a different password
)
conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
cursor = conn.cursor()

try:
    # Create database
    cursor.execute("CREATE DATABASE floatchat_db;")
    print("✅ Database 'floatchat_db' created successfully")
except Exception as e:
    if "already exists" in str(e):
        print("ℹ️  Database 'floatchat_db' already exists")
    else:
        print(f"Error creating database: {e}")

try:
    # Create user
    cursor.execute("CREATE USER floatchat WITH PASSWORD 'floatchat_password';")
    print("✅ User 'floatchat' created successfully")
except Exception as e:
    if "already exists" in str(e):
        print("ℹ️  User 'floatchat' already exists")
    else:
        print(f"Error creating user: {e}")

try:
    # Grant privileges
    cursor.execute("GRANT ALL PRIVILEGES ON DATABASE floatchat_db TO floatchat;")
    print("✅ Privileges granted successfully")
except Exception as e:
    print(f"Error granting privileges: {e}")

cursor.close()
conn.close()

print("\n🎉 Database setup complete!")
