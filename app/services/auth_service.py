from sqlalchemy.orm import Session
from fastapi import HTTPException, status, BackgroundTasks
from typing import Optional
import random
from datetime import datetime

from app.models.user import User
from app.models.otp import OTP
from app.schemas.user import UserCreate, UserLogin, VerifyOTP
from app.core.security import hash_password, verify_password
from app.services.email_service import send_otp_email


def register_user(db: Session, user_data: UserCreate, background_tasks: BackgroundTasks) -> User:
    """
    Register a new user: checks for duplicates, hashes the password, and saves to database.
    Also generates and sends an OTP via email.
    """
    # 1. Check if a user with this email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )

    # 2. Hash the plaintext password using bcrypt
    hashed_pwd = hash_password(user_data.password)

    # 3. Create a new SQLAlchemy User model instance
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password=hashed_pwd,
        role=user_data.role if user_data.role else "user",
        is_verified=False
    )

    # 4. Save the user record to MySQL
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Fetch the generated auto-incrementing ID

    # 5. Generate and store OTP
    otp_code = str(random.randint(100000, 999999))
    new_otp = OTP(email=new_user.email, otp_code=otp_code)
    db.add(new_otp)
    db.commit()

    # 6. Send OTP email in background
    background_tasks.add_task(send_otp_email, new_user.email, otp_code)

    return new_user


def verify_otp_service(db: Session, verify_data: VerifyOTP) -> bool:
    """
    Verify OTP for a given email.
    """
    # 1. Fetch user
    user = db.query(User).filter(User.email == verify_data.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if user.is_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is already verified")

    # 2. Fetch OTP
    # We order by created_at desc to get the latest OTP in case there are multiple
    otp_record = db.query(OTP).filter(OTP.email == verify_data.email, OTP.otp_code == verify_data.otp_code).order_by(OTP.created_at.desc()).first()
    if not otp_record:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP code")

    if otp_record.expires_at < datetime.utcnow():
        db.delete(otp_record)
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP has expired")

    # 3. Update User
    user.is_verified = True
    
    # Clean up all OTPs for this user
    db.query(OTP).filter(OTP.email == verify_data.email).delete()
    db.commit()

    return True


def authenticate_user(db: Session, credentials: UserLogin) -> Optional[User]:
    """
    Authenticate a user: verifies email and password.
    Returns the User model if credentials are valid, else None.
    """
    # 1. Fetch user from database by email
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        return None

    # 2. Verify the plain password against the stored bcrypt hash
    if not verify_password(credentials.password, user.password):
        return None

    # 3. Check if verified
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please verify your email address before logging in.",
        )

    # 4. Return the authenticated user
    return user
