from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func,JSON
from sqlalchemy.orm import relationship

from app.config.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    brand = Column(String(50), nullable=True)
    image = Column(String(255), nullable=True)
    
    
    # Foreign key constraint pointing to categories table
    category_id = Column(
        Integer, 
        ForeignKey("categories.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(
        DateTime, 
        nullable=False, 
        default=func.now(), 
        onupdate=func.now()
    )

    # Relationship linking Product back to Category
    category = relationship("Category", back_populates="products")
