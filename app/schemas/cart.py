from pydantic import BaseModel, Field
from typing import List, Optional


class CartItemCreate(BaseModel):
    product_id: int = Field(..., description="ID of the product to add")
    quantity: int = Field(1, ge=1, description="Quantity to add (must be at least 1)")


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1, description="New quantity (must be at least 1)")


class ProductCartResponse(BaseModel):
    id: int
    name: str
    price: float
    brand: Optional[str] = None
    image: Optional[str] = None

    class Config:
        from_attributes = True


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    item_total: float
    product: ProductCartResponse

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    items: List[CartItemResponse]
    subtotal: float
    grand_total: float

    class Config:
        from_attributes = True
