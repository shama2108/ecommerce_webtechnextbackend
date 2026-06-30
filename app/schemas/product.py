from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

from app.schemas.category import CategoryResponse


class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="Product name")
    description: Optional[str] = Field(None, max_length=500, description="Product description")
    price: float = Field(..., gt=0, description="Product price (must be greater than 0)")
    stock: int = Field(..., ge=0, description="Quantity in stock (must be 0 or greater)")
    brand: Optional[str] = Field(None, max_length=50, description="Brand name")
    category_id: int = Field(..., description="ID of the category this product belongs to")


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    brand: Optional[str] = Field(None, max_length=50)
    category_id: Optional[int] = None


class ProductResponse(ProductBase):
    id: int
    image: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None

    class Config:
        from_attributes = True
