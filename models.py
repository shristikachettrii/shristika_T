"""
Data models for Tour Package Provider with AI/ML Recommendation Engine
"""
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class TourCategory(str, Enum):
    ADVENTURE = "adventure"
    CULTURAL = "cultural"
    BEACH = "beach"
    MOUNTAIN = "mountain"
    CITY = "city"
    WILDLIFE = "wildlife"
    LUXURY = "luxury"
    BUDGET = "budget"
    FAMILY = "family"
    ROMANTIC = "romantic"

class DifficultyLevel(str, Enum):
    EASY = "easy"
    MODERATE = "moderate"
    CHALLENGING = "challenging"
    EXTREME = "extreme"

class UserPreferences(BaseModel):
    user_id: str
    preferred_categories: List[TourCategory] = []
    budget_range: Dict[str, float] = Field(default={"min": 0, "max": 10000})
    preferred_duration: Dict[str, int] = Field(default={"min": 1, "max": 30})  # days
    difficulty_preference: List[DifficultyLevel] = []
    preferred_destinations: List[str] = []
    group_size_preference: Dict[str, int] = Field(default={"min": 1, "max": 20})
    interests: List[str] = []  # photography, food, history, nature, etc.
    travel_style: str = Field(default="balanced")  # luxury, budget, balanced
    age_group: str = Field(default="adult")  # child, teen, adult, senior
    accessibility_needs: List[str] = []

class Location(BaseModel):
    country: str
    state: Optional[str] = None
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timezone: Optional[str] = None

class Accommodation(BaseModel):
    name: str
    type: str  # hotel, resort, guesthouse, camping, etc.
    rating: float = Field(ge=1, le=5)
    amenities: List[str] = []
    description: Optional[str] = None

class Activity(BaseModel):
    title: str
    description: str
    duration: int  # in hours
    difficulty: DifficultyLevel
    included: bool = True
    additional_cost: float = 0.0
    category: str

class TourPackage(BaseModel):
    id: str = Field(..., description="Unique tour package identifier")
    title: str
    description: str
    category: TourCategory
    difficulty: DifficultyLevel
    duration: int  # in days
    price: float
    max_group_size: int
    min_group_size: int = 1
    destination: Location
    accommodations: List[Accommodation] = []
    activities: List[Activity] = []
    inclusions: List[str] = []
    exclusions: List[str] = []
    highlights: List[str] = []
    best_time_to_visit: List[str] = []  # months
    images: List[str] = []  # image URLs
    rating: float = Field(default=0.0, ge=0, le=5)
    review_count: int = 0
    availability: Dict[str, Any] = {}  # date-wise availability
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class User(BaseModel):
    id: str
    email: str
    full_name: str
    preferences: UserPreferences
    booking_history: List[str] = []  # list of booking IDs
    favorite_packages: List[str] = []  # list of package IDs
    created_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    is_active: bool = True

class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    REFUNDED = "refunded"

class Booking(BaseModel):
    id: str
    user_id: str
    package_id: str
    booking_date: datetime = Field(default_factory=datetime.now)
    travel_date: date
    number_of_travelers: int
    total_amount: float
    status: BookingStatus = BookingStatus.PENDING
    special_requests: Optional[str] = None
    contact_info: Dict[str, str] = {}
    payment_status: str = "pending"
    cancellation_reason: Optional[str] = None

class RecommendationRequest(BaseModel):
    user_id: Optional[str] = None
    preferences: Optional[UserPreferences] = None
    budget: Optional[float] = None
    duration: Optional[int] = None
    destination: Optional[str] = None
    travel_date: Optional[date] = None
    group_size: Optional[int] = None
    limit: int = Field(default=10, le=50)

class RecommendationResponse(BaseModel):
    recommendations: List[TourPackage]
    explanation: str
    confidence_score: float = Field(ge=0, le=1)
    filters_applied: Dict[str, Any] = {}

class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = {}

class ChatResponse(BaseModel):
    response: str
    suggestions: List[str] = []
    recommended_packages: List[str] = []  # package IDs
    session_id: str
    confidence: float = Field(ge=0, le=1)