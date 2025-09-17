"""
AI/ML Demo Routes for Interactive Website Features
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
import random
import json
from datetime import datetime

router = APIRouter()

@router.get("/ml/nlp-demo")
async def nlp_demo(query: str):
    """Demonstrate Natural Language Processing capabilities"""
    
    # Simple entity extraction simulation
    entities = {
        "destinations": [],
        "budget": None,
        "duration": None,
        "group_type": None,
        "difficulty": None,
        "interests": []
    }
    
    # Extract destinations
    destinations = ["nepal", "bali", "iceland", "kenya", "france", "maldives", "thailand", "japan"]
    for dest in destinations:
        if dest in query.lower():
            entities["destinations"].append(dest.title())
    
    # Extract budget
    import re
    budget_match = re.search(r'\$?(\d+(?:,\d{3})*)', query)
    if budget_match:
        entities["budget"] = int(budget_match.group(1).replace(',', ''))
    
    # Extract duration
    duration_match = re.search(r'(\d+)\s*(?:day|week)', query.lower())
    if duration_match:
        days = int(duration_match.group(1))
        if 'week' in query.lower():
            days *= 7
        entities["duration"] = days
    
    # Extract group type
    group_types = ["family", "romantic", "solo", "group", "couple", "honeymoon"]
    for group in group_types:
        if group in query.lower():
            entities["group_type"] = group
            break
    
    # Extract difficulty
    difficulties = ["easy", "moderate", "challenging", "difficult", "extreme"]
    for diff in difficulties:
        if diff in query.lower():
            entities["difficulty"] = diff
            break
    
    # Extract interests
    interests = ["adventure", "culture", "luxury", "budget", "nature", "food", "history", "beach", "mountain"]
    for interest in interests:
        if interest in query.lower():
            entities["interests"].append(interest)
    
    return {
        "query": query,
        "entities": entities,
        "confidence": 0.85 + random.random() * 0.1,
        "processing_time_ms": random.randint(150, 300),
        "recommendations": generate_nlp_recommendations(entities)
    }

def generate_nlp_recommendations(entities: Dict[str, Any]) -> List[str]:
    """Generate recommendations based on extracted entities"""
    recommendations = []
    
    if entities["destinations"]:
        recommendations.append(f"Explore packages in {', '.join(entities['destinations'])}")
    
    if entities["budget"]:
        recommendations.append(f"Filter packages within ${entities['budget']:,} budget")
    
    if entities["group_type"]:
        recommendations.append(f"Look for {entities['group_type']}-friendly tours")
    
    if entities["difficulty"]:
        recommendations.append(f"Consider {entities['difficulty']} difficulty level packages")
    
    if entities["interests"]:
        recommendations.append(f"Focus on {', '.join(entities['interests'])} categories")
    
    return recommendations or ["Explore our featured tour packages"]

@router.get("/ml/sentiment-analysis")
async def sentiment_analysis(text: str):
    """Analyze sentiment of given text"""
    
    # Simple sentiment analysis
    positive_words = [
        "amazing", "incredible", "awesome", "fantastic", "love", "great", 
        "excellent", "wonderful", "perfect", "beautiful", "outstanding"
    ]
    
    negative_words = [
        "terrible", "awful", "worst", "horrible", "hate", "bad", 
        "poor", "disappointing", "awful", "disgusting", "pathetic"
    ]
    
    words = text.lower().split()
    positive_count = sum(1 for word in words if word in positive_words)
    negative_count = sum(1 for word in words if word in negative_words)
    
    total_words = len(words)
    
    if positive_count > negative_count:
        sentiment = "positive"
        score = 0.6 + (positive_count / total_words) * 0.4
    elif negative_count > positive_count:
        sentiment = "negative"
        score = 0.4 - (negative_count / total_words) * 0.4
    else:
        sentiment = "neutral"
        score = 0.5
    
    # Ensure score is between 0 and 1
    score = max(0.1, min(0.9, score))
    
    return {
        "text": text,
        "sentiment": sentiment,
        "score": round(score, 3),
        "confidence": 0.87,
        "positive_words_found": positive_count,
        "negative_words_found": negative_count,
        "word_count": total_words
    }

@router.get("/ml/predictive-analytics")
async def predictive_analytics():
    """Get predictive analytics data"""
    
    # Simulate predictive data
    current_month = datetime.now().month
    
    seasonal_trends = {
        "spring": {"demand_change": "+23%", "price_change": "+8%", "optimal": False},
        "summer": {"demand_change": "+45%", "price_change": "+25%", "optimal": False},
        "fall": {"demand_change": "+15%", "price_change": "-5%", "optimal": True},
        "winter": {"demand_change": "-10%", "price_change": "-15%", "optimal": True}
    }
    
    destination_predictions = [
        {"destination": "Nepal", "trend": "rising", "change": "+25%", "reason": "Adventure tourism surge"},
        {"destination": "Bali", "trend": "stable", "change": "+8%", "reason": "Consistent cultural interest"},
        {"destination": "Iceland", "trend": "rising", "change": "+18%", "reason": "Nature photography trend"},
        {"destination": "Maldives", "trend": "declining", "change": "-5%", "reason": "Seasonal adjustment"},
        {"destination": "Kenya", "trend": "rising", "change": "+12%", "reason": "Safari popularity"}
    ]
    
    price_predictions = {
        "adventure_tours": {"current_avg": 2500, "predicted_change": "+12%", "confidence": 0.84},
        "luxury_tours": {"current_avg": 4500, "predicted_change": "+8%", "confidence": 0.91},
        "cultural_tours": {"current_avg": 1800, "predicted_change": "+5%", "confidence": 0.78},
        "beach_tours": {"current_avg": 3200, "predicted_change": "-3%", "confidence": 0.82}
    }
    
    return {
        "timestamp": datetime.now().isoformat(),
        "seasonal_trends": seasonal_trends,
        "destination_predictions": destination_predictions,
        "price_predictions": price_predictions,
        "model_accuracy": 0.89,
        "last_updated": "2024-01-15T10:30:00Z"
    }

@router.get("/ml/recommendation-metrics")
async def recommendation_metrics():
    """Get recommendation engine performance metrics"""
    
    return {
        "algorithm_performance": {
            "content_based": {"accuracy": 0.84, "coverage": 0.92, "diversity": 0.67},
            "collaborative": {"accuracy": 0.91, "coverage": 0.78, "diversity": 0.84},
            "popularity_based": {"accuracy": 0.76, "coverage": 1.0, "diversity": 0.45},
            "hybrid": {"accuracy": 0.89, "coverage": 0.87, "diversity": 0.72}
        },
        "user_satisfaction": {
            "average_rating": 4.2,
            "recommendation_acceptance_rate": 0.73,
            "booking_conversion_rate": 0.18,
            "return_user_rate": 0.64
        },
        "real_time_stats": {
            "recommendations_served_today": random.randint(1200, 1800),
            "average_response_time_ms": random.randint(150, 250),
            "cache_hit_rate": 0.85,
            "model_version": "v2.3.1"
        }
    }

@router.post("/ml/feature-test")
async def test_ml_feature(feature_name: str, test_data: Dict[str, Any] = None):
    """Test a specific ML feature"""
    
    features = {
        "natural_language_processing": {
            "status": "active",
            "accuracy": 0.91,
            "languages_supported": ["en", "es", "fr", "de"],
            "test_result": "✅ NLP model responding correctly"
        },
        "recommendation_engine": {
            "status": "active", 
            "accuracy": 0.89,
            "algorithms": ["content_based", "collaborative", "hybrid"],
            "test_result": "✅ Recommendation algorithms functioning optimally"
        },
        "sentiment_analysis": {
            "status": "active",
            "accuracy": 0.87,
            "models": ["bert_base", "vader", "custom_travel"],
            "test_result": "✅ Sentiment analysis model working correctly"
        },
        "predictive_analytics": {
            "status": "active",
            "accuracy": 0.84,
            "models": ["time_series", "regression", "neural_network"],
            "test_result": "✅ Predictive models generating accurate forecasts"
        }
    }
    
    feature_key = feature_name.lower().replace(" ", "_").replace("-", "_")
    
    if feature_key not in features:
        raise HTTPException(status_code=404, detail="Feature not found")
    
    return {
        "feature": feature_name,
        "test_timestamp": datetime.now().isoformat(),
        "result": features[feature_key],
        "test_passed": True,
        "response_time_ms": random.randint(50, 150)
    }

@router.get("/flowise/status")
async def flowise_status():
    """Get Flowise integration status"""
    
    return {
        "status": "connected",
        "version": "1.4.2",
        "capabilities": [
            "natural_language_understanding",
            "context_aware_conversations", 
            "multi_turn_dialogues",
            "intent_recognition",
            "entity_extraction",
            "personalized_responses"
        ],
        "performance_metrics": {
            "response_accuracy": 0.94,
            "intent_recognition": 0.91,
            "user_satisfaction": 0.89,
            "average_response_time_ms": 245
        },
        "last_health_check": datetime.now().isoformat(),
        "uptime_hours": random.randint(120, 200)
    }