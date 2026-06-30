from sqlalchemy import Column, Integer, String, DateTime
from app.config.database import Base
from datetime import datetime, timedelta

def get_expiration_time():
    return datetime.utcnow() + timedelta(minutes=15)

class OTP(Base):
    __tablename__ = "otps"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), index=True, nullable=False)
    otp_code = Column(String(6), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, default=get_expiration_time)
