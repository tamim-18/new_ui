from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class BranchRecommendationScore(BaseModel):
    branch_id: int
    branch_title: Optional[str]
    zone_id: int
    primary_cuisine_id: Optional[int]
    rating: Optional[float]
    rating_count: int
    recommendation_score: float
    score_breakdown: Dict[str, Any]
    distance_score: Optional[float]
    cuisine_match_score: Optional[float]
    rating_score: Optional[float]
    popularity_score: Optional[float]
    user_preference_score: Optional[float]


class CuisinePreference(BaseModel):
    cuisine_id: int
    cuisine_name: Optional[str]
    preference_score: float
    order_count: int
    total_spent: float
    last_order_date: Optional[datetime]
    branches_with_cuisine: List[int]


class UserRecommendationAnalysis(BaseModel):
    user_id: int
    username: str
    analysis_timestamp: datetime
    
    # User Profile Data
    user_profile: Dict[str, Any]
    total_orders: int
    total_spent: float
    average_order_value: float
    
    # Recommendation Scores
    recommended_branches: List[BranchRecommendationScore]
    top_recommendations: List[BranchRecommendationScore]
    
    # Cuisine Analysis
    cuisine_preferences: List[CuisinePreference]
    preferred_cuisines: List[str]
    cuisine_diversity_score: float
    
    # Branch Analysis
    visited_branches: List[Dict[str, Any]]
    branch_preferences: List[Dict[str, Any]]
    zone_preferences: List[Dict[str, Any]]
    
    # Recommendation Quality Metrics
    recommendation_quality: Dict[str, Any]
    coverage_score: float
    diversity_score: float
    novelty_score: float
    accuracy_score: float
    
    # Insights and Suggestions
    insights: List[str]
    improvement_suggestions: List[str]
    potential_issues: List[str]


class RecommendationComparison(BaseModel):
    user_id: int
    actual_orders: List[Dict[str, Any]]
    recommended_branches: List[Dict[str, Any]]
    overlap_analysis: Dict[str, Any]
    missed_opportunities: List[Dict[str, Any]]
    over_recommendations: List[Dict[str, Any]]
    recommendation_effectiveness: float


class BranchRecommendationInsight(BaseModel):
    branch_id: int
    branch_title: Optional[str]
    recommendation_reasons: List[str]
    user_match_factors: Dict[str, Any]
    potential_issues: List[str]
    improvement_suggestions: List[str]
    confidence_score: float


class RecommendationQualityMetrics(BaseModel):
    overall_score: float
    coverage_score: float
    diversity_score: float
    novelty_score: float
    accuracy_score: float
    user_satisfaction_score: float
    business_impact_score: float
    recommendations: List[str]
