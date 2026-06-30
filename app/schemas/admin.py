from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class DashboardStats(BaseModel):
    users: int
    products: int
    categories: int
    orders: int
    revenue: float

class RecentOrderInfo(BaseModel):
    id: str
    user: str
    total: float
    status: str
    date: datetime

class LowStockProductInfo(BaseModel):
    id: int
    name: str
    stock: int

class DashboardResponse(BaseModel):
    stats: DashboardStats
    recentOrders: List[RecentOrderInfo]
    lowStockProducts: List[LowStockProductInfo]

class UserAdminResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserStatusUpdate(BaseModel):
    active: bool
