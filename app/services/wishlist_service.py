from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List

from app.models.wishlist import WishlistItem
from app.models.product import Product
from app.models.cart import CartItem
from app.services import cart_service


def add_to_wishlist(db: Session, user_id: int, product_id: int) -> WishlistItem:
    """
    Add a product to the user's wishlist.
    Validates product existence and prevents duplicate wishlist entries.
    """
    # 1. Verify product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found."
        )

    # 2. Check if product is already in the user's wishlist
    existing_item = db.query(WishlistItem).filter(
        WishlistItem.user_id == user_id, 
        WishlistItem.product_id == product_id
    ).first()
    
    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is already in your wishlist."
        )

    # 3. Create new wishlist item record
    new_item = WishlistItem(
        user_id=user_id,
        product_id=product_id
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


def get_user_wishlist(db: Session, user_id: int) -> List[WishlistItem]:
    """
    Retrieve all wishlist items for a specific user.
    """
    return db.query(WishlistItem).filter(WishlistItem.user_id == user_id).all()


def remove_wishlist_item(db: Session, user_id: int, wishlist_item_id: int) -> None:
    """
    Remove a single item from the user's wishlist.
    """
    wishlist_item = db.query(WishlistItem).filter(
        WishlistItem.id == wishlist_item_id, 
        WishlistItem.user_id == user_id
    ).first()
    
    if not wishlist_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wishlist item not found."
        )

    db.delete(wishlist_item)
    db.commit()


def move_wishlist_item_to_cart(db: Session, user_id: int, wishlist_item_id: int, quantity: int) -> CartItem:
    """
    Move a product from the wishlist into the shopping cart.
    Automatically removes the product from the wishlist if added successfully to the cart.
    """
    # 1. Fetch wishlist item
    wishlist_item = db.query(WishlistItem).filter(
        WishlistItem.id == wishlist_item_id, 
        WishlistItem.user_id == user_id
    ).first()
    
    if not wishlist_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wishlist item not found."
        )

    product_id = wishlist_item.product_id

    # 2. Add product to the cart (this will run product stock validation checks automatically)
    cart_item = cart_service.add_to_cart(
        db=db, 
        user_id=user_id, 
        product_id=product_id, 
        quantity=quantity
    )

    # 3. Delete the product from the wishlist
    db.delete(wishlist_item)
    db.commit()

    return cart_item
