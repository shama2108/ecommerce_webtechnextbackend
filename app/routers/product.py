from fastapi import APIRouter, Depends, status, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import uuid

from app.config.database import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.services import product_service
from app.core.dependencies import get_current_admin
from app.models.user import User

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)

# Relative directory to store uploaded products images
UPLOAD_DIR = "uploads/products"


def save_uploaded_image(image: UploadFile) -> str:
    """
    Helper function to validate and save uploaded image.
    Returns the unique generated filename.
    """
    # 1. Validate image file extension
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    file_ext = os.path.splitext(image.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image format. Only JPEG, JPG, PNG, and WEBP are allowed."
        )

    # 2. Ensure target uploads directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # 3. Generate a unique filename using UUID
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    # 4. Stream/Save file to server disk
    try:
        with open(file_path, "wb") as buffer:
            buffer.write(image.file.read())
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not save image file: {str(e)}"
        )

    return unique_filename


@router.post(
    "", 
    response_model=ProductResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Add a new product (Admin Only)"
)
def create_product(
    name: str = Form(..., min_length=2, max_length=100),
    description: Optional[str] = Form(None, max_length=500),
    price: float = Form(..., gt=0),
    stock: int = Form(..., ge=0),
    brand: Optional[str] = Form(None, max_length=50),
    category_id: int = Form(...),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Create a new product.
    Validates form fields, processes and stores the uploaded image, and saves to database.
    Accessible only to users with the 'admin' role.
    """
    # Parse form data into standard schema for validation checks
    product_schema = ProductCreate(
        name=name,
        description=description,
        price=price,
        stock=stock,
        brand=brand,
        category_id=category_id
    )

    image_filename = None
    if image:
        image_filename = save_uploaded_image(image)

    return product_service.create_product(
        db=db, 
        product_data=product_schema, 
        image_filename=image_filename
    )


@router.put(
    "/{product_id}", 
    response_model=ProductResponse, 
    summary="Update a product (Admin Only)"
)
def update_product(
    product_id: int,
    name: Optional[str] = Form(None, min_length=2, max_length=100),
    description: Optional[str] = Form(None, max_length=500),
    price: Optional[float] = Form(None, gt=0),
    stock: Optional[int] = Form(None, ge=0),
    brand: Optional[str] = Form(None, max_length=50),
    category_id: Optional[int] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Update a product's details. Supports partial updates.
    Accessible only to users with the 'admin' role.
    """
    # Parse update fields into standard update schema
    product_schema = ProductUpdate(
        name=name,
        description=description,
        price=price,
        stock=stock,
        brand=brand,
        category_id=category_id
    )

    image_filename = None
    if image:
        image_filename = save_uploaded_image(image)

    return product_service.update_product(
        db=db, 
        product_id=product_id, 
        product_data=product_schema, 
        image_filename=image_filename
    )


@router.delete(
    "/{product_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="Delete a product (Admin Only)"
)
def delete_product(
    product_id: int, 
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Delete a product by ID.
    Accessible only to users with the 'admin' role.
    """
    product_service.delete_product(db=db, product_id=product_id)
    return None


@router.get(
    "/admin/products", 
    response_model=List[ProductResponse], 
    summary="Retrieve all products (Admin Only)"
)
def get_admin_products(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    """
    Get a complete list of all products in the database for management.
    Accessible only to users with the 'admin' role.
    """
    # Admin gets list without default limits/filters
    products, _ = product_service.get_all_products(db=db, page=1, limit=1000)
    return products


@router.get(
    "", 
    summary="Retrieve paginated products with search, filtering, and sorting (Public)"
)
def get_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    brand: Optional[str] = None,
    sort: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Fetch a list of products with optional search string, filters, sorting, and pagination.
    Accessible to the public (no login required).
    """
    # Enforce minimum boundaries for pagination values
    if page < 1:
        page = 1
    if limit < 1 or limit > 100:
        limit = 10

    products, total = product_service.get_all_products(
        db=db,
        search=search,
        category_id=category_id,
        brand=brand,
        sort=sort,
        page=page,
        limit=limit
    )

    # Return structured dict to help frontend draw pagination UI controls
    return {
        "products": [ProductResponse.model_validate(p) for p in products],
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit  # Ceiling integer division
    }


@router.get(
    "/{product_id}", 
    response_model=ProductResponse, 
    summary="Retrieve single product details (Public)"
)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Retrieve full details of a specific product by ID.
    Accessible to the public (no login required).
    """
    product = product_service.get_product_by_id(db=db, product_id=product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found."
        )
    return product
