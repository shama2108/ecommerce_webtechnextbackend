from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services import category_service
from app.core.dependencies import get_current_admin
from app.models.user import User

router = APIRouter(
    prefix="/api/categories",
    tags=["Categories"]
)


@router.post(
    "", 
    response_model=CategoryResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category (Admin Only)"
)
def create_category(
    category_data: CategoryCreate, 
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Register a new product category.
    Accessible only to users with the 'admin' role.
    """
    return category_service.create_category(db=db, category_data=category_data)


@router.get(
    "", 
    response_model=List[CategoryResponse], 
    summary="Retrieve all categories (Public)"
)
def get_categories(db: Session = Depends(get_db)):
    """
    Fetch a list of all product categories.
    Accessible to the public (no login required).
    """
    return category_service.get_all_categories(db=db)


@router.put(
    "/{category_id}", 
    response_model=CategoryResponse, 
    summary="Update a category (Admin Only)"
)
def update_category(
    category_id: int, 
    category_data: CategoryCreate, 
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Update a category's details by ID.
    Accessible only to users with the 'admin' role.
    """
    return category_service.update_category(
        db=db, 
        category_id=category_id, 
        category_data=category_data
    )


@router.delete(
    "/{category_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="Delete a category (Admin Only)"
)
def delete_category(
    category_id: int, 
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Remove a category by ID.
    Deletes all products linked to this category automatically.
    Accessible only to users with the 'admin' role.
    """
    category_service.delete_category(db=db, category_id=category_id)
    return None
