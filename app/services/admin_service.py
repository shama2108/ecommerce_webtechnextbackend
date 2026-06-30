from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List

from sqlalchemy import func
from app.models.user import User
from app.models.product import Product
from app.models.category import Category
from app.models.order import Order
from app.schemas.admin import DashboardResponse, DashboardStats, UserAdminResponse

def get_dashboard_stats(db: Session) -> dict:
    """
    Fetch comprehensive dashboard statistics.
    Orders and Revenue are currently returning 0 as the Orders module is pending implementation.
    """
    user_count = db.query(User).count()
    product_count = db.query(Product).count()
    category_count = db.query(Category).count()
    
    # Query products with low stock (<= 5)
    low_stock_products = db.query(Product).filter(Product.stock <= 5, Product.stock > 0).limit(10).all()
    
    # Format low stock products for response
    low_stock_info = [
        {"id": p.id, "name": p.name, "stock": p.stock}
        for p in low_stock_products
    ]

    # Fetch orders and revenue
    order_count = db.query(Order).count()
    revenue_result = db.query(func.sum(Order.total_amount)).scalar()
    revenue = float(revenue_result) if revenue_result else 0.0

    # Fetch recent orders (last 5)
    recent_orders_query = db.query(Order).order_by(Order.created_at.desc()).limit(5).all()
    recent_orders = []
    for order in recent_orders_query:
        # fetch user to get customer name
        user = db.query(User).filter(User.id == order.user_id).first()
        recent_orders.append({
            "id": str(order.id),
            "user": user.name if user else "Unknown",
            "date": order.created_at,
            "status": order.status,
            "total": float(order.total_amount)
        })

    return {
        "stats": {
            "users": user_count,
            "products": product_count,
            "categories": category_count,
            "orders": order_count,
            "revenue": revenue
        },
        "recentOrders": recent_orders,
        "lowStockProducts": low_stock_info
    }


def get_all_users(db: Session) -> List[User]:
    """
    Retrieve all registered users.
    """
    return db.query(User).order_by(User.id.desc()).all()


def update_user_status(db: Session, user_id: int, active: bool) -> User:
    """
    Enable or disable a user account by updating the 'active' field.
    Prevents disabling of admin accounts as a safety measure.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )
    
    if user.role == "admin" and not active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot disable an administrator account."
        )

    user.active = active
    db.commit()
    db.refresh(user)
    return user
