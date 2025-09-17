"""
User Authentication and Profile Management
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, List
import uuid

from models import User, UserPreferences, TourCategory, DifficultyLevel
from pydantic import BaseModel

router = APIRouter()

# Security configurations
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# In-memory user storage (replace with database in production)
users_db: List[User] = []
user_credentials: dict = {}  # email -> hashed_password

class UserRegistration(BaseModel):
    email: str
    password: str
    full_name: str
    preferences: Optional[UserPreferences] = None

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserProfile(BaseModel):
    id: str
    email: str
    full_name: str
    preferences: UserPreferences
    booking_history: List[str]
    favorite_packages: List[str]
    created_at: datetime

def verify_password(plain_password, hashed_password):
    """Verify a password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user_by_email(email: str) -> Optional[User]:
    """Get user by email"""
    return next((user for user in users_db if user.email == email), None)

def authenticate_user(email: str, password: str) -> Optional[User]:
    """Authenticate user with email and password"""
    if email not in user_credentials:
        return None
    
    if not verify_password(password, user_credentials[email]):
        return None
    
    return get_user_by_email(email)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user_by_email(email)
    if user is None:
        raise credentials_exception
    
    return user

def create_default_preferences() -> UserPreferences:
    """Create default user preferences"""
    return UserPreferences(
        user_id="",
        preferred_categories=[],
        budget_range={"min": 0, "max": 5000},
        preferred_duration={"min": 3, "max": 14},
        difficulty_preference=[],
        preferred_destinations=[],
        group_size_preference={"min": 1, "max": 10},
        interests=[],
        travel_style="balanced",
        age_group="adult",
        accessibility_needs=[]
    )

# API Endpoints

@router.post("/register", response_model=Token)
async def register_user(user_data: UserRegistration):
    """Register a new user"""
    # Check if user already exists
    if get_user_by_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user_id = str(uuid.uuid4())
    preferences = user_data.preferences or create_default_preferences()
    preferences.user_id = user_id
    
    new_user = User(
        id=user_id,
        email=user_data.email,
        full_name=user_data.full_name,
        preferences=preferences,
        booking_history=[],
        favorite_packages=[],
        created_at=datetime.now(),
        is_active=True
    )
    
    # Store user and credentials
    users_db.append(new_user)
    user_credentials[user_data.email] = get_password_hash(user_data.password)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_data.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login_user(user_data: UserLogin):
    """Login user and return access token"""
    user = authenticate_user(user_data.email, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    user.last_login = datetime.now()
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/profile", response_model=UserProfile)
async def get_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user's profile"""
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        preferences=current_user.preferences,
        booking_history=current_user.booking_history,
        favorite_packages=current_user.favorite_packages,
        created_at=current_user.created_at
    )

@router.put("/profile", response_model=UserProfile)
async def update_user_profile(
    profile_update: dict,
    current_user: User = Depends(get_current_user)
):
    """Update user profile"""
    # Update allowed fields
    if "full_name" in profile_update:
        current_user.full_name = profile_update["full_name"]
    
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        preferences=current_user.preferences,
        booking_history=current_user.booking_history,
        favorite_packages=current_user.favorite_packages,
        created_at=current_user.created_at
    )

@router.put("/preferences", response_model=UserPreferences)
async def update_preferences(
    preferences: UserPreferences,
    current_user: User = Depends(get_current_user)
):
    """Update user preferences"""
    preferences.user_id = current_user.id
    current_user.preferences = preferences
    
    return preferences

@router.post("/favorites/{package_id}")
async def add_favorite(
    package_id: str,
    current_user: User = Depends(get_current_user)
):
    """Add package to favorites"""
    if package_id not in current_user.favorite_packages:
        current_user.favorite_packages.append(package_id)
    
    return {"message": "Package added to favorites"}

@router.delete("/favorites/{package_id}")
async def remove_favorite(
    package_id: str,
    current_user: User = Depends(get_current_user)
):
    """Remove package from favorites"""
    if package_id in current_user.favorite_packages:
        current_user.favorite_packages.remove(package_id)
    
    return {"message": "Package removed from favorites"}

@router.get("/favorites")
async def get_favorites(current_user: User = Depends(get_current_user)):
    """Get user's favorite packages"""
    from tour_routes import packages_db, initialize_sample_data
    
    initialize_sample_data()
    
    favorite_packages = [
        package for package in packages_db 
        if package.id in current_user.favorite_packages
    ]
    
    return favorite_packages

@router.get("/booking-history")
async def get_booking_history(current_user: User = Depends(get_current_user)):
    """Get user's booking history"""
    from tour_routes import bookings_db
    
    user_bookings = [
        booking for booking in bookings_db 
        if booking.user_id == current_user.id
    ]
    
    return user_bookings

# Demo endpoints for testing

@router.post("/demo/create-sample-user")
async def create_sample_user():
    """Create a sample user for testing"""
    sample_preferences = UserPreferences(
        user_id="demo_user_001",
        preferred_categories=[TourCategory.ADVENTURE, TourCategory.CULTURAL],
        budget_range={"min": 1000, "max": 3000},
        preferred_duration={"min": 5, "max": 14},
        difficulty_preference=[DifficultyLevel.MODERATE],
        preferred_destinations=["Nepal", "Bali", "Kenya"],
        interests=["photography", "hiking", "culture", "wildlife"],
        travel_style="balanced",
        age_group="adult"
    )
    
    demo_user = User(
        id="demo_user_001",
        email="demo@tourprovider.com",
        full_name="Demo User",
        preferences=sample_preferences,
        booking_history=[],
        favorite_packages=["pkg_001", "pkg_002"],
        created_at=datetime.now(),
        is_active=True
    )
    
    # Add to database if not exists
    existing_user = get_user_by_email(demo_user.email)
    if not existing_user:
        users_db.append(demo_user)
        user_credentials[demo_user.email] = get_password_hash("demo123")
    
    return {"message": "Demo user created", "email": "demo@tourprovider.com", "password": "demo123"}