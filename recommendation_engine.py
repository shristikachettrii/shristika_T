"""
AI/ML Recommendation Engine for Tour Packages
Uses collaborative filtering, content-based filtering, and hybrid approaches
"""
import json
import numpy as np
from typing import List, Dict, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import pandas as pd
from datetime import datetime, date
import logging

from models import (
    TourPackage, User, UserPreferences, RecommendationRequest, 
    RecommendationResponse, TourCategory, DifficultyLevel
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TourRecommendationEngine:
    def __init__(self):
        self.packages: List[TourPackage] = []
        self.users: List[User] = []
        self.user_item_matrix = None
        self.content_features = None
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def load_data(self, packages: List[TourPackage], users: List[User]):
        """Load tour packages and user data"""
        self.packages = packages
        self.users = users
        logger.info(f"Loaded {len(packages)} packages and {len(users)} users")
        
    def _create_content_features(self) -> np.ndarray:
        """Create content-based features for packages"""
        features = []
        
        for package in self.packages:
            # Text features
            text_content = f"{package.title} {package.description} {' '.join(package.highlights)} {' '.join(package.tags)}"
            
            # Numerical features
            numerical_features = [
                package.price,
                package.duration,
                package.rating,
                package.max_group_size,
                len(package.activities),
                len(package.accommodations)
            ]
            
            # Categorical features (one-hot encoded)
            category_features = [1 if cat.value == package.category else 0 for cat in TourCategory]
            difficulty_features = [1 if diff.value == package.difficulty else 0 for diff in DifficultyLevel]
            
            # Combine all features
            feature_dict = {
                'text': text_content,
                'numerical': numerical_features,
                'category': category_features,
                'difficulty': difficulty_features
            }
            features.append(feature_dict)
            
        return features
    
    def _create_user_item_matrix(self) -> np.ndarray:
        """Create user-item interaction matrix"""
        user_ids = [user.id for user in self.users]
        package_ids = [pkg.id for pkg in self.packages]
        
        matrix = np.zeros((len(user_ids), len(package_ids)))
        
        for i, user in enumerate(self.users):
            for j, package in enumerate(self.packages):
                # Rating based on booking history and favorites
                if package.id in user.booking_history:
                    matrix[i][j] = 5.0  # Booked = high rating
                elif package.id in user.favorite_packages:
                    matrix[i][j] = 4.0  # Favorited = good rating
                    
        return matrix
    
    def train(self):
        """Train the recommendation models"""
        if not self.packages or not self.users:
            logger.warning("No data available for training")
            return
            
        # Create content features
        content_features = self._create_content_features()
        
        # Extract text features
        text_features = [f['text'] for f in content_features]
        text_matrix = self.tfidf_vectorizer.fit_transform(text_features).toarray()
        
        # Extract and normalize numerical features
        numerical_features = np.array([f['numerical'] for f in content_features])
        numerical_features = self.scaler.fit_transform(numerical_features)
        
        # Combine categorical features
        categorical_features = []
        for f in content_features:
            categorical_features.append(f['category'] + f['difficulty'])
        categorical_features = np.array(categorical_features)
        
        # Combine all content features
        self.content_features = np.hstack([text_matrix, numerical_features, categorical_features])
        
        # Create user-item matrix
        self.user_item_matrix = self._create_user_item_matrix()
        
        self.is_trained = True
        logger.info("Recommendation engine trained successfully")
    
    def _content_based_recommendations(self, user_preferences: UserPreferences, top_k: int = 10) -> List[Tuple[str, float]]:
        """Generate content-based recommendations"""
        if not self.is_trained:
            return []
            
        scores = []
        
        for i, package in enumerate(self.packages):
            score = 0.0
            
            # Category preference matching
            if package.category in user_preferences.preferred_categories:
                score += 0.3
                
            # Budget matching
            if (user_preferences.budget_range["min"] <= package.price <= user_preferences.budget_range["max"]):
                score += 0.2
            else:
                # Penalty for being outside budget
                if package.price > user_preferences.budget_range["max"]:
                    score -= 0.1
                    
            # Duration matching
            if (user_preferences.preferred_duration["min"] <= package.duration <= user_preferences.preferred_duration["max"]):
                score += 0.2
                
            # Difficulty matching
            if package.difficulty in user_preferences.difficulty_preference:
                score += 0.15
                
            # Destination matching
            if package.destination.city in user_preferences.preferred_destinations or \
               package.destination.country in user_preferences.preferred_destinations:
                score += 0.15
                
            scores.append((package.id, score))
            
        # Sort by score and return top k
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
    
    def _collaborative_filtering_recommendations(self, user_id: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Generate collaborative filtering recommendations"""
        if not self.is_trained or self.user_item_matrix is None:
            return []
            
        user_idx = None
        for i, user in enumerate(self.users):
            if user.id == user_id:
                user_idx = i
                break
                
        if user_idx is None:
            return []
            
        # Calculate user similarity using cosine similarity
        user_similarities = cosine_similarity([self.user_item_matrix[user_idx]], self.user_item_matrix)[0]
        
        # Find similar users (excluding self)
        similar_users = [(i, sim) for i, sim in enumerate(user_similarities) if i != user_idx and sim > 0.1]
        similar_users.sort(key=lambda x: x[1], reverse=True)
        
        # Get recommendations from similar users
        recommendations = {}
        for similar_user_idx, similarity in similar_users[:5]:  # Top 5 similar users
            for pkg_idx, rating in enumerate(self.user_item_matrix[similar_user_idx]):
                if rating > 0 and self.user_item_matrix[user_idx][pkg_idx] == 0:  # Not yet rated by current user
                    pkg_id = self.packages[pkg_idx].id
                    if pkg_id not in recommendations:
                        recommendations[pkg_id] = 0
                    recommendations[pkg_id] += rating * similarity
                    
        # Sort and return top k
        sorted_recommendations = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        return sorted_recommendations[:top_k]
    
    def _popularity_based_recommendations(self, top_k: int = 10) -> List[Tuple[str, float]]:
        """Generate popularity-based recommendations"""
        popularity_scores = []
        
        for package in self.packages:
            # Calculate popularity score based on rating and review count
            popularity = package.rating * np.log(package.review_count + 1)
            popularity_scores.append((package.id, popularity))
            
        popularity_scores.sort(key=lambda x: x[1], reverse=True)
        return popularity_scores[:top_k]
    
    def get_recommendations(self, request: RecommendationRequest) -> RecommendationResponse:
        """Get hybrid recommendations for a user"""
        if not self.is_trained:
            self.train()
            
        content_recs = []
        collab_recs = []
        popularity_recs = self._popularity_based_recommendations(request.limit)
        
        # Content-based recommendations
        if request.preferences:
            content_recs = self._content_based_recommendations(request.preferences, request.limit)
            
        # Collaborative filtering recommendations
        if request.user_id:
            collab_recs = self._collaborative_filtering_recommendations(request.user_id, request.limit)
            
        # Hybrid scoring
        final_scores = {}
        
        # Weight content-based recommendations (40%)
        for pkg_id, score in content_recs:
            final_scores[pkg_id] = final_scores.get(pkg_id, 0) + score * 0.4
            
        # Weight collaborative filtering (40%)
        for pkg_id, score in collab_recs:
            final_scores[pkg_id] = final_scores.get(pkg_id, 0) + score * 0.4
            
        # Weight popularity (20%)
        for pkg_id, score in popularity_recs:
            final_scores[pkg_id] = final_scores.get(pkg_id, 0) + score * 0.2
            
        # Apply additional filters
        filtered_packages = []
        for package in self.packages:
            if package.id in final_scores:
                # Apply budget filter
                if request.budget and package.price > request.budget:
                    continue
                    
                # Apply duration filter
                if request.duration and abs(package.duration - request.duration) > 3:
                    continue
                    
                # Apply destination filter
                if request.destination and request.destination.lower() not in \
                   f"{package.destination.city} {package.destination.country}".lower():
                    continue
                    
                filtered_packages.append((package, final_scores[package.id]))
                
        # Sort by final score
        filtered_packages.sort(key=lambda x: x[1], reverse=True)
        
        # Prepare response
        recommended_packages = [pkg for pkg, score in filtered_packages[:request.limit]]
        
        # Generate explanation
        explanation = self._generate_explanation(request, len(content_recs), len(collab_recs), len(popularity_recs))
        
        # Calculate confidence score
        confidence = min(1.0, len(filtered_packages) / request.limit) if request.limit > 0 else 0.0
        
        return RecommendationResponse(
            recommendations=recommended_packages,
            explanation=explanation,
            confidence_score=confidence,
            filters_applied={
                "budget": request.budget,
                "duration": request.duration,
                "destination": request.destination
            }
        )
    
    def _generate_explanation(self, request: RecommendationRequest, content_count: int, 
                            collab_count: int, popularity_count: int) -> str:
        """Generate explanation for recommendations"""
        explanations = []
        
        if content_count > 0:
            explanations.append(f"Based on your preferences ({content_count} matches)")
            
        if collab_count > 0:
            explanations.append(f"Based on similar users' choices ({collab_count} matches)")
            
        if popularity_count > 0:
            explanations.append(f"Popular packages ({popularity_count} trending)")
            
        if request.budget:
            explanations.append(f"Within your budget of ${request.budget}")
            
        if request.destination:
            explanations.append(f"Matching destination: {request.destination}")
            
        return "Recommendations " + ", ".join(explanations) if explanations else "Based on overall popularity"

# Global recommendation engine instance
recommendation_engine = TourRecommendationEngine()