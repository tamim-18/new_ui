from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from ..database import get_db
from ..models.user import User
from ..models.branch import Branch
from ..models.order import Order, MenuOrder
from ..schemas.dashboard import (
    SystemOverviewResponse,
    TopPerformersResponse,
    TrendsResponse,
    SystemHealthResponse,
    DashboardMetricsResponse,
    QuickStatsResponse,
    ZoneAnalyticsResponse,
    RecommendationStatsResponse,
    SystemAlertsResponse
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/overview", response_model=SystemOverviewResponse)
def get_system_overview(db: Session = Depends(get_db)):
    """Get system overview with key metrics"""
    
    # Get basic counts
    total_users = db.query(User).count()
    total_branches = db.query(Branch).count()
    total_orders = db.query(Order).count()
    
    # Get revenue metrics
    total_revenue = db.query(func.sum(Order.order_total_amount)).scalar() or 0
    avg_order_value = db.query(func.avg(Order.order_total_amount)).scalar() or 0
    
    # Get today's metrics
    today = datetime.now().date()
    orders_today = db.query(Order).filter(
        func.date(Order.created_timestamp) == today
    ).count()
    
    revenue_today = db.query(func.sum(Order.order_total_amount)).filter(
        func.date(Order.created_timestamp) == today
    ).scalar() or 0
    
    active_users_today = db.query(func.count(func.distinct(Order.user_id))).filter(
        func.date(Order.created_timestamp) == today
    ).scalar() or 0
    
    return SystemOverviewResponse(
        total_users=total_users,
        total_branches=total_branches,
        total_orders=total_orders,
        total_revenue=float(total_revenue),
        average_order_value=float(avg_order_value),
        active_users_today=active_users_today,
        orders_today=orders_today,
        revenue_today=float(revenue_today),
        system_status="healthy",
        last_updated=datetime.now()
    )


@router.get("/quick-stats", response_model=QuickStatsResponse)
def get_quick_stats(db: Session = Depends(get_db)):
    """Get quick statistics for dashboard widgets"""
    
    # Get basic counts
    users_count = db.query(User).count()
    branches_count = db.query(Branch).count()
    orders_count = db.query(Order).count()
    
    # Get revenue metrics
    revenue_total = db.query(func.sum(Order.order_total_amount)).scalar() or 0
    avg_order_value = db.query(func.avg(Order.order_total_amount)).scalar() or 0
    
    # Get today's metrics
    today = datetime.now().date()
    orders_today = db.query(Order).filter(
        func.date(Order.created_timestamp) == today
    ).count()
    
    revenue_today = db.query(func.sum(Order.order_total_amount)).filter(
        func.date(Order.created_timestamp) == today
    ).scalar() or 0
    
    active_users_today = db.query(func.count(func.distinct(Order.user_id))).filter(
        func.date(Order.created_timestamp) == today
    ).scalar() or 0
    
    return QuickStatsResponse(
        users_count=users_count,
        branches_count=branches_count,
        orders_count=orders_count,
        revenue_total=float(revenue_total),
        orders_today=orders_today,
        revenue_today=float(revenue_today),
        avg_order_value=float(avg_order_value),
        active_users_today=active_users_today
    )


@router.get("/top-performers", response_model=TopPerformersResponse)
def get_top_performers(
    limit: int = Query(10, ge=1, le=50, description="Number of top performers"),
    db: Session = Depends(get_db)
):
    """Get top performers across different categories"""
    
    # Top customers by spending
    top_customers = db.execute(text("""
        SELECT 
            u.user_id,
            u.username,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent
        FROM users u
        LEFT JOIN orders o ON u.user_id = o.user_id
        GROUP BY u.user_id, u.username
        HAVING COUNT(o.order_id) > 0
        ORDER BY total_spent DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    top_customers_list = [
        {
            "user_id": customer.user_id,
            "username": customer.username,
            "order_count": customer.order_count,
            "total_spent": float(customer.total_spent)
        }
        for customer in top_customers
    ]
    
    # Top branches by revenue
    top_branches = db.execute(text("""
        SELECT 
            b.id as branch_id,
            b.title as branch_title,
            b.zone_id,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue
        FROM branch b
        LEFT JOIN orders o ON b.id = o.branch_id
        GROUP BY b.id, b.title, b.zone_id
        HAVING COUNT(o.order_id) > 0
        ORDER BY total_revenue DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    top_branches_list = [
        {
            "branch_id": branch.branch_id,
            "branch_title": branch.branch_title,
            "zone_id": branch.zone_id,
            "order_count": branch.order_count,
            "total_revenue": float(branch.total_revenue)
        }
        for branch in top_branches
    ]
    
    # Top menu items
    top_menu_items = db.execute(text("""
        SELECT 
            mo.menu_id,
            COUNT(mo.id) as order_count,
            COALESCE(SUM(mo.total_price), 0) as total_revenue
        FROM menu_orders mo
        GROUP BY mo.menu_id
        ORDER BY order_count DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    top_menu_items_list = [
        {
            "menu_id": menu.menu_id,
            "menu_title": f"Menu {menu.menu_id}",
            "order_count": menu.order_count,
            "total_revenue": float(menu.total_revenue)
        }
        for menu in top_menu_items
    ]
    
    # Top zones
    top_zones = db.execute(text("""
        SELECT 
            b.zone_id,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue
        FROM branch b
        LEFT JOIN orders o ON b.id = o.branch_id
        WHERE b.zone_id IS NOT NULL
        GROUP BY b.zone_id
        HAVING COUNT(o.order_id) > 0
        ORDER BY total_revenue DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    top_zones_list = [
        {
            "zone_id": zone.zone_id,
            "zone_name": f"Zone {zone.zone_id}",
            "order_count": zone.order_count,
            "total_revenue": float(zone.total_revenue)
        }
        for zone in top_zones
    ]
    
    return TopPerformersResponse(
        top_customers=top_customers_list,
        top_branches=top_branches_list,
        top_menu_items=top_menu_items_list,
        top_zones=top_zones_list
    )


@router.get("/trends", response_model=TrendsResponse)
def get_trends(
    days: int = Query(30, ge=1, le=365, description="Number of days for trends"),
    db: Session = Depends(get_db)
):
    """Get system trends over time"""
    
    # Daily orders trend
    daily_orders = db.execute(text("""
        SELECT 
            DATE(created_timestamp) as order_date,
            COUNT(*) as daily_orders
        FROM orders 
        WHERE created_timestamp >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(created_timestamp)
        ORDER BY order_date DESC
        LIMIT :days
    """), {"days": days}).fetchall()
    
    daily_orders_list = [
        {
            "date": str(order.order_date),
            "orders": order.daily_orders
        }
        for order in daily_orders
    ]
    
    # Daily revenue trend
    daily_revenue = db.execute(text("""
        SELECT 
            DATE(created_timestamp) as order_date,
            COALESCE(SUM(order_total_amount), 0) as daily_revenue
        FROM orders 
        WHERE created_timestamp >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(created_timestamp)
        ORDER BY order_date DESC
        LIMIT :days
    """), {"days": days}).fetchall()
    
    daily_revenue_list = [
        {
            "date": str(revenue.order_date),
            "revenue": float(revenue.daily_revenue)
        }
        for revenue in daily_revenue
    ]
    
    # Hourly orders trend (last 7 days)
    hourly_orders = db.execute(text("""
        SELECT 
            EXTRACT(HOUR FROM created_timestamp) as hour,
            COUNT(*) as hourly_orders
        FROM orders 
        WHERE created_timestamp >= NOW() - INTERVAL '7 days'
        GROUP BY EXTRACT(HOUR FROM created_timestamp)
        ORDER BY hour
    """)).fetchall()
    
    hourly_orders_list = [
        {
            "hour": int(hour.hour),
            "orders": hour.hourly_orders
        }
        for hour in hourly_orders
    ]
    
    # User growth trend
    user_growth = db.execute(text("""
        SELECT 
            DATE(created_timestamp) as user_date,
            COUNT(*) as new_users
        FROM users 
        WHERE created_timestamp >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(created_timestamp)
        ORDER BY user_date DESC
        LIMIT :days
    """), {"days": days}).fetchall()
    
    user_growth_list = [
        {
            "date": str(growth.user_date),
            "new_users": growth.new_users
        }
        for growth in user_growth
    ]
    
    # Branch performance trend
    branch_performance = db.execute(text("""
        SELECT 
            DATE(o.created_timestamp) as order_date,
            COUNT(DISTINCT o.branch_id) as active_branches,
            COUNT(o.order_id) as total_orders
        FROM orders o
        WHERE o.created_timestamp >= NOW() - INTERVAL ':days days'
        GROUP BY DATE(o.created_timestamp)
        ORDER BY order_date DESC
        LIMIT :days
    """), {"days": days}).fetchall()
    
    branch_performance_list = [
        {
            "date": str(perf.order_date),
            "active_branches": perf.active_branches,
            "total_orders": perf.total_orders
        }
        for perf in branch_performance
    ]
    
    return TrendsResponse(
        daily_orders=daily_orders_list,
        daily_revenue=daily_revenue_list,
        hourly_orders=hourly_orders_list,
        user_growth=user_growth_list,
        branch_performance=branch_performance_list
    )


@router.get("/system-health", response_model=SystemHealthResponse)
def get_system_health(db: Session = Depends(get_db)):
    """Get system health metrics"""
    
    # Test database connection
    try:
        db.execute(text("SELECT 1"))
        database_status = "healthy"
    except:
        database_status = "unhealthy"
    
    # Test API response time (simplified)
    start_time = datetime.now()
    db.query(User).count()
    response_time_ms = (datetime.now() - start_time).total_seconds() * 1000
    
    return SystemHealthResponse(
        database_status=database_status,
        api_status="healthy",
        response_time_ms=response_time_ms,
        error_rate=0.0,
        active_connections=1,
        memory_usage=0.0,
        cpu_usage=0.0,
        last_check=datetime.now()
    )


@router.get("/zones", response_model=List[ZoneAnalyticsResponse])
def get_zone_analytics(db: Session = Depends(get_db)):
    """Get analytics for all zones"""
    
    zones = db.execute(text("""
        SELECT 
            b.zone_id,
            COUNT(DISTINCT b.id) as branches_count,
            COUNT(o.order_id) as orders_count,
            COALESCE(SUM(o.order_total_amount), 0) as revenue,
            COALESCE(AVG(o.order_total_amount), 0) as avg_order_value
        FROM branch b
        LEFT JOIN orders o ON b.id = o.branch_id
        WHERE b.zone_id IS NOT NULL
        GROUP BY b.zone_id
        ORDER BY revenue DESC
    """)).fetchall()
    
    zone_analytics = []
    for zone in zones:
        # Get top branches for this zone
        top_branches = db.execute(text("""
            SELECT 
                b.id as branch_id,
                b.title as branch_title,
                COUNT(o.order_id) as order_count,
                COALESCE(SUM(o.order_total_amount), 0) as total_revenue
            FROM branch b
            LEFT JOIN orders o ON b.id = o.branch_id
            WHERE b.zone_id = :zone_id
            GROUP BY b.id, b.title
            ORDER BY total_revenue DESC
            LIMIT 5
        """), {"zone_id": zone.zone_id}).fetchall()
        
        top_branches_list = [
            {
                "branch_id": branch.branch_id,
                "branch_title": branch.branch_title,
                "order_count": branch.order_count,
                "total_revenue": float(branch.total_revenue)
            }
            for branch in top_branches
        ]
        
        # Calculate performance score (simplified)
        performance_score = min(100.0, (zone.orders_count / max(1, zone.branches_count)) * 10)
        
        zone_analytics.append(ZoneAnalyticsResponse(
            zone_id=zone.zone_id,
            zone_name=f"Zone {zone.zone_id}",
            branches_count=zone.branches_count,
            orders_count=zone.orders_count,
            revenue=float(zone.revenue),
            avg_order_value=float(zone.avg_order_value),
            top_branches=top_branches_list,
            performance_score=performance_score
        ))
    
    return zone_analytics


@router.get("/recommendations", response_model=RecommendationStatsResponse)
def get_recommendation_stats(db: Session = Depends(get_db)):
    """Get recommendation system statistics"""
    
    try:
        # Get total recommendations using ORM
        from ..models.recommendation import UserRecommendation
        total_recommendations = db.query(UserRecommendation).count()
        
        # Get active recommendations (simplified)
        active_recommendations = db.query(UserRecommendation).count()  # Simplified
        
        # Get top recommended items (simplified)
        top_recommended_items = []
        
        return RecommendationStatsResponse(
            total_recommendations=total_recommendations,
            active_recommendations=active_recommendations,
            recommendation_accuracy=0.0,  # Placeholder
            top_recommended_items=top_recommended_items,
            user_engagement_rate=0.0,  # Placeholder
            conversion_rate=0.0  # Placeholder
        )
    except Exception as e:
        return RecommendationStatsResponse(
            total_recommendations=0,
            active_recommendations=0,
            recommendation_accuracy=0.0,
            top_recommended_items=[],
            user_engagement_rate=0.0,
            conversion_rate=0.0
        )


@router.get("/alerts", response_model=SystemAlertsResponse)
def get_system_alerts(db: Session = Depends(get_db)):
    """Get system alerts and warnings"""
    
    alerts = []
    warnings = []
    critical_issues = []
    
    # Check for low revenue today
    today = datetime.now().date()
    revenue_today = db.query(func.sum(Order.order_total_amount)).filter(
        func.date(Order.created_timestamp) == today
    ).scalar() or 0
    
    if revenue_today < 1000:  # Threshold
        warnings.append({
            "type": "low_revenue",
            "message": f"Today's revenue is low: ${revenue_today:.2f}",
            "severity": "warning",
            "timestamp": datetime.now()
        })
    
    # Check for database connection
    try:
        db.execute(text("SELECT 1"))
    except:
        critical_issues.append({
            "type": "database_connection",
            "message": "Database connection failed",
            "severity": "critical",
            "timestamp": datetime.now()
        })
    
    return SystemAlertsResponse(
        alerts=alerts,
        warnings=warnings,
        critical_issues=critical_issues,
        last_alert_check=datetime.now()
    )


@router.get("/metrics", response_model=DashboardMetricsResponse)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """Get comprehensive dashboard metrics"""
    
    try:
        overview = get_system_overview(db)
        top_performers = get_top_performers(db)
        trends = get_trends(db)
        system_health = get_system_health(db)
        
        return DashboardMetricsResponse(
            overview=overview,
            top_performers=top_performers,
            trends=trends,
            system_health=system_health
        )
    except Exception as e:
        # Return basic metrics if there's an error
        return DashboardMetricsResponse(
            overview=SystemOverviewResponse(
                total_users=0,
                total_branches=0,
                total_orders=0,
                total_revenue=0.0,
                average_order_value=0.0,
                active_users_today=0,
                orders_today=0,
                revenue_today=0.0,
                system_status="error",
                last_updated=datetime.now()
            ),
            top_performers=TopPerformersResponse(
                top_customers=[],
                top_branches=[],
                top_menu_items=[],
                top_zones=[]
            ),
            trends=TrendsResponse(
                daily_orders=[],
                daily_revenue=[],
                hourly_orders=[],
                user_growth=[],
                branch_performance=[]
            ),
            system_health=SystemHealthResponse(
                database_status="error",
                api_status="error",
                response_time_ms=0.0,
                error_rate=100.0,
                active_connections=0,
                memory_usage=0.0,
                cpu_usage=0.0,
                last_check=datetime.now()
            )
        )
