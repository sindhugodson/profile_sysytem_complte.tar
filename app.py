from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity, get_jwt
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from sqlalchemy import text
import os
import logging
import traceback

app = Flask(__name__)

# FIXED: Enhanced CORS configuration
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080", "http://127.0.0.1:8080", "null"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
        "supports_credentials": True
    }
})

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://vimala_user:thinkpad@localhost/vimala_db'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-this')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)


db = SQLAlchemy(app)
jwt = JWTManager(app)

# FIXED: Enhanced logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database Models (keeping the same as your original)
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
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def calculate_profile_completeness(self):
        fields = {
            'full_name': 5, 'email': 5, 'batch_year': 5, 'bio': 10, 'location': 5,
            'position': 15, 'company': 15, 'industry': 10, 'experience': 10,
            'phone': 7, 'linkedin': 7, 'website': 6
        }
        
        total_score = 0
        max_score = sum(fields.values())
        
        for field, score in fields.items():
            value = getattr(self, field, None)
            if value and str(value).strip():
                total_score += score
        
        percentage = round((total_score / max_score) * 100)
        self.profile_completeness = percentage
        return percentage
    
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
            'phone': self.phone,
            'linkedin': self.linkedin,
            'website': self.website,
            'experience': self.experience,
            'profile_completeness': self.profile_completeness,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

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
    services = db.Column(db.JSON)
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

# Utility functions
def validate_registration_data(data):
    required_fields = ['username', 'email', 'password', 'batch', 'chapter', 'position', 'company', 'industry']
    
    for field in required_fields:
        if not data.get(field):
            return False, f"Missing required field: {field}"
    
    if len(data['password']) < 8:
        return False, "Password must be at least 8 characters long"
    
    try:
        batch_year = int(data['batch'])
        if not (1950 <= batch_year <= 2025):
            return False, "Invalid graduation year"
    except (ValueError, TypeError):
        return False, "Invalid graduation year format"
    
    return True, "Valid"

def log_user_session(user_id, action, request_obj):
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

# ===============================
# ENHANCED JWT HANDLERS - FIXED
# ===============================

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    logger.warning(f"Expired token access attempt from user: {jwt_payload.get('sub', 'unknown')}")
    return jsonify({
        'success': False, 
        'message': 'Your session has expired. Please login again.',
        'error_code': 'TOKEN_EXPIRED'
    }), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    logger.warning(f"Invalid token access attempt: {error}")
    return jsonify({
        'success': False, 
        'message': 'Invalid authentication token. Please login again.',
        'error_code': 'TOKEN_INVALID'
    }), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    logger.warning(f"Missing token access attempt: {error}")
    return jsonify({
        'success': False, 
        'message': 'Authentication token is required. Please login first.',
        'error_code': 'TOKEN_MISSING'
    }), 401

# FIXED: Add additional JWT error handlers
@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_payload):
    logger.warning(f"Revoked token access attempt from user: {jwt_payload.get('sub', 'unknown')}")
    return jsonify({
        'success': False,
        'message': 'Token has been revoked. Please login again.',
        'error_code': 'TOKEN_REVOKED'
    }), 401

# ===============================
# HEALTH CHECK - FIXED
# ===============================

@app.route('/api/health', methods=['GET'])
def health_check():
    try:
        # Test database connection
        db.session.execute(text('SELECT 1'))
        
        # Get basic stats
        user_count = db.session.execute(text('SELECT COUNT(*) FROM users')).scalar()
        
        return jsonify({
            'success': True,
            'message': 'API is healthy',
            'database': 'connected',
            'user_count': user_count,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Database connection failed',
            'error': str(e)
        }), 500

# ===============================
# AUTHENTICATION ENDPOINTS - FIXED
# ===============================

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        logger.info(f"Registration attempt for: {data.get('username')}")
        
        is_valid, message = validate_registration_data(data)
        if not is_valid:
            logger.error(f"Validation failed: {message}")
            return jsonify({'success': False, 'message': message}), 400
        
        existing_user = User.query.filter(
            (User.username == data['username']) | (User.email == data['email'])
        ).first()
        
        if existing_user:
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
        user.calculate_profile_completeness()
        
        db.session.add(user)
        db.session.commit()
        access_token = create_access_token(identity=str(user.id))

        # access_token = create_access_token(identity=user.id)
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
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Registration failed: {str(e)}'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        username_or_email = data.get('username')
        password = data.get('password')
        
        if not username_or_email or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        
        user = User.query.filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()
        
        if not user:
            logger.info(f"Login failed - user not found: {username_or_email}")
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
        
        if not user.check_password(password):
            logger.info(f"Login failed - wrong password for: {username_or_email}")
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'success': False, 'message': 'Account is deactivated'}), 401
        
        user.calculate_profile_completeness()
        db.session.commit()
        
        access_token = create_access_token(identity=str(user.id))
        log_user_session(user.id, 'login', request)
        
        logger.info(f"User logged in successfully: {user.username}")
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Login failed: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST'])
@jwt_required()
def logout():
    try:
        user_id = get_jwt_identity()
        log_user_session(user_id, 'logout', request)
        logger.info(f"User logged out: {user_id}")
        return jsonify({
            'success': True,
            'message': 'Logout successful'
        }), 200
    except Exception as e:
        logger.error(f"Logout failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Logout failed'}), 500

# ===============================
# BULLETPROOF PROFILE ENDPOINTS
# ===============================

@app.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    try:
        user_id = get_jwt_identity()
        logger.info(f"Profile GET request from user ID: {user_id}")
        
        if not user_id:
            logger.error("No user ID in token")
            return jsonify({
                'success': False, 
                'message': 'Invalid token - no user ID found',
                'error_code': 'INVALID_TOKEN'
            }), 401
        
        user = User.query.get(user_id)
        if not user:
            logger.error(f"User not found with ID: {user_id}")
            return jsonify({
                'success': False, 
                'message': 'User account not found',
                'error_code': 'USER_NOT_FOUND'
            }), 404
        
        if not user.is_active:
            logger.error(f"Inactive user attempted access: {user_id}")
            return jsonify({
                'success': False, 
                'message': 'Account is deactivated',
                'error_code': 'ACCOUNT_INACTIVE'
            }), 401
        
        user.calculate_profile_completeness()
        db.session.commit()
        
        logger.info(f"Profile retrieved successfully for: {user.username}")
        return jsonify({
            'success': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Get profile failed: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False, 
            'message': 'Failed to retrieve profile',
            'error_code': 'PROFILE_GET_ERROR'
        }), 500

@app.route('/api/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    try:
        # FIXED: Enhanced token and user validation
        user_id = get_jwt_identity()
        logger.info(f"Profile UPDATE request from user ID: {user_id}")
        
        if not user_id:
            logger.error("No user ID in token for profile update")
            return jsonify({
                'success': False, 
                'message': 'Invalid token - no user ID found',
                'error_code': 'INVALID_TOKEN'
            }), 401
        
        # FIXED: More robust user lookup
        user = User.query.filter_by(id=user_id, is_active=True).first()
        if not user:
            logger.error(f"User not found or inactive with ID: {user_id}")
            return jsonify({
                'success': False, 
                'message': 'User account not found or inactive',
                'error_code': 'USER_NOT_FOUND'
            }), 404
        
        # FIXED: Validate request data
        data = request.get_json()
        if not data:
            logger.error("No data provided for profile update")
            return jsonify({
                'success': False, 
                'message': 'No profile data provided',
                'error_code': 'NO_DATA'
            }), 400
        
        logger.info(f"Updating profile for user: {user.username}")
        logger.info(f"Profile update fields: {list(data.keys())}")
        
        # FIXED: Safe field updates with validation
        updatable_fields = [
            'full_name', 'email', 'position', 'company', 'industry', 
            'location', 'bio', 'phone', 'linkedin', 'website', 'experience'
        ]
        
        updated_fields = []
        for field in updatable_fields:
            if field in data:
                old_value = getattr(user, field, None)
                new_value = data[field]
                
                # Handle empty strings as None for optional fields
                if field in ['phone', 'linkedin', 'website', 'location', 'bio', 'experience']:
                    new_value = new_value.strip() if new_value else None
                elif field == 'email':
                    new_value = new_value.strip().lower() if new_value else None
                else:
                    new_value = new_value.strip() if new_value else None
                
                setattr(user, field, new_value)
                updated_fields.append(field)
                logger.debug(f"Updated {field}: '{old_value}' -> '{new_value}'")
        
        # Handle batch_year separately for type conversion
        if 'batch_year' in data and data['batch_year']:
            try:
                old_batch = user.batch_year
                user.batch_year = int(data['batch_year'])
                updated_fields.append('batch_year')
                logger.debug(f"Updated batch_year: {old_batch} -> {user.batch_year}")
            except (ValueError, TypeError):
                logger.error(f"Invalid batch year: {data['batch_year']}")
                return jsonify({
                    'success': False, 
                    'message': 'Invalid graduation year format',
                    'error_code': 'INVALID_BATCH_YEAR'
                }), 400
        
        # Update timestamp
        user.updated_at = datetime.utcnow()
        
        # Calculate and update profile completeness
        completeness = user.calculate_profile_completeness()
        logger.info(f"Profile completeness calculated: {completeness}% for user: {user.username}")
        
        # Commit changes
        db.session.commit()
        
        logger.info(f"Profile updated successfully for user: {user.username} (fields: {updated_fields})")
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'user': user.to_dict(),
            'updated_fields': updated_fields,
            'completeness': completeness
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Profile update failed: {str(e)}")
        traceback.print_exc()
        
        return jsonify({
            'success': False, 
            'message': f'Failed to update profile: {str(e)}',
            'error_code': 'PROFILE_UPDATE_ERROR'
        }), 500

# ===============================
# DATA ENDPOINTS - FIXED
# ===============================

@app.route('/api/alumni', methods=['GET'])
def get_alumni():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        batch = request.args.get('batch', '')
        industry = request.args.get('industry', '')
        
        query = User.query.filter(User.is_active == True)
        
        if search:
            search_filter = f'%{search}%'
            query = query.filter(
                (User.full_name.ilike(search_filter)) |
                (User.username.ilike(search_filter)) |
                (User.company.ilike(search_filter)) |
                (User.position.ilike(search_filter))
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
        }), 200
        
    except Exception as e:
        logger.error(f"Get alumni failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get alumni'}), 500

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        location = request.args.get('location', '')
        
        query = Job.query.filter(Job.is_active == True)
        
        if search:
            search_filter = f'%{search}%'
            query = query.filter(
                (Job.title.ilike(search_filter)) |
                (Job.company.ilike(search_filter)) |
                (Job.description.ilike(search_filter))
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
        }), 200
        
    except Exception as e:
        logger.error(f"Get jobs failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get jobs'}), 500

@app.route('/api/businesses', methods=['GET'])
def get_businesses():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('limit', 10, type=int), 100)
        search = request.args.get('search', '')
        industry = request.args.get('industry', '')
        location = request.args.get('location', '')
        
        query = Business.query.filter(Business.is_active == True)
        
        if search:
            search_filter = f'%{search}%'
            query = query.filter(
                (Business.name.ilike(search_filter)) |
                (Business.description.ilike(search_filter)) |
                (Business.owner_name.ilike(search_filter))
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
        }), 200
        
    except Exception as e:
        logger.error(f"Get businesses failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get businesses'}), 500

@app.route('/api/events', methods=['GET'])
def get_events():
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
        }), 200
        
    except Exception as e:
        logger.error(f"Get events failed: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to get events'}), 500

# ===============================
# ENHANCED ERROR HANDLERS
# ===============================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False, 
        'message': 'Endpoint not found',
        'error_code': 'NOT_FOUND'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'success': False, 
        'message': 'Internal server error',
        'error_code': 'INTERNAL_ERROR'
    }), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({
        'success': False, 
        'message': 'Bad request',
        'error_code': 'BAD_REQUEST'
    }), 400

# FIXED: Add CORS headers manually for better compatibility
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# ===============================
# DEBUG ROUTES (Remove in production)
# ===============================

@app.route('/api/debug/users', methods=['GET'])
def debug_users():
    try:
        users = User.query.limit(5).all()
        return jsonify({
            'success': True,
            'user_count': User.query.count(),
            'sample_users': [{'id': u.id, 'username': u.username, 'email': u.email} for u in users]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/debug/token/<int:user_id>', methods=['GET'])
def debug_create_token(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        token = create_access_token(identity=user.id)
        return jsonify({
            'success': True,
            'token': token,
            'user': user.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    with app.app_context():
        try:
            # Test database connection first
            db.session.execute(text('SELECT 1'))
            logger.info("Database connection successful")
            
            # Create tables if they don't exist
            db.create_all()
            logger.info("Database tables created/verified successfully")
            
            # Check if we have any users
            user_count = User.query.count()
            logger.info(f"Database has {user_count} users")
            
            if user_count == 0:
                logger.warning("No users found in database. Run database_setup.py to create sample data.")
            
        except Exception as e:
            logger.error(f"Database setup failed: {str(e)}")
            traceback.print_exc()
    
    logger.info("Starting Flask development server...")
    app.run(debug=True, host='0.0.0.0', port=5000)

