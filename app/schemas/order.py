from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ShippingAddress(BaseModel):
    name: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: str
    zipCode: str
    country: str

class PricingData(BaseModel):
    subtotal: float
    tax: float
    shipping: float
    grandTotal: float

class CheckoutRequest(BaseModel):
    shippingAddress: ShippingAddress
    pricing: PricingData
    paymentMethod: str

class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_amount: float
    status: str
    payment_method: str
    created_at: datetime

    class Config:
        from_attributes = True
