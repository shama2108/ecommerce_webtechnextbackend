from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.config.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token, VerifyOTP
from app.services import auth_service
from app.core.jwt import create_access_token
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.otp import OTP
from app.services.email_service import send_otp_email
import random

# Initialize the router with a prefix and tags for organization
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup", 
    response_model=UserResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
def signup(user_data: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Create a new user account.
    Validates input schema, hashes the password, and checks for email uniqueness.
    """
    return auth_service.register_user(db=db, user_data=user_data, background_tasks=background_tasks)


@router.post(
    "/verify-otp",
    summary="Verify Email OTP",
    status_code=status.HTTP_200_OK
)
def verify_otp(verify_data: VerifyOTP, db: Session = Depends(get_db)):
    """
    Verify the OTP sent to the user's email.
    """
    auth_service.verify_otp_service(db=db, verify_data=verify_data)
    return {"message": "Email verified successfully. You can now login."}

class ResendOTPRequest(BaseModel):
    email: EmailStr

@router.post(
    "/resend-otp",
    summary="Resend Email OTP",
    status_code=status.HTTP_200_OK
)
def resend_otp(request: ResendOTPRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Resend the OTP to the user's email.
    """
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_verified:
        raise HTTPException(status_code=400, detail="User is already verified")
        
    otp_code = str(random.randint(100000, 999999))
    new_otp = OTP(email=user.email, otp_code=otp_code)
    db.add(new_otp)
    db.commit()
    
    background_tasks.add_task(send_otp_email, user.email, otp_code)
    
    return {"message": "OTP sent successfully."}

@router.post(
    "/login", 
    response_model=Token, 
    summary="Login and get access token"
)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate credentials (email & password) and return a JWT access token.
    """
    user = auth_service.authenticate_user(db=db, credentials=credentials)
    if not user:
        # Note: authenticate_user might raise 401 if unverified. 
        # This catch is for invalid email/pass.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    # Generate JWT containing the user's email as the subject ('sub') claim
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get(
    "/profile", 
    response_model=UserResponse, 
    summary="Retrieve current user profile"
)
def get_profile(current_user: User = Depends(get_current_user)):
    """
    Get profile information of the currently authenticated user.
    Requires a valid JWT access token in the Authorization header.
    """
    return current_user
