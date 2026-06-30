from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.core.dependencies import get_current_admin
from app.models.user import User
from app.schemas.admin import DashboardResponse, UserAdminResponse, UserStatusUpdate
from app.services import admin_service

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)

@router.get(
    "/dashboard", 
    response_model=DashboardResponse,
    summary="Get Dashboard Statistics (Admin Only)"
)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Retrieve comprehensive dashboard statistics including user count, 
    product count, and low stock alerts.
    Accessible only to users with the 'admin' role.
    """
    return admin_service.get_dashboard_stats(db=db)


@router.get(
    "/users", 
    response_model=List[UserAdminResponse],
    summary="Get All Users (Admin Only)"
)
def get_all_users(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Retrieve a complete list of all registered users for the User Management tab.
    Accessible only to users with the 'admin' role.
    """
    users = admin_service.get_all_users(db=db)
    # Convert SQLAlchemy models to Pydantic responses
    return [UserAdminResponse.model_validate(u) for u in users]


@router.patch(
    "/users/{user_id}/status", 
    response_model=UserAdminResponse,
    summary="Update User Status (Admin Only)"
)
def update_user_status(
    user_id: int,
    status_update: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Enable or disable a specific user account.
    Accessible only to users with the 'admin' role.
    """
    user = admin_service.update_user_status(
        db=db, 
        user_id=user_id, 
        active=status_update.active
    )
    return UserAdminResponse.model_validate(user)
