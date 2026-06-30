from sqlalchemy import Column, Integer, String, DateTime, func, Text 
from sqlalchemy.orm import relationship

from app.config.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    category_image = Column(String(255), nullable=True)
     
    created_at = Column(DateTime, nullable=False, default=func.now())

    # Relationship linking Category to Product
    products = relationship(
        "Product", 
        back_populates="category", 
        cascade="all, delete-orphan"
    )