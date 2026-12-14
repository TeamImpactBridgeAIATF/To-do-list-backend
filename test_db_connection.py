#!/usr/bin/env python3
"""
Test database connection from remote locations.
Run this to verify PostgreSQL is accessible from outside your VPS.
"""
import sys
from sqlalchemy import create_engine, text

# Your database URL
DATABASE_URL = "postgresql://iblist_user:Iblist12%23@41.78.80.126:5432/iblist_db"

def test_connection():
    """Test database connectivity"""
    try:
        print("🔍 Testing database connection...")
        print(f"📍 URL: {DATABASE_URL.replace('Iblist12%23', '***')}")
        
        # Create engine
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connection successful!")
            print(f"📊 PostgreSQL version: {version}")
            
            # Test if tables exist
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result]
            print(f"📋 Tables found: {', '.join(tables) if tables else 'None'}")
            
        return True
        
    except Exception as e:
        print(f"❌ Connection failed!")
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
