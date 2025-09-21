from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from ..database import get_db
from ..models.order import Order, MenuOrder
from ..models.user import User
from ..models.branch import Branch, Menu
from ..schemas.order import (
    OrderResponse,
    OrderWithDetailsResponse,
    MenuOrderResponse,
    OrderStatsResponse,
    OrderAnalyticsResponse,
    OrderSearchResponse
)

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("/", response_model=List[OrderResponse])
def get_orders(
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of orders to return"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    branch_id: Optional[int] = Query(None, description="Filter by branch ID"),
    order_status: Optional[str] = Query(None, description="Filter by order status"),
    payment_status: Optional[str] = Query(None, description="Filter by payment status"),
    db: Session = Depends(get_db)
):
    """Get list of orders with optional filtering"""
    query = db.query(Order)
    
    if user_id is not None:
        query = query.filter(Order.user_id == user_id)
    if branch_id is not None:
        query = query.filter(Order.branch_id == branch_id)
    if order_status is not None:
        query = query.filter(Order.order_status == order_status)
    if payment_status is not None:
        query = query.filter(Order.payment_status == payment_status)
    
    orders = query.order_by(desc(Order.created_timestamp)).offset(skip).limit(limit).all()
    return orders


@router.get("/recent")
def get_recent_orders(
    limit: int = Query(20, ge=1, le=100, description="Number of recent orders"),
    db: Session = Depends(get_db)
):
    """Get recent orders with basic details"""
    orders = db.query(Order).order_by(desc(Order.created_timestamp)).limit(limit).all()
    
    return [
        {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "branch_id": order.branch_id,
            "order_total_amount": order.order_total_amount,
            "order_status": order.order_status,
            "payment_status": order.payment_status,
            "created_timestamp": order.created_timestamp,
            "updated_timestamp": order.updated_timestamp
        }
        for order in orders
    ]


@router.get("/search", response_model=OrderSearchResponse)
def search_orders(
    q: Optional[str] = Query(None, description="Search query"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    branch_id: Optional[int] = Query(None, description="Filter by branch ID"),
    zone_id: Optional[int] = Query(None, description="Filter by zone ID"),
    order_status: Optional[str] = Query(None, description="Filter by order status"),
    payment_status: Optional[str] = Query(None, description="Filter by payment status"),
    min_amount: Optional[float] = Query(None, description="Minimum order amount"),
    max_amount: Optional[float] = Query(None, description="Maximum order amount"),
    start_date: Optional[datetime] = Query(None, description="Start date"),
    end_date: Optional[datetime] = Query(None, description="End date"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    db: Session = Depends(get_db)
):
    """Search and filter orders with pagination"""
    
    # Build query
    query = """
        SELECT 
            o.order_id,
            o.user_id,
            o.branch_id,
            o.order_total_amount,
            o.order_status,
            o.payment_status,
            o.created_timestamp,
            o.updated_timestamp,
            u.username,
            b.title as branch_title,
            b.zone_id
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.user_id
        LEFT JOIN branch b ON o.branch_id = b.id
        WHERE 1=1
    """
    
    params = {}
    
    if user_id is not None:
        query += " AND o.user_id = :user_id"
        params["user_id"] = user_id
    
    if branch_id is not None:
        query += " AND o.branch_id = :branch_id"
        params["branch_id"] = branch_id
    
    if zone_id is not None:
        query += " AND b.zone_id = :zone_id"
        params["zone_id"] = zone_id
    
    if order_status is not None:
        query += " AND o.order_status = :order_status"
        params["order_status"] = order_status
    
    if payment_status is not None:
        query += " AND o.payment_status = :payment_status"
        params["payment_status"] = payment_status
    
    if min_amount is not None:
        query += " AND o.order_total_amount >= :min_amount"
        params["min_amount"] = min_amount
    
    if max_amount is not None:
        query += " AND o.order_total_amount <= :max_amount"
        params["max_amount"] = max_amount
    
    if start_date is not None:
        query += " AND o.created_timestamp >= :start_date"
        params["start_date"] = start_date
    
    if end_date is not None:
        query += " AND o.created_timestamp <= :end_date"
        params["end_date"] = end_date
    
    if q is not None:
        query += " AND (u.username ILIKE :search OR o.order_id ILIKE :search OR b.title ILIKE :search)"
        params["search"] = f"%{q}%"
    
    # Get total count
    count_query = f"SELECT COUNT(*) FROM ({query}) as count_query"
    total_count = db.execute(text(count_query), params).scalar()
    
    # Add pagination
    offset = (page - 1) * page_size
    query += " ORDER BY o.created_timestamp DESC LIMIT :limit OFFSET :offset"
    params["limit"] = page_size
    params["offset"] = offset
    
    # Execute query
    orders = db.execute(text(query), params).fetchall()
    
    # Convert to response format
    orders_list = [
        OrderWithDetailsResponse(
            order_id=order.order_id,
            user_id=order.user_id,
            branch_id=order.branch_id,
            order_total_amount=order.order_total_amount,
            order_status=order.order_status,
            payment_status=order.payment_status,
            created_timestamp=order.created_timestamp,
            updated_timestamp=order.updated_timestamp,
            username=order.username,
            branch_title=order.branch_title,
            zone_id=order.zone_id,
            menu_items=[]  # Will be populated if needed
        )
        for order in orders
    ]
    
    return OrderSearchResponse(
        orders=orders_list,
        total_count=total_count,
        page=page,
        page_size=page_size,
        has_next=(offset + page_size) < total_count,
        has_previous=page > 1
    )


@router.get("/analytics")
def get_order_analytics(db: Session = Depends(get_db)):
    """Get comprehensive order analytics"""
    
    try:
        # Get basic stats using ORM
        total_orders = db.query(Order).count()
        total_revenue = db.query(func.sum(Order.order_total_amount)).scalar() or 0
        avg_order_value = db.query(func.avg(Order.order_total_amount)).scalar() or 0
        
        return {
            "summary": {
                "total_orders": total_orders,
                "total_revenue": float(total_revenue),
                "average_order_value": float(avg_order_value),
                "unique_customers": 0,
                "unique_branches": 0
            },
            "recent_orders": [],
            "popular_menu_items": [],
            "order_trends": {
                "daily_trends": [],
                "hourly_trends": [],
                "status_distribution": {},
                "payment_distribution": {}
            }
        }
    except Exception as e:
        return {
            "summary": {
                "total_orders": 0,
                "total_revenue": 0.0,
                "average_order_value": 0.0,
                "unique_customers": 0,
                "unique_branches": 0
            },
            "recent_orders": [],
            "popular_menu_items": [],
            "order_trends": {
                "daily_trends": [],
                "hourly_trends": [],
                "status_distribution": {},
                "payment_distribution": {}
            },
            "error": str(e)
        }


def get_order_details(order_id: str, db: Session):
    """Helper function to get order details"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Get user info
    user = db.query(User).filter(User.user_id == order.user_id).first()
    username = user.username if user else None
    
    # Get branch info
    branch = db.query(Branch).filter(Branch.id == order.branch_id).first()
    branch_title = branch.title if branch else None
    zone_id = branch.zone_id if branch else None
    
    # Get menu items
    menu_items = db.execute(text("""
        SELECT 
            mo.id,
            mo.menu_id,
            mo.count,
            mo.total_price,
            mo.category_id,
            m.title as menu_title,
            m.unit_price
        FROM menu_orders mo
        LEFT JOIN menus m ON mo.menu_id = m.id
        WHERE mo.order_id = :order_id
    """), {"order_id": order_id}).fetchall()
    
    menu_items_list = [
        {
            "id": item.id,
            "menu_id": item.menu_id,
            "menu_title": item.menu_title,
            "category_id": item.category_id,
            "count": item.count,
            "unit_price": float(item.unit_price) if item.unit_price else None,
            "total_price": float(item.total_price) if item.total_price else None
        }
        for item in menu_items
    ]
    
    return OrderWithDetailsResponse(
        order_id=order.order_id,
        user_id=order.user_id,
        branch_id=order.branch_id,
        order_total_amount=order.order_total_amount,
        order_status=order.order_status,
        payment_status=order.payment_status,
        created_timestamp=order.created_timestamp,
        updated_timestamp=order.updated_timestamp,
        username=username,
        branch_title=branch_title,
        zone_id=zone_id,
        menu_items=menu_items_list
    )


@router.get("/{order_id}", response_model=OrderWithDetailsResponse)
def get_order(order_id: str, db: Session = Depends(get_db)):
    """Get a specific order by ID with full details"""
    return get_order_details(order_id, db)


@router.get("/{order_id}/items", response_model=List[MenuOrderResponse])
def get_order_items(order_id: str, db: Session = Depends(get_db)):
    """Get menu items for a specific order"""
    items = db.query(MenuOrder).filter(MenuOrder.order_id == order_id).all()
    return items


@router.get("/stats/summary", response_model=OrderStatsResponse)
def get_order_stats(
    start_date: Optional[datetime] = Query(None, description="Start date for stats"),
    end_date: Optional[datetime] = Query(None, description="End date for stats"),
    db: Session = Depends(get_db)
):
    """Get comprehensive order statistics"""
    
    # Build date filter
    date_filter = ""
    params = {}
    if start_date:
        date_filter += " AND created_timestamp >= :start_date"
        params["start_date"] = start_date
    if end_date:
        date_filter += " AND created_timestamp <= :end_date"
        params["end_date"] = end_date
    
    # Get basic stats
    stats = db.execute(text(f"""
        SELECT 
            COUNT(*) as total_orders,
            COUNT(DISTINCT user_id) as unique_customers,
            COUNT(DISTINCT branch_id) as unique_branches,
            COALESCE(SUM(order_total_amount), 0) as total_revenue,
            COALESCE(AVG(order_total_amount), 0) as avg_order_value
        FROM orders 
        WHERE 1=1 {date_filter}
    """), params).fetchone()
    
    # Get orders by status
    status_stats = db.execute(text(f"""
        SELECT 
            COALESCE(order_status, 'unknown') as status,
            COUNT(*) as count
        FROM orders 
        WHERE 1=1 {date_filter}
        GROUP BY order_status
    """), params).fetchall()
    
    orders_by_status = {stat.status: stat.count for stat in status_stats}
    
    # Get orders by payment status
    payment_stats = db.execute(text(f"""
        SELECT 
            COALESCE(payment_status, 'unknown') as status,
            COUNT(*) as count
        FROM orders 
        WHERE 1=1 {date_filter}
        GROUP BY payment_status
    """), params).fetchall()
    
    orders_by_payment_status = {stat.status: stat.count for stat in payment_stats}
    
    # Get daily order trends (last 30 days)
    daily_trends = db.execute(text(f"""
        SELECT 
            DATE(created_timestamp) as order_date,
            COUNT(*) as daily_orders,
            COALESCE(SUM(order_total_amount), 0) as daily_revenue
        FROM orders 
        WHERE created_timestamp >= NOW() - INTERVAL '30 days' {date_filter.replace('created_timestamp', 'created_timestamp')}
        GROUP BY DATE(created_timestamp)
        ORDER BY order_date DESC
        LIMIT 30
    """), params).fetchall()
    
    daily_order_trends = [
        {
            "date": str(trend.order_date),
            "orders": trend.daily_orders,
            "revenue": float(trend.daily_revenue)
        }
        for trend in daily_trends
    ]
    
    # Get hourly order trends
    hourly_trends = db.execute(text(f"""
        SELECT 
            EXTRACT(HOUR FROM created_timestamp) as hour,
            COUNT(*) as hourly_orders,
            COALESCE(SUM(order_total_amount), 0) as hourly_revenue
        FROM orders 
        WHERE created_timestamp >= NOW() - INTERVAL '7 days' {date_filter.replace('created_timestamp', 'created_timestamp')}
        GROUP BY EXTRACT(HOUR FROM created_timestamp)
        ORDER BY hour
    """), params).fetchall()
    
    hourly_order_trends = [
        {
            "hour": int(trend.hour),
            "orders": trend.hourly_orders,
            "revenue": float(trend.hourly_revenue)
        }
        for trend in hourly_trends
    ]
    
    # Get top branches by orders
    top_branches = db.execute(text(f"""
        SELECT 
            b.id as branch_id,
            b.title as branch_title,
            b.zone_id,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_revenue
        FROM orders o
        LEFT JOIN branch b ON o.branch_id = b.id
        WHERE 1=1 {date_filter}
        GROUP BY b.id, b.title, b.zone_id
        ORDER BY order_count DESC
        LIMIT 10
    """), params).fetchall()
    
    top_branches_by_orders = [
        {
            "branch_id": branch.branch_id,
            "branch_title": branch.branch_title,
            "zone_id": branch.zone_id,
            "order_count": branch.order_count,
            "total_revenue": float(branch.total_revenue)
        }
        for branch in top_branches
    ]
    
    # Get top customers by spending
    top_customers = db.execute(text(f"""
        SELECT 
            u.user_id,
            u.username,
            COUNT(o.order_id) as order_count,
            COALESCE(SUM(o.order_total_amount), 0) as total_spent
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.user_id
        WHERE 1=1 {date_filter}
        GROUP BY u.user_id, u.username
        ORDER BY total_spent DESC
        LIMIT 10
    """), params).fetchall()
    
    top_customers_by_spending = [
        {
            "user_id": customer.user_id,
            "username": customer.username,
            "order_count": customer.order_count,
            "total_spent": float(customer.total_spent)
        }
        for customer in top_customers
    ]
    
    return OrderStatsResponse(
        total_orders=stats.total_orders if stats else 0,
        total_revenue=float(stats.total_revenue) if stats else 0.0,
        average_order_value=float(stats.avg_order_value) if stats else 0.0,
        unique_customers=stats.unique_customers if stats else 0,
        unique_branches=stats.unique_branches if stats else 0,
        orders_by_status=orders_by_status,
        orders_by_payment_status=orders_by_payment_status,
        daily_order_trends=daily_order_trends,
        hourly_order_trends=hourly_order_trends,
        top_branches_by_orders=top_branches_by_orders,
        top_customers_by_spending=top_customers_by_spending
    )
