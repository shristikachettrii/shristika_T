"""
Flowise Integration for AI Chatbot Support
Handles tour recommendations, customer support, and travel assistance
"""
import httpx
import json
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from models import ChatMessage, ChatResponse, TourPackage
from tour_routes import packages_db, initialize_sample_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FlowiseClient:
    def __init__(self, flowise_url: str = "http://localhost:3000", api_key: str = None):
        self.flowise_url = flowise_url.rstrip('/')
        self.api_key = api_key
        self.sessions: Dict[str, Dict] = {}  # Store chat sessions
        
    async def send_message(self, message: str, session_id: str, context: Dict = None) -> Dict:
        """Send message to Flowise chatbot"""
        try:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "question": message,
                "sessionId": session_id,
                "overrideConfig": context or {}
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.flowise_url}/api/v1/prediction/your-chatflow-id",
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Flowise API error: {response.status_code} - {response.text}")
                    return {"text": "I'm sorry, I'm having trouble connecting to my knowledge base. Please try again later."}
                    
        except Exception as e:
            logger.error(f"Error communicating with Flowise: {str(e)}")
            return {"text": "I'm experiencing technical difficulties. Please try again in a moment."}

class TourChatbot:
    def __init__(self, flowise_client: FlowiseClient = None):
        self.flowise_client = flowise_client or FlowiseClient()
        self.intent_keywords = {
            "booking": ["book", "reserve", "booking", "reservation", "purchase", "buy"],
            "recommendations": ["recommend", "suggest", "find", "search", "looking for", "want"],
            "information": ["info", "information", "details", "tell me", "what is", "how"],
            "price": ["price", "cost", "expensive", "cheap", "budget", "affordable"],
            "availability": ["available", "availability", "dates", "when", "schedule"],
            "cancellation": ["cancel", "refund", "change", "modify", "reschedule"],
            "support": ["help", "support", "problem", "issue", "contact"]
        }
        
    def _detect_intent(self, message: str) -> str:
        """Detect user intent from message"""
        message_lower = message.lower()
        
        for intent, keywords in self.intent_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                return intent
                
        return "general"
    
    def _extract_entities(self, message: str) -> Dict[str, Any]:
        """Extract entities like destinations, dates, budget from message"""
        entities = {}
        message_lower = message.lower()
        
        # Extract destination mentions
        initialize_sample_data()
        for package in packages_db:
            dest_city = package.destination["city"].lower()
            dest_country = package.destination["country"].lower()
            
            if dest_city in message_lower or dest_country in message_lower:
                entities["destination"] = f"{package.destination['city']}, {package.destination['country']}"
                break
        
        # Extract budget mentions (simple regex patterns)
        import re
        price_patterns = [
            r'\$(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?) dollars?',
            r'budget of (\d+)',
            r'under (\d+)',
            r'below (\d+)'
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, message_lower)
            if match:
                try:
                    entities["budget"] = float(match.group(1).replace(',', ''))
                    break
                except:
                    pass
        
        # Extract duration mentions
        duration_patterns = [
            r'(\d+) days?',
            r'(\d+) weeks?',
            r'(\d+)-day',
            r'week long',
            r'weekend'
        ]
        
        for pattern in duration_patterns:
            match = re.search(pattern, message_lower)
            if match:
                if 'week' in pattern:
                    if match.group(1):
                        entities["duration"] = int(match.group(1)) * 7
                    else:  # weekend or week long
                        entities["duration"] = 7 if "week long" in message_lower else 2
                else:
                    entities["duration"] = int(match.group(1))
                break
        
        return entities
    
    def _get_tour_recommendations(self, entities: Dict[str, Any], limit: int = 3) -> List[TourPackage]:
        """Get tour recommendations based on extracted entities"""
        initialize_sample_data()
        
        filtered_packages = packages_db.copy()
        
        # Filter by budget
        if "budget" in entities:
            budget = entities["budget"]
            filtered_packages = [p for p in filtered_packages if p.price <= budget]
        
        # Filter by destination
        if "destination" in entities:
            dest = entities["destination"].lower()
            filtered_packages = [
                p for p in filtered_packages 
                if dest in f"{p.destination['city']}, {p.destination['country']}".lower()
            ]
        
        # Filter by duration
        if "duration" in entities:
            duration = entities["duration"]
            filtered_packages = [
                p for p in filtered_packages 
                if abs(p.duration - duration) <= 3
            ]
        
        # Sort by rating and return top matches
        filtered_packages.sort(key=lambda x: x.rating, reverse=True)
        return filtered_packages[:limit]
    
    def _generate_package_summary(self, package: TourPackage) -> str:
        """Generate a brief summary of a tour package"""
        return (
            f"**{package.title}** (${package.price:,.2f})\n"
            f"📍 {package.destination['city']}, {package.destination['country']}\n"
            f"⏱️ {package.duration} days | ⭐ {package.rating}/5 ({package.review_count} reviews)\n"
            f"🎯 {package.category.value.title()} | 💪 {package.difficulty.value.title()}\n"
            f"✨ Highlights: {', '.join(package.highlights[:2])}"
        )
    
    async def process_message(self, chat_message: ChatMessage) -> ChatResponse:
        """Process incoming chat message and generate response"""
        session_id = chat_message.session_id or str(uuid.uuid4())
        
        # Detect intent and extract entities
        intent = self._detect_intent(chat_message.message)
        entities = self._extract_entities(chat_message.message)
        
        # Initialize session if new
        if session_id not in self.flowise_client.sessions:
            self.flowise_client.sessions[session_id] = {
                "created_at": datetime.now(),
                "context": {},
                "user_id": chat_message.user_id
            }
        
        # Update session context
        session = self.flowise_client.sessions[session_id]
        session["context"].update(entities)
        
        response_text = ""
        suggestions = []
        recommended_packages = []
        confidence = 0.8
        
        try:
            if intent == "recommendations":
                # Get tour recommendations
                recommendations = self._get_tour_recommendations(entities)
                
                if recommendations:
                    response_text = "🌟 Here are some amazing tour packages I'd recommend for you:\n\n"
                    
                    for i, package in enumerate(recommendations, 1):
                        response_text += f"{i}. {self._generate_package_summary(package)}\n\n"
                        recommended_packages.append(package.id)
                    
                    response_text += "Would you like more details about any of these packages, or should I find something different?"
                    
                    suggestions = [
                        "Tell me more about the first option",
                        "Show me something cheaper",
                        "Find adventure tours",
                        "I want to book this package"
                    ]
                else:
                    response_text = "I couldn't find any packages matching your criteria. Let me help you find something great! What type of experience are you looking for?"
                    suggestions = [
                        "Adventure tours",
                        "Cultural experiences", 
                        "Beach vacations",
                        "Luxury travel"
                    ]
                    confidence = 0.5
                    
            elif intent == "information":
                # Use Flowise for detailed information
                flowise_response = await self.flowise_client.send_message(
                    chat_message.message, 
                    session_id, 
                    context=session["context"]
                )
                response_text = flowise_response.get("text", "I'd be happy to help you with information about our tours!")
                
            elif intent == "booking":
                response_text = "🎉 Great choice! I'd love to help you book a tour. To proceed with your booking, I'll need a few details:\n\n"
                response_text += "1. Which tour package interests you?\n"
                response_text += "2. Your preferred travel dates\n"
                response_text += "3. Number of travelers\n"
                response_text += "4. Any special requirements\n\n"
                response_text += "You can also browse our packages and book directly through our website!"
                
                suggestions = [
                    "Show me available packages",
                    "I want adventure tours",
                    "Beach vacation packages",
                    "What dates are available?"
                ]
                
            elif intent == "price":
                budget_info = "💰 Our tour packages range from budget-friendly to luxury experiences:\n\n"
                budget_info += "🏕️ **Budget Tours**: $500 - $1,500\n"
                budget_info += "🏨 **Standard Tours**: $1,500 - $3,000\n"
                budget_info += "✨ **Premium Tours**: $3,000 - $5,000+\n\n"
                budget_info += "What's your budget range? I can find perfect packages for you!"
                
                response_text = budget_info
                suggestions = [
                    "Under $1,000",
                    "$1,000 - $2,500", 
                    "$2,500 - $5,000",
                    "Luxury options"
                ]
                
            else:
                # Use Flowise for general queries
                flowise_response = await self.flowise_client.send_message(
                    chat_message.message,
                    session_id,
                    context=session["context"]
                )
                response_text = flowise_response.get("text", "I'm here to help you find the perfect tour! What can I assist you with today?")
                
                suggestions = [
                    "Find tour recommendations",
                    "Check package prices",
                    "Book a tour",
                    "Get travel information"
                ]
                
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            response_text = "I apologize, but I'm experiencing some technical difficulties. Please try again in a moment, or feel free to browse our tour packages directly!"
            confidence = 0.3
        
        return ChatResponse(
            response=response_text,
            suggestions=suggestions,
            recommended_packages=recommended_packages,
            session_id=session_id,
            confidence=confidence
        )

# Global chatbot instance
tour_chatbot = TourChatbot()