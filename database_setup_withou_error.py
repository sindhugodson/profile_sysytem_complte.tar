# database_setup.py - Database initialization and sample data
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL','postgresql+psycopg2://vimala_user:alumni123@localhost:5432/vimala_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
def create_database():
    """Create the PostgreSQL database if it doesn't exist"""
    import psycopg2
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
    db_params = {
        'host': 'localhost',
        'user': 'vimala_user',
        'password': 'alumni123',
        'port': 5432
    }
    
    try:
        conn = psycopg2.connect(**db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'alumni_meet'")
        exists = cursor.fetchone()
        if not exists:
            cursor.execute('CREATE DATABASE alumni_meet')
            print("Database 'alumni_meet' created successfully!")
        else:
            print("Database 'alumni_meet' already exists.")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")
def setup_database():
    """Setup database tables and initial data"""
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created successfully!")
            from app_without_error import User
            
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin = User(
                    username='admin',
                    email='admin@alumnimeet.com',
                    full_name='Admin User',
                    batch_year=2020,
                    chapter='global',
                    position='System Administrator',
                    company='Alumni Meet',
                    industry='technology'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                print("Admin user created (username: admin, password: admin123)")
            
            print("Database setup completed successfully!")
        except Exception as e:
            print(f"Error setting up database: {e}")
            db.session.rollback()
if __name__ == '__main__':
    create_database()
    setup_database()