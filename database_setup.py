# database_setup.py - Enhanced Database initialization with profile fields
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://vimala_user:thinkpad@localhost/vimala_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Import the models from your main app
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    batch_year = db.Column(db.Integer, nullable=False)
    chapter = db.Column(db.String(50), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    industry = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100))
    bio = db.Column(db.Text)
    
    # Enhanced profile fields
    phone = db.Column(db.String(20))
    linkedin = db.Column(db.String(200))
    website = db.Column(db.String(200))
    experience = db.Column(db.String(20))
    profile_completeness = db.Column(db.Integer, default=0)
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

class LoginSession(db.Model):
    __tablename__ = 'login_sessions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    login_time = db.Column(db.DateTime, default=datetime.utcnow)
    logout_time = db.Column(db.DateTime)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)

class Job(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(100))
    salary_range = db.Column(db.String(50))
    job_type = db.Column(db.String(50), default='Full-time')
    is_remote = db.Column(db.Boolean, default=False)
    skills = db.Column(db.JSON)
    posted_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    posted_by_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Business(db.Model):
    __tablename__ = 'businesses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))
    website = db.Column(db.String(200))
    services = db.Column(db.JSON)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    owner_name = db.Column(db.String(100))
    owner_batch = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    event_date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200))
    chapter = db.Column(db.String(50), default='global')
    organizer_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    organizer_name = db.Column(db.String(100))
    max_attendees = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

def create_database():
    """Create the PostgreSQL database if it doesn't exist"""
    import psycopg2
    from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
    
    db_params = {
        'host': 'localhost',
        'user': 'vimala_user', 
        'password': 'thinkpad',
        'port': 5432
    }
    
    try:
        conn = psycopg2.connect(**db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'vimala_db'")
        exists = cursor.fetchone()
        if not exists:
            cursor.execute('CREATE DATABASE vimala_db')
            print("Database 'vimala_db' created successfully!")
        else:
            print("Database 'vimala_db' already exists.")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")

def setup_database():
    """Setup database tables and initial data"""
    with app.app_context():
        try:
            # Create all tables
            print("Creating database tables...")
            db.create_all()
            print("Database tables created successfully!")
            
            # Create admin user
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
                    industry='technology',
                    location='Global',
                    bio='System administrator for Alumni Meet 2025 platform',
                    phone='+1-555-0123',
                    linkedin='https://linkedin.com/in/admin',
                    website='https://alumnimeet.com',
                    experience='10+'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                print("Admin user created (username: admin, password: admin123)")
            
            # Create sample users
            sample_users = [
                {
                    'username': 'john_doe',
                    'email': 'john@example.com',
                    'full_name': 'John Doe',
                    'batch_year': 2018,
                    'chapter': 'usa-west',
                    'position': 'Senior Software Engineer',
                    'company': 'Tech Corp',
                    'industry': 'technology',
                    'location': 'San Francisco, CA',
                    'bio': 'Passionate software engineer with 6 years of experience in full-stack development',
                    'phone': '+1-555-0124',
                    'linkedin': 'https://linkedin.com/in/johndoe',
                    'website': 'https://johndoe.dev',
                    'experience': '6-10',
                    'password': 'password123'
                },
                {
                    'username': 'sarah_johnson',
                    'email': 'sarah@example.com',
                    'full_name': 'Sarah Johnson',
                    'batch_year': 2019,
                    'chapter': 'uk-london',
                    'position': 'Product Manager',
                    'company': 'Innovation Labs',
                    'industry': 'consulting',
                    'location': 'London, UK',
                    'bio': 'Product strategist focused on user experience and business growth',
                    'phone': '+44-20-7946-0958',
                    'linkedin': 'https://linkedin.com/in/sarahjohnson',
                    'experience': '2-5',
                    'password': 'password123'
                },
                {
                    'username': 'mike_chen',
                    'email': 'mike@example.com',
                    'full_name': 'Mike Chen',
                    'batch_year': 2017,
                    'chapter': 'singapore',
                    'position': 'Financial Analyst',
                    'company': 'Global Finance',
                    'industry': 'finance',
                    'location': 'Singapore',
                    'bio': 'Finance professional specializing in market analysis and investment strategies',
                    'phone': '+65-6123-4567',
                    'linkedin': 'https://linkedin.com/in/mikechen',
                    'experience': '6-10',
                    'password': 'password123'
                }
            ]
            
            for user_data in sample_users:
                existing_user = User.query.filter_by(username=user_data['username']).first()
                if not existing_user:
                    password = user_data.pop('password')
                    user = User(**user_data)
                    user.set_password(password)
                    db.session.add(user)
            
            # Create sample jobs
            if Job.query.count() == 0:
                sample_jobs = [
                    Job(
                        title="Senior Full-Stack Developer",
                        company="TechStart Inc",
                        description="Lead development of modern web applications using React, Node.js, and cloud technologies. Work with a dynamic team to build scalable solutions.",
                        location="San Francisco, CA",
                        salary_range="$140k - $180k",
                        job_type="Full-time",
                        is_remote=True,
                        skills=["React", "Node.js", "AWS", "PostgreSQL", "Docker"],
                        posted_by_name="Alumni Network",
                        posted_by=1
                    ),
                    Job(
                        title="Product Manager - AI/ML",
                        company="Innovation Hub",
                        description="Drive product strategy for AI-powered solutions. Collaborate with engineering and design teams to deliver cutting-edge products.",
                        location="New York, NY",
                        salary_range="$130k - $200k",
                        job_type="Full-time",
                        is_remote=False,
                        skills=["Product Strategy", "AI/ML", "Analytics", "Leadership", "Agile"],
                        posted_by_name="Alumni Network",
                        posted_by=1
                    ),
                    Job(
                        title="Data Scientist",
                        company="Data Analytics Pro",
                        description="Analyze complex datasets to drive business insights. Work with machine learning models and statistical analysis.",
                        location="Remote",
                        salary_range="$120k - $160k",
                        job_type="Full-time",
                        is_remote=True,
                        skills=["Python", "Machine Learning", "SQL", "Statistics", "TensorFlow"],
                        posted_by_name="Alumni Network",
                        posted_by=1
                    )
                ]
                
                for job in sample_jobs:
                    db.session.add(job)
            
            # Create sample businesses
            if Business.query.count() == 0:
                sample_businesses = [
                    Business(
                        name="Alumni Tech Solutions",
                        description="Full-service software development and digital transformation consultancy specializing in modern web and mobile applications.",
                        industry="technology",
                        location="San Francisco, CA",
                        website="https://alumnitecsolutions.com",
                        services=["Web Development", "Mobile Apps", "Cloud Migration", "DevOps"],
                        owner_name="John Doe",
                        owner_batch=2018,
                        owner_id=2
                    ),
                    Business(
                        name="Strategic Consulting Group",
                        description="Business strategy and management consulting firm helping companies optimize operations and accelerate growth.",
                        industry="consulting",
                        location="London, UK",
                        website="https://strategicconsulting.co.uk",
                        services=["Business Strategy", "Process Optimization", "Change Management", "Digital Transformation"],
                        owner_name="Sarah Johnson",
                        owner_batch=2019,
                        owner_id=3
                    ),
                    Business(
                        name="FinTech Advisors",
                        description="Financial technology consulting and investment advisory services for startups and established companies.",
                        industry="finance",
                        location="Singapore",
                        website="https://fintechadvisors.sg",
                        services=["Investment Analysis", "FinTech Consulting", "Risk Assessment", "Market Research"],
                        owner_name="Mike Chen",
                        owner_batch=2017,
                        owner_id=4
                    )
                ]
                
                for business in sample_businesses:
                    db.session.add(business)
            
            # Create sample events
            if Event.query.count() == 0:
                sample_events = [
                    Event(
                        title="Global Alumni Networking Summit 2025",
                        description="Join alumni from around the world for our biggest networking event of the year. Features keynote speakers, workshops, and networking sessions.",
                        event_date=datetime.utcnow() + timedelta(days=45),
                        location="Marriott Hotel, San Francisco, CA",
                        chapter="global",
                        organizer_name="Alumni Committee",
                        organizer_id=1,
                        max_attendees=500
                    ),
                    Event(
                        title="Tech Talk: Future of AI in Business",
                        description="Expert panel discussion on artificial intelligence trends and their impact on various industries. Q&A session included.",
                        event_date=datetime.utcnow() + timedelta(days=20),
                        location="Virtual Event (Zoom)",
                        chapter="global",
                        organizer_name="Tech Chapter",
                        organizer_id=1,
                        max_attendees=200
                    ),
                    Event(
                        title="London Chapter Meetup",
                        description="Quarterly meetup for UK-based alumni. Networking dinner and career discussion panel.",
                        event_date=datetime.utcnow() + timedelta(days=15),
                        location="The Shard, London, UK",
                        chapter="uk-london",
                        organizer_name="Sarah Johnson",
                        organizer_id=3,
                        max_attendees=50
                    ),
                    Event(
                        title="Startup Pitch Competition",
                        description="Alumni entrepreneurs pitch their startups to a panel of investors and fellow alumni. Prizes and networking opportunities.",
                        event_date=datetime.utcnow() + timedelta(days=60),
                        location="Innovation Hub, Singapore",
                        chapter="singapore",
                        organizer_name="Mike Chen",
                        organizer_id=4,
                        max_attendees=100
                    )
                ]
                
                for event in sample_events:
                    db.session.add(event)
            
            db.session.commit()
            print("Sample data created successfully!")
            print("\nSample login credentials:")
            print("Admin: admin / admin123")
            print("User 1: john_doe / password123")
            print("User 2: sarah_johnson / password123")
            print("User 3: mike_chen / password123")
            print("\nDatabase setup completed successfully!")
            
        except Exception as e:
            print(f"Error setting up database: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    create_database()
    setup_database()
