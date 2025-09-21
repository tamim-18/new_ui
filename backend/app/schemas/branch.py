from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class BranchBase(BaseModel):
    title: Optional[str]
    zone_id: int
    primary_cusine_id: Optional[int]
    lat: Optional[float]
    long: Optional[float]
    rating: Optional[float]
    rating_count: int


class BranchResponse(BranchBase):
    id: int
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class BranchProfileResponse(BaseModel):
    branch_id: int
    total_orders: int
    unique_customers_count: int
    average_order_price: float
    days_since_last_order: Optional[int]
    order_frequency: Optional[float]
    preferred_order_hour: Optional[int]
    preferred_order_day: Optional[int]
    top_categories: Any
    top_cuisines: Any
    top_menus: Any
    branch_location_hash: Optional[str]
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class BranchStatsResponse(BaseModel):
    branch_id: int
    title: Optional[str]
    zone_id: int
    total_orders: int
    unique_customers: int
    total_revenue: float
    average_order_value: float
    rating: Optional[float]
    rating_count: int
    last_order_date: Optional[datetime]
    order_frequency_days: Optional[float]
    top_customers: List[Dict[str, Any]]
    popular_menu_items: List[Dict[str, Any]]
    order_trends: Dict[str, Any]


class BranchMenuResponse(BaseModel):
    id: int
    title: str
    branch_id: int
    category_id: Optional[int]
    category_name: Optional[str]
    unit_price: Optional[float]
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class BranchOrderResponse(BaseModel):
    order_id: str
    user_id: int
    username: str
    order_total_amount: Optional[float]
    order_status: Optional[str]
    payment_status: Optional[str]
    created_timestamp: datetime
    
    class Config:
        from_attributes = True


class BranchAnalyticsResponse(BaseModel):
    branch: BranchResponse
    profile: Optional[BranchProfileResponse]
    stats: BranchStatsResponse
    recent_orders: List[BranchOrderResponse]
    popular_menus: List[BranchMenuResponse]
