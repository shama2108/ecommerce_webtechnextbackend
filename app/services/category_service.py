from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional

from app.models.category import Category
from app.schemas.category import CategoryCreate


def create_category(db: Session, category_data: CategoryCreate) -> Category:
    """
    Create a new category. Checks for duplicate names.
    """
    existing = db.query(Category).filter(Category.name == category_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A category with this name already exists."
        )
        
    new_category = Category(
        name=category_data.name,
        description=category_data.description
    )
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


def get_category_by_id(db: Session, category_id: int) -> Optional[Category]:
    """
    Retrieve a category by ID.
    """
    return db.query(Category).filter(Category.id == category_id).first()


def get_all_categories(db: Session) -> List[Category]:
    """
    Retrieve all categories.
    """
    return db.query(Category).all()


def update_category(db: Session, category_id: int, category_data: CategoryCreate) -> Category:
    """
    Update a category. Checks duplicate name issues under other IDs.
    """
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found."
        )
        
    # Check if another category already has the updated name
    dup = db.query(Category).filter(Category.name == category_data.name, Category.id != category_id).first()
    if dup:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Another category already exists with this name."
        )
        
    category.name = category_data.name
    category.description = category_data.description
    
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    """
    Delete a category by ID. Cascade delete on products happens automatically in DB/ORM.
    """
    category = get_category_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found."
        )
        
    db.delete(category)
    db.commit()
