from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class SystemOverviewResponse(BaseModel):
    total_users: int
    total_branches: int
    total_orders: int
    total_revenue: float
    average_order_value: float
    active_users_today: int
    orders_today: int
    revenue_today: float
    system_status: str
    last_updated: datetime


class TopPerformersResponse(BaseModel):
    top_customers: List[Dict[str, Any]]
    top_branches: List[Dict[str, Any]]
    top_menu_items: List[Dict[str, Any]]
    top_zones: List[Dict[str, Any]]


class TrendsResponse(BaseModel):
    daily_orders: List[Dict[str, Any]]
    daily_revenue: List[Dict[str, Any]]
    hourly_orders: List[Dict[str, Any]]
    user_growth: List[Dict[str, Any]]
    branch_performance: List[Dict[str, Any]]


class SystemHealthResponse(BaseModel):
    database_status: str
    api_status: str
    response_time_ms: float
    error_rate: float
    active_connections: int
    memory_usage: float
    cpu_usage: float
    last_check: datetime


class DashboardMetricsResponse(BaseModel):
    overview: SystemOverviewResponse
    top_performers: TopPerformersResponse
    trends: TrendsResponse
    system_health: SystemHealthResponse


class QuickStatsResponse(BaseModel):
    users_count: int
    branches_count: int
    orders_count: int
    revenue_total: float
    orders_today: int
    revenue_today: float
    avg_order_value: float
    active_users_today: int


class ZoneAnalyticsResponse(BaseModel):
    zone_id: int
    zone_name: Optional[str]
    branches_count: int
    orders_count: int
    revenue: float
    avg_order_value: float
    top_branches: List[Dict[str, Any]]
    performance_score: float


class RecommendationStatsResponse(BaseModel):
    total_recommendations: int
    active_recommendations: int
    recommendation_accuracy: float
    top_recommended_items: List[Dict[str, Any]]
    user_engagement_rate: float
    conversion_rate: float


class SystemAlertsResponse(BaseModel):
    alerts: List[Dict[str, Any]]
    warnings: List[Dict[str, Any]]
    critical_issues: List[Dict[str, Any]]
    last_alert_check: datetime
