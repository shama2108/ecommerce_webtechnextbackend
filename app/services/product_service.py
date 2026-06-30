from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status
from typing import List, Optional, Tuple

from app.models.product import Product
from app.models.category import Category
from app.schemas.product import ProductCreate, ProductUpdate


def create_product(db: Session, product_data: ProductCreate, image_filename: Optional[str] = None) -> Product:
    """
    Create a new product. Verifies that the associated category exists.
    """
    # Verify that the category_id references a valid category
    category_exists = db.query(Category).filter(Category.id == product_data.category_id).first()
    if not category_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with ID {product_data.category_id} does not exist."
        )

    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock=product_data.stock,
        brand=product_data.brand,
        image=image_filename,
        category_id=product_data.category_id
    )
    
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
    """
    Retrieve a single product by ID.
    """
    return db.query(Product).filter(Product.id == product_id).first()


def get_all_products(
    db: Session,
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    brand: Optional[str] = None,
    sort: Optional[str] = None,
    page: int = 1,
    limit: int = 10
) -> Tuple[List[Product], int]:
    """
    Retrieve products with support for searching, filtering, sorting, and pagination.
    Returns a tuple containing: (list_of_products, total_matching_count).
    """
    query = db.query(Product)

    # 1. Search filter: Match search text with name OR brand
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.like(search_filter),
                Product.brand.like(search_filter)
            )
        )

    # 2. Filtering by Category ID
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)

    # 3. Filtering by Brand
    if brand:
        query = query.filter(Product.brand == brand)

    # Calculate total count of matching products before applying offset/limit
    total_count = query.count()

    # 4. Sorting logic
    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "newest":
        query = query.order_by(Product.created_at.desc())
    else:
        # Default sorting: Newest products first
        query = query.order_by(Product.id.desc())

    # 5. Pagination: Offset and Limit
    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()

    return products, total_count


def update_product(
    db: Session, 
    product_id: int, 
    product_data: ProductUpdate, 
    image_filename: Optional[str] = None
) -> Product:
    """
    Update an existing product. Supports partial updates.
    """
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found."
        )

    # If updating the category_id, verify that the new category exists
    if product_data.category_id is not None:
        category_exists = db.query(Category).filter(Category.id == product_data.category_id).first()
        if not category_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {product_data.category_id} does not exist."
            )

    # Apply partial updates (only fields that are provided/not None)
    update_data = product_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)

    # Update image if a new file was uploaded
    if image_filename:
        product.image = image_filename

    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    """
    Delete a product by ID.
    """
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found."
        )

    db.delete(product)
    db.commit()
