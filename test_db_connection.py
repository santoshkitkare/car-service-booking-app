import psycopg2

try:
    # Connect to PostgreSQL
    # Note: Connecting from host machine to Docker container on port 5433
    conn = psycopg2.connect(
        host="127.0.0.1",  # Use IPv4 explicitly
        port=5433,  # Docker PostgreSQL is mapped to 5433
        database="car_service_db",
        user="postgres",
        password="postgres"
    )
    
    # Create a cursor
    cur = conn.cursor()
    
    # Execute a test query
    cur.execute("SELECT version();")
    version = cur.fetchone()
    print("[SUCCESS] Connected to PostgreSQL!")
    print(f"PostgreSQL version: {version[0]}")
    
    # List all tables
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
    """)
    tables = cur.fetchall()
    print(f"\nTables in database: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Close connections
    cur.close()
    conn.close()
    print("\n[SUCCESS] Connection test completed!")
    
except Exception as e:
    print(f"[ERROR] Failed to connect to PostgreSQL: {e}")
    print("\nTroubleshooting:")
    print("1. Ensure Docker containers are running: docker ps")
    print("2. Check if port 5433 is available: netstat -an | findstr 5433")
    print("3. Verify PostgreSQL container logs: docker logs car_service_db")
