"""
Tour Package Provider with AI/ML Recommendation Engine and Flowise Integration
"""
import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

# Import route modules
from tour_routes import router as tour_router
from auth_routes import router as auth_router
from booking_routes import router as booking_router
from ml_demo_routes import router as ml_demo_router
from flowise_integration import tour_chatbot
from models import ChatMessage, ChatResponse

app = FastAPI(
    title="TourAI - AI-Powered Tour Package Provider",
    description="Tour package provider with AI/ML recommendation engine, Flowise chatbot integration, and comprehensive booking system",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(tour_router, prefix="/tour", tags=["Tour Packages"])
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(booking_router, prefix="/booking", tags=["Bookings"])
app.include_router(ml_demo_router, prefix="/ml", tags=["AI/ML Demonstrations"])

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main frontend page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api")
async def api_info():
    """API information and available endpoints"""
    return {
        "name": "TourAI API",
        "version": "2.0.0",
        "description": "AI-powered tour package provider with recommendation engine",
        "features": [
            "AI/ML tour recommendations",
            "Flowise chatbot integration",
            "User authentication & profiles",
            "Advanced booking system", 
            "Tour package management",
            "Real-time chat support"
        ],
        "endpoints": {
            "tours": "/tour/*",
            "auth": "/auth/*",
            "bookings": "/booking/*",
            "chat": "/chat",
            "docs": "/docs",
            "health": "/health"
        }
    }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(message: ChatMessage):
    """Chat with AI assistant for tour recommendations and support"""
    return await tour_chatbot.process_message(message)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "TourAI",
        "version": "2.0.0",
        "features_active": {
            "recommendation_engine": True,
            "chatbot": True,
            "booking_system": True,
            "authentication": True
        }
    }

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("🚀 TourAI starting up...")
    print("🤖 AI Recommendation Engine: Ready")
    print("💬 Flowise Chatbot: Ready")
    print("🔐 Authentication System: Ready")
    print("📋 Booking System: Ready")
    print("🌟 TourAI is ready to serve!")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)