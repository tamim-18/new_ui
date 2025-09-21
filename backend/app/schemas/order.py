from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class OrderBase(BaseModel):
    user_id: int
    branch_id: int
    order_total_amount: Optional[float]
    order_status: Optional[str]
    payment_status: Optional[str]


class OrderResponse(OrderBase):
    order_id: str
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class OrderWithDetailsResponse(OrderResponse):
    username: Optional[str]
    branch_title: Optional[str]
    zone_id: Optional[int]
    menu_items: List[Dict[str, Any]]


class MenuOrderResponse(BaseModel):
    id: int
    order_id: str
    user_id: int
    branch_id: int
    menu_id: int
    category_id: Optional[int]
    count: int
    total_price: Optional[float]
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class OrderStatsResponse(BaseModel):
    total_orders: int
    total_revenue: float
    average_order_value: float
    unique_customers: int
    unique_branches: int
    orders_by_status: Dict[str, int]
    orders_by_payment_status: Dict[str, int]
    daily_order_trends: List[Dict[str, Any]]
    hourly_order_trends: List[Dict[str, Any]]
    top_branches_by_orders: List[Dict[str, Any]]
    top_customers_by_spending: List[Dict[str, Any]]


class OrderAnalyticsResponse(BaseModel):
    summary: OrderStatsResponse
    recent_orders: List[OrderWithDetailsResponse]
    popular_menu_items: List[Dict[str, Any]]
    order_trends: Dict[str, Any]


class OrderFilterRequest(BaseModel):
    user_id: Optional[int] = None
    branch_id: Optional[int] = None
    zone_id: Optional[int] = None
    order_status: Optional[str] = None
    payment_status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None


class OrderSearchResponse(BaseModel):
    orders: List[OrderWithDetailsResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool
