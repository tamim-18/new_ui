from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc
from typing import List, Optional
from ..database import get_db
from ..models.user import User, UserProfile, UserRecommendation
from ..models.order import Order
from ..models.branch import Branch
from ..schemas.user import (
    UserResponse, 
    UserProfileResponse, 
    UserStatsResponse,
    UserRecommendationResponse,
    UserOrderHistoryResponse,
    UserAnalyticsResponse
)

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of users to return"),
    db: Session = Depends(get_db)
):
    """Get list of users with pagination"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user by ID"""
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/{user_id}/profile", response_model=UserProfileResponse)
def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    """Get user profile with analytics data"""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    return profile


@router.get("/{user_id}/stats", response_model=UserStatsResponse)
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    """Get comprehensive user statistics"""
    # Get user basic info
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get order statistics
    order_stats = db.execute(text("""
        SELECT 
            COUNT(*) as total_orders,
            COALESCE(SUM(order_total_amount), 0) as total_spent,
            COALESCE(AVG(order_total_amount), 0) as avg_order_amount,
            MAX(created_timestamp) as last_order_date
        FROM orders 
        WHERE user_id = :user_id
    """), {"user_id": user_id}).fetchone()
    
    # Get unique items count
    unique_items = db.execute(text("""
        SELECT COUNT(DISTINCT menu_id) as unique_items
        FROM menu_orders 
        WHERE user_id = :user_id
    """), {"user_id": user_id}).scalar()
    
    # Get rich profile data from user_profile table
    favorite_cuisines = []
    favorite_branches = []
    preferred_categories = []
    preferred_menu_items = []
    top_zones = []
    most_frequent_location = {}
    
    try:
        profile_data = db.execute(text("""
            SELECT most_ordered_cuisines, preferred_branches, most_ordered_categories,
                   preferred_menu_items, top_zones, most_frequent_location
            FROM user_profile 
            WHERE user_id = :user_id
        """), {"user_id": user_id}).fetchone()
        
        if profile_data:
            import json
            
            # Extract cuisine names from most_ordered_cuisines JSON
            if profile_data.most_ordered_cuisines:
                cuisines_data = json.loads(profile_data.most_ordered_cuisines) if isinstance(profile_data.most_ordered_cuisines, str) else profile_data.most_ordered_cuisines
                favorite_cuisines = [str(cuisine.get('name', cuisine.get('id', ''))) for cuisine in cuisines_data if cuisine]
            
            # Extract branch names from preferred_branches JSON
            if profile_data.preferred_branches:
                branches_data = json.loads(profile_data.preferred_branches) if isinstance(profile_data.preferred_branches, str) else profile_data.preferred_branches
                favorite_branches = [f"Branch {branch.get('id', '')}" for branch in branches_data if branch]
            
            # Extract categories from most_ordered_categories JSON
            if profile_data.most_ordered_categories:
                categories_data = json.loads(profile_data.most_ordered_categories) if isinstance(profile_data.most_ordered_categories, str) else profile_data.most_ordered_categories
                preferred_categories = [{"id": cat.get('id', ''), "count": cat.get('count', 0)} for cat in categories_data if cat]
            
            # Extract menu items from preferred_menu_items JSON
            if profile_data.preferred_menu_items:
                menu_data = json.loads(profile_data.preferred_menu_items) if isinstance(profile_data.preferred_menu_items, str) else profile_data.preferred_menu_items
                preferred_menu_items = [{"id": item.get('id', ''), "count": item.get('count', 0)} for item in menu_data if item]
            
            # Extract zones from top_zones JSON
            if profile_data.top_zones:
                zones_data = json.loads(profile_data.top_zones) if isinstance(profile_data.top_zones, str) else profile_data.top_zones
                top_zones = [{"id": zone.get('id', ''), "count": zone.get('count', 0)} for zone in zones_data if zone]
            
            # Extract location data
            if profile_data.most_frequent_location:
                most_frequent_location = json.loads(profile_data.most_frequent_location) if isinstance(profile_data.most_frequent_location, str) else profile_data.most_frequent_location
                
    except Exception as e:
        print(f"Error extracting profile data: {e}")
        favorite_cuisines = []
        favorite_branches = []
        preferred_categories = []
        preferred_menu_items = []
        top_zones = []
        most_frequent_location = {}
    
    # Calculate order frequency
    order_frequency = None
    if order_stats and order_stats.total_orders > 1:
        try:
            first_order = db.execute(text("""
                SELECT MIN(created_timestamp) FROM orders WHERE user_id = :user_id
            """), {"user_id": user_id}).scalar()
            if first_order and order_stats.last_order_date:
                days_diff = (order_stats.last_order_date - first_order).days
                order_frequency = days_diff / order_stats.total_orders if order_stats.total_orders > 0 else None
        except:
            order_frequency = None
    
    return UserStatsResponse(
        user_id=user.user_id,
        username=user.username,
        total_orders=order_stats.total_orders if order_stats else 0,
        average_order_price=float(order_stats.avg_order_amount) if order_stats else 0.0,
        unique_items_ordered_count=unique_items or 0,
        total_spent=float(order_stats.total_spent) if order_stats else 0.0,
        favorite_cuisines=favorite_cuisines,
        favorite_branches=favorite_branches,
        preferred_categories=preferred_categories,
        preferred_menu_items=preferred_menu_items,
        top_zones=top_zones,
        most_frequent_location=most_frequent_location,
        last_order_date=order_stats.last_order_date if order_stats else None,
        order_frequency_days=order_frequency
    )


@router.get("/{user_id}/orders", response_model=List[UserOrderHistoryResponse])
def get_user_orders(
    user_id: int,
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(50, ge=1, le=500, description="Number of orders to return"),
    db: Session = Depends(get_db)
):
    """Get user's order history"""
    orders = db.execute(text("""
        SELECT 
            o.order_id,
            b.title as branch_title,
            o.order_total_amount,
            o.order_status,
            o.payment_status,
            o.created_timestamp
        FROM orders o
        LEFT JOIN branch b ON o.branch_id = b.id
        WHERE o.user_id = :user_id
        ORDER BY o.created_timestamp DESC
        OFFSET :skip LIMIT :limit
    """), {"user_id": user_id, "skip": skip, "limit": limit}).fetchall()
    
    return [
        UserOrderHistoryResponse(
            order_id=order.order_id,
            branch_title=order.branch_title,
            order_total_amount=order.order_total_amount,
            order_status=order.order_status,
            payment_status=order.payment_status,
            created_timestamp=order.created_timestamp
        )
        for order in orders
    ]


@router.get("/{user_id}/recommendations", response_model=List[UserRecommendationResponse])
def get_user_recommendations(
    user_id: int,
    limit: int = Query(20, ge=1, le=100, description="Number of recommendations to return"),
    db: Session = Depends(get_db)
):
    """Get user's recommendations"""
    recommendations = db.query(UserRecommendation).filter(
        UserRecommendation.user_id == user_id
    ).order_by(desc(UserRecommendation.score)).limit(limit).all()
    
    return recommendations


@router.get("/{user_id}/analytics", response_model=UserAnalyticsResponse)
def get_user_analytics(user_id: int, db: Session = Depends(get_db)):
    """Get comprehensive user analytics"""
    # Get user
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get profile
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    # Get stats
    stats = get_user_stats(user_id, db)
    
    # Get recent orders
    recent_orders = get_user_orders(user_id, skip=0, limit=10, db=db)
    
    # Get recommendations
    recommendations = get_user_recommendations(user_id, limit=10, db=db)
    
    return UserAnalyticsResponse(
        user=user,
        profile=profile,
        stats=stats,
        recent_orders=recent_orders,
        recommendations=recommendations
    )


@router.get("/top/customers")
def get_top_customers(
    limit: int = Query(10, ge=1, le=100, description="Number of top customers to return"),
    db: Session = Depends(get_db)
):
    """Get top customers by total spending"""
    top_customers = db.execute(text("""
        SELECT 
            u.user_id,
            u.username,
            COUNT(o.order_id) as total_orders,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent,
            COALESCE(AVG(o.order_total_amount), 0) as avg_order_amount,
            MAX(o.created_timestamp) as last_order_date
        FROM users u
        LEFT JOIN orders o ON u.user_id = o.user_id
        GROUP BY u.user_id, u.username
        HAVING COUNT(o.order_id) > 0
        ORDER BY total_spent DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    return [
        {
            "user_id": customer.user_id,
            "username": customer.username,
            "total_orders": customer.total_orders,
            "total_spent": float(customer.total_spent),
            "average_order_amount": float(customer.avg_order_amount),
            "last_order_date": customer.last_order_date
        }
        for customer in top_customers
    ]
