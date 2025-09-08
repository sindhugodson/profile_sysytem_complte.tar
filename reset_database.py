# reset_database.py - Drop and recreate vimala_db
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def reset_database():
    db_params = {
        'host': 'localhost',
        'user': 'vimala_user',
        'password': 'thinkpad',
        'port': 5432
    }

    try:
        # Connect to PostgreSQL server (not to vimala_db)
        conn = psycopg2.connect(dbname="postgres", **db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Terminate all existing connections
        cursor.execute("""
            SELECT pg_terminate_backend(pid)
            FROM pg_stat_activity
            WHERE datname = 'vimala_db' AND pid <> pg_backend_pid();
        """)

        # Drop database
        cursor.execute("DROP DATABASE IF EXISTS vimala_db;")
        print("Database 'vimala_db' dropped successfully!")

        # Recreate database
        cursor.execute("CREATE DATABASE vimala_db;")
        print("Database 'vimala_db' created successfully!")

        cursor.close()
        conn.close()
        print("✅ Database reset completed. Now run database_setup.py")

    except Exception as e:
        print(f"Error resetting database: {e}")

if __name__ == "__main__":
    reset_database()
