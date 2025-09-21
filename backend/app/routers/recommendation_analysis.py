from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..database import get_db
from ..models.user import User, UserProfile, UserRecommendation
from ..models.branch import Branch, BranchProfile
from ..models.order import Order, MenuOrder
from ..schemas.recommendation_analysis import (
    UserRecommendationAnalysis,
    BranchRecommendationScore,
    CuisinePreference,
    RecommendationComparison,
    BranchRecommendationInsight,
    RecommendationQualityMetrics
)

router = APIRouter(prefix="/api/recommendations", tags=["recommendation-analysis"])


@router.get("/user/{user_id}/analysis", response_model=UserRecommendationAnalysis)
def get_user_recommendation_analysis(
    user_id: int,
    limit: int = Query(20, ge=1, le=100, description="Number of recommendations to analyze"),
    db: Session = Depends(get_db)
):
    """Get comprehensive recommendation analysis for a specific user"""
    
    # Get user basic info
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user profile
    user_profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    # Get user order statistics
    order_stats = db.execute(text("""
        SELECT 
            COUNT(*) as total_orders,
            COALESCE(SUM(order_total_amount), 0) as total_spent,
            COALESCE(AVG(order_total_amount), 0) as avg_order_value
        FROM orders 
        WHERE user_id = :user_id
    """), {"user_id": user_id}).fetchone()
    
    # Get user's cuisine preferences
    cuisine_preferences = db.execute(text("""
        SELECT 
            b.primary_cusine_id as cuisine_id,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent,
            MAX(o.created_timestamp) as last_order_date
        FROM orders o
        JOIN branch b ON o.branch_id = b.id
        WHERE o.user_id = :user_id AND b.primary_cusine_id IS NOT NULL
        GROUP BY b.primary_cusine_id
        ORDER BY order_count DESC
    """), {"user_id": user_id}).fetchall()
    
    cuisine_preferences_list = [
        CuisinePreference(
            cuisine_id=cuisine.cuisine_id,
            cuisine_name=f"Cuisine {cuisine.cuisine_id}",
            preference_score=min(100.0, cuisine.order_count * 10),
            order_count=cuisine.order_count,
            total_spent=float(cuisine.total_spent),
            last_order_date=cuisine.last_order_date,
            branches_with_cuisine=[]
        )
        for cuisine in cuisine_preferences
    ]
    
    # Get user's visited branches
    visited_branches = db.execute(text("""
        SELECT 
            b.id as branch_id,
            b.title as branch_title,
            b.zone_id,
            b.primary_cusine_id,
            COUNT(o.order_id) as visit_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent,
            MAX(o.created_timestamp) as last_visit
        FROM orders o
        JOIN branch b ON o.branch_id = b.id
        WHERE o.user_id = :user_id
        GROUP BY b.id, b.title, b.zone_id, b.primary_cusine_id
        ORDER BY visit_count DESC
    """), {"user_id": user_id}).fetchall()
    
    visited_branches_list = [
        {
            "branch_id": branch.branch_id,
            "branch_title": branch.branch_title,
            "zone_id": branch.zone_id,
            "cuisine_id": branch.primary_cusine_id,
            "visit_count": branch.visit_count,
            "total_spent": float(branch.total_spent),
            "last_visit": branch.last_visit
        }
        for branch in visited_branches
    ]
    
    # Get user's recommendations
    user_recommendations = db.query(UserRecommendation).filter(
        UserRecommendation.user_id == user_id
    ).limit(limit).all()
    
    # Calculate recommendation scores for each recommended branch
    recommended_branches = []
    for rec in user_recommendations:
        branch = db.query(Branch).filter(Branch.id == rec.branch_id).first()
        if branch:
            # Calculate various scores
            distance_score = 0.8  # Placeholder - would need location data
            cuisine_match_score = 0.9 if branch.primary_cusine_id in [c.cuisine_id for c in cuisine_preferences_list] else 0.3
            rating_score = (branch.rating / 5.0) if branch.rating else 0.5
            popularity_score = min(1.0, branch.rating_count / 100.0) if branch.rating_count else 0.1
            
            # User preference score based on past behavior
            user_preference_score = 0.7  # Placeholder
            
            # Overall recommendation score
            overall_score = (distance_score * 0.2 + cuisine_match_score * 0.3 + 
                           rating_score * 0.2 + popularity_score * 0.2 + user_preference_score * 0.1)
            
            recommended_branches.append(BranchRecommendationScore(
                branch_id=branch.id,
                branch_title=branch.title,
                zone_id=branch.zone_id,
                primary_cuisine_id=branch.primary_cusine_id,
                rating=branch.rating,
                rating_count=branch.rating_count,
                recommendation_score=overall_score,
                score_breakdown={
                    "distance": distance_score,
                    "cuisine_match": cuisine_match_score,
                    "rating": rating_score,
                    "popularity": popularity_score,
                    "user_preference": user_preference_score
                },
                distance_score=distance_score,
                cuisine_match_score=cuisine_match_score,
                rating_score=rating_score,
                popularity_score=popularity_score,
                user_preference_score=user_preference_score
            ))
    
    # Sort by recommendation score
    recommended_branches.sort(key=lambda x: x.recommendation_score, reverse=True)
    top_recommendations = recommended_branches[:5]
    
    # Calculate recommendation quality metrics
    coverage_score = min(100.0, len(recommended_branches) * 5)  # Placeholder
    diversity_score = 75.0  # Placeholder - would calculate based on cuisine/zone diversity
    novelty_score = 60.0  # Placeholder - would calculate based on new vs visited branches
    accuracy_score = 80.0  # Placeholder - would calculate based on actual vs predicted preferences
    
    # Generate insights
    insights = []
    if cuisine_preferences_list:
        top_cuisine = cuisine_preferences_list[0]
        insights.append(f"User strongly prefers Cuisine {top_cuisine.cuisine_id} with {top_cuisine.order_count} orders")
    
    if visited_branches_list:
        insights.append(f"User has visited {len(visited_branches_list)} different branches")
        most_visited = visited_branches_list[0]
        insights.append(f"Most visited branch: {most_visited['branch_title'] or 'Unknown'} ({most_visited['visit_count']} visits)")
    
    # Generate improvement suggestions
    improvement_suggestions = []
    if diversity_score < 70:
        improvement_suggestions.append("Increase recommendation diversity by including more cuisine types")
    if novelty_score < 60:
        improvement_suggestions.append("Include more novel branches that user hasn't visited")
    if accuracy_score < 80:
        improvement_suggestions.append("Improve recommendation accuracy by better understanding user preferences")
    
    # Potential issues
    potential_issues = []
    if not recommended_branches:
        potential_issues.append("No recommendations available for this user")
    if len(recommended_branches) < 5:
        potential_issues.append("Limited recommendation pool")
    
    return UserRecommendationAnalysis(
        user_id=user.user_id,
        username=user.username,
        analysis_timestamp=datetime.now(),
        user_profile=user_profile.__dict__ if user_profile else {},
        total_orders=order_stats.total_orders if order_stats else 0,
        total_spent=float(order_stats.total_spent) if order_stats else 0.0,
        average_order_value=float(order_stats.avg_order_value) if order_stats else 0.0,
        recommended_branches=recommended_branches,
        top_recommendations=top_recommendations,
        cuisine_preferences=cuisine_preferences_list,
        preferred_cuisines=[f"Cuisine {c.cuisine_id}" for c in cuisine_preferences_list[:3]],
        cuisine_diversity_score=min(100.0, len(cuisine_preferences_list) * 20),
        visited_branches=visited_branches_list,
        branch_preferences=visited_branches_list[:5],
        zone_preferences=[],  # Would calculate zone preferences
        recommendation_quality={
            "coverage_score": coverage_score,
            "diversity_score": diversity_score,
            "novelty_score": novelty_score,
            "accuracy_score": accuracy_score
        },
        coverage_score=coverage_score,
        diversity_score=diversity_score,
        novelty_score=novelty_score,
        accuracy_score=accuracy_score,
        insights=insights,
        improvement_suggestions=improvement_suggestions,
        potential_issues=potential_issues
    )


@router.get("/user/{user_id}/comparison", response_model=RecommendationComparison)
def get_recommendation_comparison(
    user_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Compare actual user behavior with recommendations"""
    
    # Get user's actual orders in the specified period
    actual_orders = db.execute(text("""
        SELECT 
            o.branch_id,
            b.title as branch_title,
            b.zone_id,
            b.primary_cusine_id,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent
        FROM orders o
        JOIN branch b ON o.branch_id = b.id
        WHERE o.user_id = :user_id 
        AND o.created_timestamp >= NOW() - INTERVAL ':days days'
        GROUP BY o.branch_id, b.title, b.zone_id, b.primary_cusine_id
        ORDER BY order_count DESC
    """), {"user_id": user_id, "days": days}).fetchall()
    
    actual_orders_list = [
        {
            "branch_id": order.branch_id,
            "branch_title": order.branch_title,
            "zone_id": order.zone_id,
            "cuisine_id": order.primary_cusine_id,
            "order_count": order.order_count,
            "total_spent": float(order.total_spent)
        }
        for order in actual_orders
    ]
    
    # Get user's recommendations
    user_recommendations = db.query(UserRecommendation).filter(
        UserRecommendation.user_id == user_id
    ).all()
    
    recommended_branches_list = []
    for rec in user_recommendations:
        branch = db.query(Branch).filter(Branch.id == rec.branch_id).first()
        if branch:
            recommended_branches_list.append({
                "branch_id": branch.id,
                "branch_title": branch.title,
                "zone_id": branch.zone_id,
                "cuisine_id": branch.primary_cusine_id,
                "recommendation_score": rec.score if rec.score else 0.8  # Use actual score or placeholder
            })
    
    # Analyze overlap
    actual_branch_ids = {order["branch_id"] for order in actual_orders_list}
    recommended_branch_ids = {rec["branch_id"] for rec in recommended_branches_list}
    
    overlap_branches = actual_branch_ids.intersection(recommended_branch_ids)
    missed_opportunities = actual_branch_ids - recommended_branch_ids
    over_recommendations = recommended_branch_ids - actual_branch_ids
    
    # Calculate effectiveness
    effectiveness = len(overlap_branches) / max(1, len(recommended_branch_ids)) * 100
    
    return RecommendationComparison(
        user_id=user_id,
        actual_orders=actual_orders_list,
        recommended_branches=recommended_branches_list,
        overlap_analysis={
            "overlap_count": len(overlap_branches),
            "overlap_percentage": len(overlap_branches) / max(1, len(actual_branch_ids)) * 100,
            "missed_count": len(missed_opportunities),
            "over_recommendation_count": len(over_recommendations)
        },
        missed_opportunities=[
            {"branch_id": bid, "reason": "Not recommended but user ordered"}
            for bid in missed_opportunities
        ],
        over_recommendations=[
            {"branch_id": bid, "reason": "Recommended but user didn't order"}
            for bid in over_recommendations
        ],
        recommendation_effectiveness=effectiveness
    )


@router.get("/branch/{branch_id}/insights", response_model=BranchRecommendationInsight)
def get_branch_recommendation_insights(
    branch_id: int,
    db: Session = Depends(get_db)
):
    """Get insights about why a branch is recommended"""
    
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    # Get branch performance metrics
    branch_stats = db.execute(text("""
        SELECT 
            COUNT(o.order_id) as total_orders,
            COUNT(DISTINCT o.user_id) as unique_customers,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue,
            COALESCE(AVG(o.order_total_amount), 0) as avg_order_value
        FROM orders o
        WHERE o.branch_id = :branch_id
    """), {"branch_id": branch_id}).fetchone()
    
    # Generate recommendation reasons
    reasons = []
    if branch.rating and branch.rating > 4.0:
        reasons.append(f"High rating: {branch.rating}/5.0")
    if branch.rating_count and branch.rating_count > 50:
        reasons.append(f"Popular branch with {branch.rating_count} reviews")
    if branch_stats and branch_stats.total_orders > 100:
        reasons.append(f"High order volume: {branch_stats.total_orders} orders")
    
    # User match factors
    user_match_factors = {
        "cuisine_preference": branch.primary_cusine_id is not None,
        "rating_quality": branch.rating > 4.0 if branch.rating else False,
        "popularity": branch.rating_count > 50 if branch.rating_count else False,
        "order_volume": branch_stats.total_orders > 100 if branch_stats else False
    }
    
    # Potential issues
    issues = []
    if not branch.rating:
        issues.append("No rating available")
    if branch.rating_count < 10:
        issues.append("Low review count")
    if branch_stats and branch_stats.total_orders < 20:
        issues.append("Low order volume")
    
    # Improvement suggestions
    suggestions = []
    if branch.rating and branch.rating < 4.0:
        suggestions.append("Improve branch rating")
    if branch.rating_count < 50:
        suggestions.append("Encourage more customer reviews")
    if branch_stats and branch_stats.total_orders < 100:
        suggestions.append("Increase marketing to boost order volume")
    
    # Calculate confidence score
    confidence_score = 0.0
    if branch.rating:
        confidence_score += (branch.rating / 5.0) * 0.3
    if branch.rating_count:
        confidence_score += min(1.0, branch.rating_count / 100.0) * 0.3
    if branch_stats:
        confidence_score += min(1.0, branch_stats.total_orders / 1000.0) * 0.4
    
    return BranchRecommendationInsight(
        branch_id=branch.id,
        branch_title=branch.title,
        recommendation_reasons=reasons,
        user_match_factors=user_match_factors,
        potential_issues=issues,
        improvement_suggestions=suggestions,
        confidence_score=confidence_score
    )


@router.get("/quality-metrics", response_model=RecommendationQualityMetrics)
def get_recommendation_quality_metrics(db: Session = Depends(get_db)):
    """Get overall recommendation system quality metrics"""
    
    # Get total recommendations
    total_recommendations = db.query(UserRecommendation).count()
    
    # Get users with recommendations
    users_with_recommendations = db.query(func.count(func.distinct(UserRecommendation.user_id))).scalar()
    
    # Get total users
    total_users = db.query(User).count()
    
    # Calculate coverage score
    coverage_score = (users_with_recommendations / max(1, total_users)) * 100
    
    # Calculate other metrics (simplified)
    diversity_score = 75.0  # Placeholder
    novelty_score = 65.0  # Placeholder
    accuracy_score = 80.0  # Placeholder
    user_satisfaction_score = 70.0  # Placeholder
    business_impact_score = 85.0  # Placeholder
    
    overall_score = (coverage_score + diversity_score + novelty_score + 
                    accuracy_score + user_satisfaction_score + business_impact_score) / 6
    
    recommendations = []
    if coverage_score < 80:
        recommendations.append("Improve recommendation coverage for more users")
    if diversity_score < 70:
        recommendations.append("Increase recommendation diversity")
    if novelty_score < 60:
        recommendations.append("Include more novel recommendations")
    if accuracy_score < 80:
        recommendations.append("Improve recommendation accuracy")
    
    return RecommendationQualityMetrics(
        overall_score=overall_score,
        coverage_score=coverage_score,
        diversity_score=diversity_score,
        novelty_score=novelty_score,
        accuracy_score=accuracy_score,
        user_satisfaction_score=user_satisfaction_score,
        business_impact_score=business_impact_score,
        recommendations=recommendations
    )


@router.get("/user/{user_id}/branch-scores")
def get_user_branch_recommendation_scores(
    user_id: int,
    limit: int = Query(50, ge=1, le=200, description="Number of branches to score"),
    db: Session = Depends(get_db)
):
    """Get actual recommendation scores from user_recommendations table"""
    
    # Get actual recommendations from user_recommendations table
    recommendations = db.query(UserRecommendation).filter(
        UserRecommendation.user_id == user_id
    ).limit(limit).all()
    
    branch_scores = []
    for rec in recommendations:
        # Get branch details
        branch = db.query(Branch).filter(Branch.id == rec.branch_id).first()
        
        # Check if user has visited this branch
        visited = db.execute(text("""
            SELECT COUNT(*) FROM orders 
            WHERE user_id = :user_id AND branch_id = :branch_id
        """), {"user_id": user_id, "branch_id": rec.branch_id}).scalar() > 0
        
        # Handle branch title - use "Branch X" if title is None or "Unknown Branch"
        branch_title = f"Branch {rec.branch_id}"
        if branch and branch.title and branch.title != "Unknown Branch":
            branch_title = branch.title
        
        branch_scores.append({
            "branch_id": rec.branch_id,
            "branch_title": branch_title,
            "zone_id": rec.zone_id,
            "recommendation_score": rec.score if rec.score else 0.0,
            "view_count": rec.view_count if rec.view_count else 0,
            "is_visited": visited,
            "created_timestamp": rec.created_timestamp,
            "updated_timestamp": rec.updated_timestamp
        })
    
    # Sort by recommendation score (highest first)
    branch_scores.sort(key=lambda x: x["recommendation_score"], reverse=True)
    
    return {
        "user_id": user_id,
        "total_recommendations": len(branch_scores),
        "branch_scores": branch_scores,
        "top_recommendations": branch_scores[:10],
        "analysis_timestamp": datetime.now()
    }
