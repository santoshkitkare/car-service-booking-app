"""Initialize the database schema"""
from app.db.client import init_db, engine
from sqlalchemy import text

def main():
    print("Initializing database...")
    
    # Test connection first
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"Connected to: {version}")
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return
    
    # Initialize tables
    try:
        init_db()
        print("Database tables created successfully!")
        
        # Verify tables were created
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = result.fetchall()
            print(f"\nCreated tables ({len(tables)}):")
            for table in tables:
                print(f"  - {table[0]}")
                
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    main()
