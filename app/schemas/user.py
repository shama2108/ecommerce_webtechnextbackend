from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, description="The user's full name")
    email: EmailStr = Field(..., description="The user's unique email address")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=50, description="Plaintext password (min 6 characters)")
    role: Optional[str] = Field("user", description="User role (admin or user)")


class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="The user's login email")
    password: str = Field(..., description="The user's password")


class UserResponse(UserBase):
    id: int
    role: str
    is_verified: bool

class VerifyOTP(BaseModel):
    email: EmailStr = Field(..., description="The user's email")
    otp_code: str = Field(..., description="The 6-digit OTP code")

    class Config:
        # Pydantic v2 configuration to allow parsing SQLAlchemy model attributes directly
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None
