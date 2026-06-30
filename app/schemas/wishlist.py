from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class WishlistItemCreate(BaseModel):
    product_id: int = Field(..., description="ID of the product to save to wishlist")


class ProductWishlistResponse(BaseModel):
    id: int
    name: str
    price: float
    brand: Optional[str] = None
    image: Optional[str] = None
    stock: int

    class Config:
        from_attributes = True


class WishlistItemResponse(BaseModel):
    id: int
    product_id: int
    created_at: datetime
    product: ProductWishlistResponse

    class Config:
        from_attributes = True
