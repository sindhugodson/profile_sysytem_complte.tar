from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from dataclasses import dataclass
import logging
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://vimala_user:thinkpad@localhost/vimala_db'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-this')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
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
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    jobs_posted = db.relationship('Job', backref='poster', lazy=True, foreign_keys='Job.posted_by')
    businesses_owned = db.relationship('Business', backref='owner', lazy=True)
    events_organized = db.relationship('Event', backref='organizer', lazy=True)
    login_sessions = db.relationship('LoginSession', backref='user', lazy=True)
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'batch_year': self.batch_year,
            'chapter': self.chapter,
            'position': self.position,
            'company': self.company,
            'industry': self.industry,
            'location': self.location,
            'bio': self.bio,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
class LoginSession(db.Model):
    __tablename__ = 'login_sessions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    login_time = db.Column(db.DateTime, default=datetime.utcnow)
    logout_time = db.Column(db.DateTime)
    ip_address = db.Column(db.String(45))  # IPv6 compatible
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
    skills = db.Column(db.JSON)  # Store as JSON array
    posted_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    posted_by_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'description': self.description,
            'location': self.location,
            'salary_range': self.salary_range,
            'job_type': self.job_type,
            'is_remote': self.is_remote,
            'skills': self.skills or [],
            'posted_by': self.posted_by,
            'posted_by_name': self.posted_by_name,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
class Business(db.Model):
    __tablename__ = 'businesses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))
    website = db.Column(db.String(200))
    services = db.Column(db.JSON)  # Store as JSON array
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    owner_name = db.Column(db.String(100))
    owner_batch = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'industry': self.industry,
            'location': self.location,
            'website': self.website,
            'services': self.services or [],
            'owner_id': self.owner_id,
            'owner_name': self.owner_name,
            'owner_batch': self.owner_batch,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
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
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'event_date': self.event_date.isoformat() if self.event_date else None,
            'location': self.location,
            'chapter': self.chapter,
            'organizer_id': self.organizer_id,
            'organizer_name': self.organizer_name,
            'max_attendees': self.max_attendees,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
def validate_registration_data(data):
    """Validate registration form data"""
    required_fields = ['username', 'email', 'password', 'batch', 'chapter', 'position', 'company', 'industry']
    
    for field in required_fields:
        if not data.get(field):
            return False, f"Missing required field: {field}"
    if len(data['password']) < 8:
        return False, "Password must be at least 8 characters long"
    if not (1950 <= int(data['batch']) <= 2025):
        return False, "Invalid graduation year"
    return True, "Valid"
def log_user_session(user_id, action, request_obj):
    """Log user login/logout sessions"""
    try:
        if action == 'login':
            session = LoginSession(
                user_id=user_id,
                login_time=datetime.utcnow(),
                ip_address=request_obj.remote_addr,
                user_agent=request_obj.headers.get('User-Agent', ''),
                is_active=True
            )
            db.session.add(session)
        elif action == 'logout':
            session = LoginSession.query.filter_by(
                user_id=user_id, 
                is_active=True
            ).order_by(LoginSession.login_time.desc()).first()
            
            if session:
                session.logout_time = datetime.utcnow()
                session.is_active = False
        
        db.session.commit()
        logger.info(f"Session {action} logged for user {user_id}")
    except Exception as e:
        logger.error(f"Failed to log session {action}: {str(e)}")
        db.session.rollback()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        db.session.execute('SELECT 1')
        return jsonify({
            'success': True,
            'message': 'API is healthy',
            'database': 'connected',
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Database connection failed',
            'error': str(e)
        }), 500

@app.route('/api/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        logger.info(f"Registration attempt for: {data.get('username')}")
        is_valid, message = validate_registration_data(data)
        if not is_valid:
            return jsonify({'success': False, 'message': message}), 400
        if User.query.filter((User.username == data['username']) | (User.email == data['email'])).first():
            return jsonify({'success': False, 'message': 'Username or email already exists'}), 409
        user = User(
            username=data['username'],
            email=data['email'],
            full_name=data['username'],  
            batch_year=int(data['batch']),
            chapter=data['chapter'],
            position=data['position'],
            company=data['company'],
            industry=data['industry']
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.commit()
        access_token = create_access_token(identity=user.id)
        log_user_session(user.id, 'login', request)
        logger.info(f"User registered successfully: {user.username}")
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'token': access_token,
            'user': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Registration failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Registration failed'}), 500
@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        username_or_email = data.get('username')
        password = data.get('password')
        if not username_or_email or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        user = User.query.filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()
        if not user or not user.check_password(password):
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
        if not user.is_active:
            return jsonify({'success': False, 'message': 'Account is deactivated'}), 401
        access_token = create_access_token(identity=user.id)
        log_user_session(user.id, 'login', request)
        logger.info(f"User logged in: {user.username}")
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': access_token,
            'user': user.to_dict()
        })
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Login failed'}), 500

@app.route('/api/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout endpoint"""
    try:
        user_id = get_jwt_identity()
        log_user_session(user_id, 'logout', request)
        logger.info(f"User logged out: {user_id}")
        return jsonify({
            'success': True,
            'message': 'Logout successful'
        })
    except Exception as e:
        logger.error(f"Logout failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Logout failed'}), 500
@app.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        return jsonify({
            'success': True,
            'user': user.to_dict()
        })
    except Exception as e:
        logger.error(f"Get profile failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get profile'}), 500
@app.route('/api/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        data = request.get_json()
        user.full_name = data.get('full_name', user.full_name)
        user.email = data.get('email', user.email)
        user.position = data.get('position', user.position)
        user.company = data.get('company', user.company)
        user.location = data.get('location', user.location)
        user.bio = data.get('bio', user.bio)
        user.updated_at = datetime.utcnow()
        if 'batch_year' in data:
            user.batch_year = int(data['batch_year'])
        db.session.commit()
        logger.info(f"Profile updated for user: {user.username}")
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f"Update profile failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to update profile'}), 500
@app.route('/api/alumni', methods=['GET'])
def get_alumni():
    """Get alumni list with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        batch = request.args.get('batch', '')
        industry = request.args.get('industry', '')
        
        query = User.query.filter(User.is_active == True)
        
        if search:
            query = query.filter(
                (User.full_name.ilike(f'%{search}%')) |
                (User.username.ilike(f'%{search}%')) |
                (User.company.ilike(f'%{search}%')) |
                (User.position.ilike(f'%{search}%'))
            )
        if batch:
            query = query.filter(User.batch_year == int(batch))
        if industry:
            query = query.filter(User.industry.ilike(f'%{industry}%'))
        alumni = query.order_by(User.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return jsonify({
            'success': True,
            'alumni': [user.to_dict() for user in alumni.items],
            'total': alumni.total,
            'page': page,
            'pages': alumni.pages
        })
    except Exception as e:
        logger.error(f"Get alumni failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get alumni'}), 500
@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get jobs list with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        location = request.args.get('location', '')
        salary = request.args.get('salary', '')
        query = Job.query.filter(Job.is_active == True)
        if search:
            query = query.filter(
                (Job.title.ilike(f'%{search}%')) |
                (Job.company.ilike(f'%{search}%')) |
                (Job.description.ilike(f'%{search}%'))
            )
        if location:
            if location == 'remote':
                query = query.filter(Job.is_remote == True)
            else:
                query = query.filter(Job.location.ilike(f'%{location}%'))
        
        jobs = query.order_by(Job.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return jsonify({
            'success': True,
            'jobs': [job.to_dict() for job in jobs.items],
            'total': jobs.total,
            'page': page,
            'pages': jobs.pages
        })
    except Exception as e:
        logger.error(f"Get jobs failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get jobs'}), 500
@app.route('/api/businesses', methods=['GET'])
def get_businesses():
    """Get businesses list with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        industry = request.args.get('industry', '')
        location = request.args.get('location', '')
        query = Business.query.filter(Business.is_active == True)
        if search:
            query = query.filter(
                (Business.name.ilike(f'%{search}%')) |
                (Business.description.ilike(f'%{search}%')) |
                (Business.owner_name.ilike(f'%{search}%'))
            )
        if industry:
            query = query.filter(Business.industry.ilike(f'%{industry}%'))
        if location:
            query = query.filter(Business.location.ilike(f'%{location}%'))
        businesses = query.order_by(Business.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return jsonify({
            'success': True,
            'businesses': [business.to_dict() for business in businesses.items],
            'total': businesses.total,
            'page': page,
            'pages': businesses.pages
        })
        
    except Exception as e:
        logger.error(f"Get businesses failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get businesses'}), 500

@app.route('/api/events', methods=['GET'])
def get_events():
    """Get events list with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        
        query = Event.query.filter(
            Event.is_active == True,
            Event.event_date >= datetime.utcnow()
        )
        
        events = query.order_by(Event.event_date.asc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'events': [event.to_dict() for event in events.items],
            'total': events.total,
            'page': page,
            'pages': events.pages
        })
        
    except Exception as e:
        logger.error(f"Get events failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get events'}), 500
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': 'Endpoint not found'}), 404
@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'success': False, 'message': 'Internal server error'}), 500
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'success': False, 'message': 'Token has expired'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'success': False, 'message': 'Invalid token'}), 401
def create_tables():
    """Create database tables"""
    with app.app_context():
        try:
            db.create_all()
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {str(e)}")

def seed_sample_data():
    """Seed database with sample data"""
    with app.app_context():
        try:
            # Sample jobs
            if Job.query.count() == 0:
                sample_jobs = [
                    Job(
                        title="Senior Software Engineer",
                        company="Tech Corp",
                        description="Lead full-stack development projects",
                        location="San Francisco, CA",
                        salary_range="$120k - $180k",
                        job_type="Full-time",
                        is_remote=True,
                        skills=["Python", "React", "PostgreSQL"],
                        posted_by_name="Alumni Network"
                    ),
                    Job(
                        title="Product Manager",
                        company="Innovation Labs",
                        description="Drive product strategy and roadmap",
                        location="New York, NY",
                        salary_range="$130k - $200k",
                        job_type="Full-time",
                        is_remote=False,
                        skills=["Product Strategy", "Analytics", "Leadership"],
                        posted_by_name="Alumni Network"
                    )
                ]
                
                for job in sample_jobs:
                    db.session.add(job)
            if Business.query.count() == 0:
                sample_businesses = [
                    Business(
                        name="Alumni Tech Solutions",
                        description="Custom software development and consulting",
                        industry="technology",
                        location="San Francisco, CA",
                        website="https://alumnitecsolutions.com",
                        services=["Web Development", "Mobile Apps", "Consulting"],
                        owner_name="John Smith",
                        owner_batch=2018
                    ),
                    Business(
                        name="Marketing Pro Services",
                        description="Digital marketing and brand strategy",
                        industry="consulting",
                        location="London, UK",
                        website="https://marketingpro.co.uk",
                        services=["SEO", "Social Media", "Brand Strategy"],
                        owner_name="Sarah Johnson",
                        owner_batch=2019
                    )
                ]
                
                for business in sample_businesses:
                    db.session.add(business)
            if Event.query.count() == 0:
                sample_events = [
                    Event(
                        title="Annual Alumni Networking Gala",
                        description="Join us for an evening of networking and celebration",
                        event_date=datetime.utcnow() + timedelta(days=30),
                        location="Grand Hotel Ballroom, San Francisco",
                        chapter="usa-west",
                        organizer_name="Alumni Committee",
                        max_attendees=200
                    ),
                    Event(
                        title="Tech Talk: AI in Business",
                        description="Learn about the latest AI trends and applications",
                        event_date=datetime.utcnow() + timedelta(days=15),
                        location="Virtual Event",
                        chapter="global",
                        organizer_name="Tech Chapter",
                        max_attendees=500
                    )
                ]
                
                for event in sample_events:
                    db.session.add(event)
            db.session.commit()
            logger.info("Sample data seeded successfully")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to seed sample data: {str(e)}")

if __name__ == '__main__':
    create_tables()
    seed_sample_data()
    app.run(debug=True, host='0.0.0.0', port=5000)