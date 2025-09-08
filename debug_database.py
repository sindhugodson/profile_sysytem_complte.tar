
#!/usr/bin/env python3
# debug_database.py - FIXED version for newer SQLAlchemy

import traceback
import psycopg2
from sqlalchemy import text

def test_postgresql_connection():
    """Test basic PostgreSQL connection"""
    try:
        conn = psycopg2.connect(
            host='localhost',
            user='vimala_user',
            password='thinkpad',
            database='vimala_db',
            port=5432
        )
        print("✓ Raw PostgreSQL connection successful")
        
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✓ PostgreSQL version: {version[0]}")
        
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()
        print(f"✓ Connected to database: {db_name[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ PostgreSQL connection failed: {e}")
        return False

def test_flask_db_connection():
    """Test Flask SQLAlchemy connection - FIXED for newer SQLAlchemy"""
    try:
        from app import app, db, User
        from datetime import datetime
        
        with app.app_context():
            print("Testing Flask database connection...")
            
            # FIXED: Use text() for raw SQL queries
            result = db.session.execute(text("SELECT 1")).scalar()
            print(f"✓ Flask database connection successful: {result}")
            
            # Check tables exist - FIXED
            tables = db.session.execute(text("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)).fetchall()
            
            table_names = [table[0] for table in tables]
            print(f"✓ Found tables: {table_names}")
            
            # Check users table - FIXED
            if 'users' in table_names:
                user_count = db.session.execute(text("SELECT COUNT(*) FROM users")).scalar()
                print(f"✓ Users table has {user_count} records")
                
                if user_count > 0:
                    users = db.session.execute(text("SELECT username, email FROM users LIMIT 5")).fetchall()
                    print("✓ Sample users:")
                    for user in users:
                        print(f"  - {user[0]} ({user[1]})")
                else:
                    print("! Users table is empty - this is why login fails")
            else:
                print("✗ Users table not found")
            
            return True
            
    except Exception as e:
        print(f"✗ Flask database connection failed: {e}")
        traceback.print_exc()
        return False

def create_test_user():
    """Create a test user for login"""
    try:
        from app import app, db, User
        
        with app.app_context():
            # Check if test user exists
            existing_user = User.query.filter(
                (User.username == 'testuser') | (User.email == 'test@example.com')
            ).first()
            
            if existing_user:
                print("✓ Test user already exists")
                return True
            
            # Create test user
            test_user = User(
                username='testuser',
                email='test@example.com',
                full_name='Test User',
                batch_year=2020,
                chapter='usa-east',
                position='Software Engineer',
                company='Test Company',
                industry='technology'
            )
            test_user.set_password('test123')
            
            db.session.add(test_user)
            db.session.commit()
            
            print("✓ Test user created successfully!")
            print("Login credentials: testuser / test123")
            return True
            
    except Exception as e:
        print(f"✗ Failed to create test user: {e}")
        traceback.print_exc()
        return False

def fix_health_endpoint():
    """Test what's wrong with health endpoint - FIXED"""
    try:
        from app import app, db
        from datetime import datetime
        
        with app.app_context():
            print("Testing health endpoint logic...")
            
            # FIXED: Use text() for raw SQL
            result = db.session.execute(text('SELECT 1')).scalar()
            print(f"✓ Health check query successful: {result}")
            
            response_data = {
                'success': True,
                'message': 'API is healthy',
                'database': 'connected',
                'timestamp': datetime.utcnow().isoformat()
            }
            print(f"✓ Health response would be: {response_data}")
            return True
            
    except Exception as e:
        print(f"✗ Health endpoint logic failed: {e}")
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("=== Alumni Meet Database Debug (FIXED) ===\n")
    
    print("1. Testing PostgreSQL connection...")
    pg_ok = test_postgresql_connection()
    print()
    
    print("2. Testing Flask database connection...")
    flask_ok = test_flask_db_connection()
    print()
    
    if flask_ok:
        print("3. Testing health endpoint logic...")
        health_ok = fix_health_endpoint()
        print()
        
        print("4. Creating test user...")
        user_ok = create_test_user()
        print()
        
        if user_ok:
            print("=== SOLUTION ===")
            print("Your database is working! Try logging in with:")
            print("Username: testuser")
            print("Password: test123")
            print("\nIf this works, the issue was just no users in the database.")
    else:
        print("=== DATABASE ISSUE DETECTED ===")
        print("Your database connection is failing.")
        print("Check:")
        print("1. Is PostgreSQL running? sudo systemctl status postgresql")
        print("2. Does the database exist? psql -U vimala_user -d vimala_db")
        print("3. Are credentials correct in app.py?")
        
# #!/usr/bin/env python3
# # debug_database.py - Check what's wrong with the database

# import traceback
# import psycopg2

# def test_postgresql_connection():
#     """Test basic PostgreSQL connection"""
#     try:
#         conn = psycopg2.connect(
#             host='localhost',
#             user='vimala_user',
#             password='thinkpad',
#             database='vimala_db',
#             port=5432
#         )
#         print("✓ Raw PostgreSQL connection successful")
        
#         cursor = conn.cursor()
#         cursor.execute("SELECT version();")
#         version = cursor.fetchone()
#         print(f"✓ PostgreSQL version: {version[0]}")
        
#         cursor.execute("SELECT current_database();")
#         db_name = cursor.fetchone()
#         print(f"✓ Connected to database: {db_name[0]}")
        
#         cursor.close()
#         conn.close()
#         return True
        
#     except Exception as e:
#         print(f"✗ PostgreSQL connection failed: {e}")
#         return False

# def test_flask_db_connection():
#     """Test Flask SQLAlchemy connection"""
#     try:
#         from app import app, db, User
        
#         with app.app_context():
#             print("Testing Flask database connection...")
            
#             # Test basic connection
#             result = db.session.execute("SELECT 1").scalar()
#             print(f"✓ Flask database connection successful: {result}")
            
#             # Check tables exist
#             tables = db.session.execute("""
#                 SELECT table_name FROM information_schema.tables 
#                 WHERE table_schema = 'public'
#             """).fetchall()
            
#             table_names = [table[0] for table in tables]
#             print(f"✓ Found tables: {table_names}")
            
#             # Check users table
#             if 'users' in table_names:
#                 user_count = db.session.execute("SELECT COUNT(*) FROM users").scalar()
#                 print(f"✓ Users table has {user_count} records")
                
#                 if user_count > 0:
#                     users = db.session.execute("SELECT username, email FROM users LIMIT 5").fetchall()
#                     print("✓ Sample users:")
#                     for user in users:
#                         print(f"  - {user[0]} ({user[1]})")
#                 else:
#                     print("! Users table is empty - this is why login fails")
#             else:
#                 print("✗ Users table not found")
            
#             return True
            
#     except Exception as e:
#         print(f"✗ Flask database connection failed: {e}")
#         traceback.print_exc()
#         return False

# def create_test_user():
#     """Create a test user for login"""
#     try:
#         from app import app, db, User
        
#         with app.app_context():
#             # Check if test user exists
#             existing_user = User.query.filter(
#                 (User.username == 'testuser') | (User.email == 'test@example.com')
#             ).first()
            
#             if existing_user:
#                 print("✓ Test user already exists")
#                 return True
            
#             # Create test user
#             test_user = User(
#                 username='testuser',
#                 email='test@example.com',
#                 full_name='Test User',
#                 batch_year=2020,
#                 chapter='usa-east',
#                 position='Software Engineer',
#                 company='Test Company',
#                 industry='technology'
#             )
#             test_user.set_password('test123')
            
#             db.session.add(test_user)
#             db.session.commit()
            
#             print("✓ Test user created successfully!")
#             print("Login credentials: testuser / test123")
#             return True
            
#     except Exception as e:
#         print(f"✗ Failed to create test user: {e}")
#         traceback.print_exc()
#         return False

# def fix_health_endpoint():
#     """Test what's wrong with health endpoint"""
#     try:
#         from app import app, db
        
#         with app.app_context():
#             print("Testing health endpoint logic...")
            
#             # This is what the health endpoint does
#             result = db.session.execute('SELECT 1').scalar()
#             print(f"✓ Health check query successful: {result}")
            
#             response_data = {
#                 'success': True,
#                 'message': 'API is healthy',
#                 'database': 'connected',
#                 'timestamp': datetime.utcnow().isoformat()
#             }
#             print(f"✓ Health response would be: {response_data}")
#             return True
            
#     except Exception as e:
#         print(f"✗ Health endpoint logic failed: {e}")
#         traceback.print_exc()
#         return False

# if __name__ == '__main__':
#     print("=== Alumni Meet Database Debug ===\n")
    
#     print("1. Testing PostgreSQL connection...")
#     pg_ok = test_postgresql_connection()
#     print()
    
#     print("2. Testing Flask database connection...")
#     flask_ok = test_flask_db_connection()
#     print()
    
#     if flask_ok:
#         print("3. Testing health endpoint logic...")
#         health_ok = fix_health_endpoint()
#         print()
        
#         print("4. Creating test user...")
#         user_ok = create_test_user()
#         print()
        
#         if user_ok:
#             print("=== SOLUTION ===")
#             print("Your database is working! Try logging in with:")
#             print("Username: testuser")
#             print("Password: test123")
#             print("\nIf this works, the issue was just no users in the database.")
#     else:
#         print("=== DATABASE ISSUE DETECTED ===")
#         print("Your database connection is failing.")
#         print("Check:")
#         print("1. Is PostgreSQL running? sudo systemctl status postgresql")
#         print("2. Does the database exist? psql -U vimala_user -d vimala_db")
#         print("3. Are credentials correct in app.py?")