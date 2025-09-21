from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc
from typing import List, Optional
from ..database import get_db
from ..models.branch import Branch, BranchProfile, Menu
from ..models.order import Order
from ..models.user import User
from ..schemas.branch import (
    BranchResponse,
    BranchProfileResponse,
    BranchStatsResponse,
    BranchMenuResponse,
    BranchOrderResponse,
    BranchAnalyticsResponse
)

router = APIRouter(prefix="/api/branches", tags=["branches"])


@router.get("/", response_model=List[BranchResponse])
def get_branches(
    skip: int = Query(0, ge=0, description="Number of branches to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of branches to return"),
    zone_id: Optional[int] = Query(None, description="Filter by zone ID"),
    db: Session = Depends(get_db)
):
    """Get list of branches with optional filtering"""
    query = db.query(Branch)
    if zone_id is not None:
        query = query.filter(Branch.zone_id == zone_id)
    
    branches = query.offset(skip).limit(limit).all()
    return branches


@router.get("/{branch_id}", response_model=BranchResponse)
def get_branch(branch_id: int, db: Session = Depends(get_db)):
    """Get a specific branch by ID"""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    return branch


@router.get("/{branch_id}/profile", response_model=BranchProfileResponse)
def get_branch_profile(branch_id: int, db: Session = Depends(get_db)):
    """Get branch profile with analytics data"""
    profile = db.query(BranchProfile).filter(BranchProfile.branch_id == branch_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Branch profile not found")
    return profile


@router.get("/{branch_id}/stats", response_model=BranchStatsResponse)
def get_branch_stats(branch_id: int, db: Session = Depends(get_db)):
    """Get comprehensive branch statistics"""
    # Get branch basic info
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    # Get order statistics
    order_stats = db.execute(text("""
        SELECT 
            COUNT(*) as total_orders,
            COUNT(DISTINCT user_id) as unique_customers,
            COALESCE(SUM(order_total_amount), 0) as total_revenue,
            COALESCE(AVG(order_total_amount), 0) as avg_order_value,
            MAX(created_timestamp) as last_order_date
        FROM orders 
        WHERE branch_id = :branch_id
    """), {"branch_id": branch_id}).fetchone()
    
    # Get top customers
    top_customers = []
    try:
        customer_result = db.execute(text("""
            SELECT 
                u.user_id,
                u.username,
                COUNT(o.order_id) as order_count,
                COALESCE(SUM(o.order_total_amount), 0) as total_spent
            FROM orders o
            JOIN users u ON o.user_id = u.user_id
            WHERE o.branch_id = :branch_id
            GROUP BY u.user_id, u.username
            ORDER BY total_spent DESC
            LIMIT 5
        """), {"branch_id": branch_id}).fetchall()
        top_customers = [
            {
                "user_id": customer.user_id,
                "username": customer.username,
                "order_count": customer.order_count,
                "total_spent": float(customer.total_spent)
            }
            for customer in customer_result
        ]
    except:
        top_customers = []
    
    # Get popular menu items
    popular_menus = []
    try:
        menu_result = db.execute(text("""
            SELECT 
                m.id,
                m.title,
                COUNT(mo.id) as order_count,
                COALESCE(SUM(mo.total_price), 0) as total_revenue
            FROM menu_orders mo
            JOIN menus m ON mo.menu_id = m.id
            WHERE mo.branch_id = :branch_id
            GROUP BY m.id, m.title
            ORDER BY order_count DESC
            LIMIT 10
        """), {"branch_id": branch_id}).fetchall()
        popular_menus = [
            {
                "menu_id": menu.id,
                "title": menu.title,
                "order_count": menu.order_count,
                "total_revenue": float(menu.total_revenue)
            }
            for menu in menu_result
        ]
    except:
        popular_menus = []
    
    # Calculate order frequency
    order_frequency = None
    if order_stats and order_stats.total_orders > 1:
        try:
            first_order = db.execute(text("""
                SELECT MIN(created_timestamp) FROM orders WHERE branch_id = :branch_id
            """), {"branch_id": branch_id}).scalar()
            if first_order and order_stats.last_order_date:
                days_diff = (order_stats.last_order_date - first_order).days
                order_frequency = days_diff / order_stats.total_orders if order_stats.total_orders > 0 else None
        except:
            order_frequency = None
    
    # Get order trends (last 30 days)
    order_trends = {}
    try:
        trend_result = db.execute(text("""
            SELECT 
                DATE(created_timestamp) as order_date,
                COUNT(*) as daily_orders,
                COALESCE(SUM(order_total_amount), 0) as daily_revenue
            FROM orders 
            WHERE branch_id = :branch_id 
            AND created_timestamp >= NOW() - INTERVAL '30 days'
            GROUP BY DATE(created_timestamp)
            ORDER BY order_date DESC
            LIMIT 30
        """), {"branch_id": branch_id}).fetchall()
        order_trends = {
            "daily_orders": [{"date": str(trend.order_date), "count": trend.daily_orders} for trend in trend_result],
            "daily_revenue": [{"date": str(trend.order_date), "amount": float(trend.daily_revenue)} for trend in trend_result]
        }
    except:
        order_trends = {"daily_orders": [], "daily_revenue": []}
    
    return BranchStatsResponse(
        branch_id=branch.id,
        title=branch.title,
        zone_id=branch.zone_id,
        total_orders=order_stats.total_orders if order_stats else 0,
        unique_customers=order_stats.unique_customers if order_stats else 0,
        total_revenue=float(order_stats.total_revenue) if order_stats else 0.0,
        average_order_value=float(order_stats.avg_order_value) if order_stats else 0.0,
        rating=branch.rating,
        rating_count=branch.rating_count,
        last_order_date=order_stats.last_order_date if order_stats else None,
        order_frequency_days=order_frequency,
        top_customers=top_customers,
        popular_menu_items=popular_menus,
        order_trends=order_trends
    )


@router.get("/{branch_id}/menus", response_model=List[BranchMenuResponse])
def get_branch_menus(
    branch_id: int,
    skip: int = Query(0, ge=0, description="Number of menus to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of menus to return"),
    db: Session = Depends(get_db)
):
    """Get branch's menu items"""
    menus = db.query(Menu).filter(
        Menu.branch_id == branch_id
    ).offset(skip).limit(limit).all()
    return menus


@router.get("/{branch_id}/orders", response_model=List[BranchOrderResponse])
def get_branch_orders(
    branch_id: int,
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(50, ge=1, le=500, description="Number of orders to return"),
    db: Session = Depends(get_db)
):
    """Get branch's order history"""
    orders = db.execute(text("""
        SELECT 
            o.order_id,
            o.user_id,
            u.username,
            o.order_total_amount,
            o.order_status,
            o.payment_status,
            o.created_timestamp
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        WHERE o.branch_id = :branch_id
        ORDER BY o.created_timestamp DESC
        OFFSET :skip LIMIT :limit
    """), {"branch_id": branch_id, "skip": skip, "limit": limit}).fetchall()
    
    return [
        BranchOrderResponse(
            order_id=order.order_id,
            user_id=order.user_id,
            username=order.username,
            order_total_amount=order.order_total_amount,
            order_status=order.order_status,
            payment_status=order.payment_status,
            created_timestamp=order.created_timestamp
        )
        for order in orders
    ]


@router.get("/{branch_id}/analytics", response_model=BranchAnalyticsResponse)
def get_branch_analytics(branch_id: int, db: Session = Depends(get_db)):
    """Get comprehensive branch analytics"""
    # Get branch
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")
    
    # Get profile
    profile = db.query(BranchProfile).filter(BranchProfile.branch_id == branch_id).first()
    
    # Get stats
    stats = get_branch_stats(branch_id, db)
    
    # Get recent orders
    recent_orders = get_branch_orders(branch_id, skip=0, limit=10, db=db)
    
    # Get popular menus
    popular_menus = get_branch_menus(branch_id, skip=0, limit=10, db=db)
    
    return BranchAnalyticsResponse(
        branch=branch,
        profile=profile,
        stats=stats,
        recent_orders=recent_orders,
        popular_menus=popular_menus
    )


@router.get("/top/performers")
def get_top_performing_branches(
    limit: int = Query(10, ge=1, le=100, description="Number of top branches to return"),
    metric: str = Query("revenue", description="Metric to rank by: revenue, orders, customers"),
    db: Session = Depends(get_db)
):
    """Get top performing branches by various metrics"""
    
    if metric == "revenue":
        order_by = "total_revenue DESC"
    elif metric == "orders":
        order_by = "total_orders DESC"
    elif metric == "customers":
        order_by = "unique_customers DESC"
    else:
        order_by = "total_revenue DESC"
    
    top_branches = db.execute(text(f"""
        SELECT 
            b.id,
            b.title,
            b.zone_id,
            b.rating,
            b.rating_count,
            COUNT(o.order_id) as total_orders,
            COUNT(DISTINCT o.user_id) as unique_customers,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue,
            COALESCE(AVG(o.order_total_amount), 0) as avg_order_value,
            MAX(o.created_timestamp) as last_order_date
        FROM branch b
        LEFT JOIN orders o ON b.id = o.branch_id
        GROUP BY b.id, b.title, b.zone_id, b.rating, b.rating_count
        HAVING COUNT(o.order_id) > 0
        ORDER BY {order_by}
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    return [
        {
            "branch_id": branch.id,
            "title": branch.title,
            "zone_id": branch.zone_id,
            "rating": branch.rating,
            "rating_count": branch.rating_count,
            "total_orders": branch.total_orders,
            "unique_customers": branch.unique_customers,
            "total_revenue": float(branch.total_revenue),
            "average_order_value": float(branch.avg_order_value),
            "last_order_date": branch.last_order_date
        }
        for branch in top_branches
    ]


@router.get("/zones/{zone_id}/branches")
def get_branches_by_zone(
    zone_id: int,
    limit: int = Query(50, ge=1, le=200, description="Number of branches to return"),
    db: Session = Depends(get_db)
):
    """Get all branches in a specific zone with performance metrics"""
    branches = db.execute(text("""
        SELECT 
            b.id,
            b.title,
            b.zone_id,
            b.rating,
            b.rating_count,
            COUNT(o.order_id) as total_orders,
            COUNT(DISTINCT o.user_id) as unique_customers,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue,
            COALESCE(AVG(o.order_total_amount), 0) as avg_order_value
        FROM branch b
        LEFT JOIN orders o ON b.id = o.branch_id
        WHERE b.zone_id = :zone_id
        GROUP BY b.id, b.title, b.zone_id, b.rating, b.rating_count
        ORDER BY total_revenue DESC
        LIMIT :limit
    """), {"zone_id": zone_id, "limit": limit}).fetchall()
    
    return [
        {
            "branch_id": branch.id,
            "title": branch.title,
            "zone_id": branch.zone_id,
            "rating": branch.rating,
            "rating_count": branch.rating_count,
            "total_orders": branch.total_orders,
            "unique_customers": branch.unique_customers,
            "total_revenue": float(branch.total_revenue),
            "average_order_value": float(branch.avg_order_value)
        }
        for branch in branches
    ]
