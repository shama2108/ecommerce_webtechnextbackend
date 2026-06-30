from sqlalchemy import Column, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.config.database import Base


class WishlistItem(Base):
    __tablename__ = "wishlist_items"

    id = Column(Integer, primary_key=True, index=True)
    
    # Link to the user who owns this wishlist item
    user_id = Column(
        Integer, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    # Link to the product saved in the wishlist
    product_id = Column(
        Integer, 
        ForeignKey("products.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    created_at = Column(DateTime, nullable=False, default=func.now())

    # Relationships to enable easy lookup of User and Product details
    user = relationship("User")
    product = relationship("Product")
