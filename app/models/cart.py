from sqlalchemy import Column, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.config.database import Base


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    
    # Link to the user who owns this cart item
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    # Link to the product added to the cart
    product_id = Column(
        Integer, 
        ForeignKey("products.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    quantity = Column(Integer, nullable=False, default=1)
    
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(
        DateTime, 
        nullable=False, 
        default=func.now(), 
        onupdate=func.now()
    )

    # Relationships to enable easy lookup of User and Product details
    user = relationship("User")
    product = relationship("Product")
