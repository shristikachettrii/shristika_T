"""
Tour Package API Routes
"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import date
import uuid
import json

from models import (
    TourPackage, User, UserPreferences, Booking, 
    RecommendationRequest, RecommendationResponse,
    ChatMessage, ChatResponse, TourCategory, DifficultyLevel
)
from recommendation_engine import recommendation_engine

router = APIRouter()

# In-memory storage (replace with database in production)
packages_db: List[TourPackage] = []
users_db: List[User] = []
bookings_db: List[Booking] = []

def initialize_sample_data():
    """Initialize with sample tour packages"""
    global packages_db
    
    if not packages_db:  # Only initialize once
        sample_packages = [
            TourPackage(
                id="pkg_001",
                title="Himalayan Adventure Trek",
                description="Experience the breathtaking beauty of the Himalayas with this 14-day trekking adventure through Nepal's most scenic routes.",
                category=TourCategory.ADVENTURE,
                difficulty=DifficultyLevel.CHALLENGING,
                duration=14,
                price=2499.99,
                max_group_size=12,
                min_group_size=4,
                destination={
                    "country": "Nepal",
                    "city": "Kathmandu",
                    "latitude": 27.7172,
                    "longitude": 85.3240
                },
                highlights=[
                    "Mount Everest Base Camp",
                    "Sherpa culture experience",
                    "Sunrise from Kala Patthar",
                    "Traditional mountain lodges"
                ],
                inclusions=[
                    "Professional guide",
                    "Accommodation",
                    "All meals during trek",
                    "Airport transfers"
                ],
                rating=4.8,
                review_count=156,
                tags=["mountains", "trekking", "adventure", "culture"]
            ),
            TourPackage(
                id="pkg_002",
                title="Bali Cultural Immersion",
                description="Discover the rich culture and natural beauty of Bali with temple visits, traditional cooking classes, and beach relaxation.",
                category=TourCategory.CULTURAL,
                difficulty=DifficultyLevel.EASY,
                duration=7,
                price=1299.99,
                max_group_size=20,
                min_group_size=2,
                destination={
                    "country": "Indonesia",
                    "city": "Ubud",
                    "latitude": -8.5069,
                    "longitude": 115.2625
                },
                highlights=[
                    "Ancient temple visits",
                    "Traditional cooking class",
                    "Rice terrace tours",
                    "Balinese dance performance"
                ],
                inclusions=[
                    "4-star accommodation",
                    "Daily breakfast",
                    "Cultural activities",
                    "Local transportation"
                ],
                rating=4.6,
                review_count=203,
                tags=["culture", "temples", "food", "relaxation"]
            ),
            TourPackage(
                id="pkg_003",
                title="Maldives Luxury Escape",
                description="Indulge in ultimate luxury with overwater villas, pristine beaches, and world-class spa treatments in the Maldives.",
                category=TourCategory.LUXURY,
                difficulty=DifficultyLevel.EASY,
                duration=5,
                price=4999.99,
                max_group_size=4,
                min_group_size=2,
                destination={
                    "country": "Maldives",
                    "city": "Male",
                    "latitude": 4.1755,
                    "longitude": 73.5093
                },
                highlights=[
                    "Overwater villa accommodation",
                    "Private beach access",
                    "Couples spa treatments",
                    "Sunset dolphin cruise"
                ],
                inclusions=[
                    "5-star resort",
                    "All meals included",
                    "Airport seaplane transfers",
                    "Spa treatments"
                ],
                rating=4.9,
                review_count=89,
                tags=["luxury", "beach", "romantic", "spa"]
            ),
            TourPackage(
                id="pkg_004",
                title="African Safari Adventure",
                description="Witness the Big Five in their natural habitat during this thrilling 10-day safari across Kenya and Tanzania.",
                category=TourCategory.WILDLIFE,
                difficulty=DifficultyLevel.MODERATE,
                duration=10,
                price=3799.99,
                max_group_size=8,
                min_group_size=2,
                destination={
                    "country": "Kenya",
                    "city": "Nairobi",
                    "latitude": -1.2921,
                    "longitude": 36.8219
                },
                highlights=[
                    "Big Five wildlife viewing",
                    "Masai Mara game drives",
                    "Serengeti National Park",
                    "Traditional Masai village visit"
                ],
                inclusions=[
                    "Safari vehicle",
                    "Professional guide",
                    "Lodge accommodation",
                    "All park fees"
                ],
                rating=4.7,
                review_count=124,
                tags=["wildlife", "safari", "adventure", "nature"]
            ),
            TourPackage(
                id="pkg_005",
                title="European City Highlights",
                description="Explore the most beautiful cities of Europe including Paris, Rome, and Barcelona in this comprehensive 12-day tour.",
                category=TourCategory.CITY,
                difficulty=DifficultyLevel.EASY,
                duration=12,
                price=2899.99,
                max_group_size=25,
                min_group_size=10,
                destination={
                    "country": "France",
                    "city": "Paris",
                    "latitude": 48.8566,
                    "longitude": 2.3522
                },
                highlights=[
                    "Eiffel Tower visit",
                    "Colosseum tour",
                    "Sagrada Familia",
                    "European train travel"
                ],
                inclusions=[
                    "3-star hotels",
                    "Daily breakfast",
                    "Train tickets",
                    "City tours"
                ],
                rating=4.4,
                review_count=267,
                tags=["cities", "culture", "history", "architecture"]
            )
        ]
        packages_db.extend(sample_packages)
        
        # Initialize recommendation engine with sample data
        recommendation_engine.load_data(packages_db, users_db)

# API Endpoints

@router.get("/packages", response_model=List[TourPackage])
async def get_packages(
    category: Optional[TourCategory] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    duration: Optional[int] = None,
    difficulty: Optional[DifficultyLevel] = None,
    destination: Optional[str] = None,
    limit: int = Query(20, le=100)
):
    """Get tour packages with optional filters"""
    initialize_sample_data()
    
    filtered_packages = packages_db.copy()
    
    # Apply filters
    if category:
        filtered_packages = [p for p in filtered_packages if p.category == category]
    
    if min_price is not None:
        filtered_packages = [p for p in filtered_packages if p.price >= min_price]
    
    if max_price is not None:
        filtered_packages = [p for p in filtered_packages if p.price <= max_price]
    
    if duration is not None:
        filtered_packages = [p for p in filtered_packages if abs(p.duration - duration) <= 2]
    
    if difficulty:
        filtered_packages = [p for p in filtered_packages if p.difficulty == difficulty]
    
    if destination:
        filtered_packages = [
            p for p in filtered_packages 
            if destination.lower() in f"{p.destination['city']} {p.destination['country']}".lower()
        ]
    
    return filtered_packages[:limit]

@router.get("/packages/{package_id}", response_model=TourPackage)
async def get_package(package_id: str):
    """Get a specific tour package by ID"""
    initialize_sample_data()
    
    package = next((p for p in packages_db if p.id == package_id), None)
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    return package

@router.post("/packages", response_model=TourPackage)
async def create_package(package: TourPackage):
    """Create a new tour package"""
    if not package.id:
        package.id = f"pkg_{uuid.uuid4().hex[:8]}"
    
    packages_db.append(package)
    return package

@router.put("/packages/{package_id}", response_model=TourPackage)
async def update_package(package_id: str, package_update: TourPackage):
    """Update an existing tour package"""
    existing_package = next((p for p in packages_db if p.id == package_id), None)
    if not existing_package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Update the package
    index = packages_db.index(existing_package)
    package_update.id = package_id
    packages_db[index] = package_update
    
    return package_update

@router.delete("/packages/{package_id}")
async def delete_package(package_id: str):
    """Delete a tour package"""
    package = next((p for p in packages_db if p.id == package_id), None)
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    packages_db.remove(package)
    return {"message": "Package deleted successfully"}

@router.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """Get AI-powered tour package recommendations"""
    initialize_sample_data()
    
    if not recommendation_engine.is_trained:
        recommendation_engine.train()
    
    return recommendation_engine.get_recommendations(request)

@router.get("/categories")
async def get_categories():
    """Get available tour categories"""
    return [{"value": cat.value, "label": cat.value.title()} for cat in TourCategory]

@router.get("/difficulties")
async def get_difficulties():
    """Get available difficulty levels"""
    return [{"value": diff.value, "label": diff.value.title()} for diff in DifficultyLevel]

@router.get("/destinations")
async def get_destinations():
    """Get popular destinations"""
    initialize_sample_data()
    
    destinations = []
    for package in packages_db:
        dest = f"{package.destination['city']}, {package.destination['country']}"
        if dest not in destinations:
            destinations.append(dest)
    
    return destinations

@router.get("/search")
async def search_packages(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, le=50)
):
    """Search tour packages by title, description, or tags"""
    initialize_sample_data()
    
    query = q.lower()
    results = []
    
    for package in packages_db:
        # Search in title, description, highlights, and tags
        searchable_text = (
            f"{package.title} {package.description} "
            f"{' '.join(package.highlights)} {' '.join(package.tags)}"
        ).lower()
        
        if query in searchable_text:
            results.append(package)
    
    return results[:limit]