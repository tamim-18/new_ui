from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    user_id: int
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    user_id: int
    total_orders: int
    average_order_price: float
    unique_items_ordered_count: int
    most_ordered_categories: Any
    preferred_branches: Any
    preferred_menu_items: Any
    most_ordered_cuisines: Any
    top_zones: Any
    most_frequent_location: Any
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserStatsResponse(BaseModel):
    user_id: int
    username: str
    total_orders: int
    average_order_price: float
    unique_items_ordered_count: int
    total_spent: float
    favorite_cuisines: List[str]
    favorite_branches: List[str]
    preferred_categories: List[Dict[str, Any]]
    preferred_menu_items: List[Dict[str, Any]]
    top_zones: List[Dict[str, Any]]
    most_frequent_location: Dict[str, Any]
    last_order_date: Optional[datetime]
    order_frequency_days: Optional[float]


class UserRecommendationResponse(BaseModel):
    id: int
    user_id: int
    zone_id: int
    branch_id: int
    view_count: Optional[int]
    score: Optional[float]
    created_timestamp: datetime
    updated_timestamp: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserOrderHistoryResponse(BaseModel):
    order_id: str
    branch_title: Optional[str]
    order_total_amount: Optional[float]
    order_status: Optional[str]
    payment_status: Optional[str]
    created_timestamp: datetime
    
    class Config:
        from_attributes = True


class UserAnalyticsResponse(BaseModel):
    user: UserResponse
    profile: Optional[UserProfileResponse]
    stats: UserStatsResponse
    recent_orders: List[UserOrderHistoryResponse]
    recommendations: List[UserRecommendationResponse]
