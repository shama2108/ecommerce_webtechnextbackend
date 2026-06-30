from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.wishlist import WishlistItemCreate, WishlistItemResponse
from app.schemas.cart import CartItemResponse
from app.services import wishlist_service
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/api/wishlist",
    tags=["Wishlist"]
)


@router.post(
    "", 
    response_model=WishlistItemResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Add a product to the wishlist"
)
def add_to_wishlist(
    wishlist_data: WishlistItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a product to the logged-in user's wishlist.
    Validates product existence and blocks duplicate wishlist entries.
    """
    return wishlist_service.add_to_wishlist(
        db=db, 
        user_id=current_user.id, 
        product_id=wishlist_data.product_id
    )


@router.get(
    "", 
    response_model=List[WishlistItemResponse], 
    summary="Get current user's wishlist"
)
def get_wishlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieve all products in the logged-in user's wishlist.
    Returns complete product details including stock status.
    """
    return wishlist_service.get_user_wishlist(db=db, user_id=current_user.id)


@router.delete(
    "/{wishlist_item_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="Remove an item from wishlist"
)
def remove_from_wishlist(
    wishlist_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Remove a specific saved product from the logged-in user's wishlist.
    """
    wishlist_service.remove_wishlist_item(
        db=db, 
        user_id=current_user.id, 
        wishlist_item_id=wishlist_item_id
    )
    return None


@router.post(
    "/{wishlist_item_id}/move-to-cart", 
    response_model=CartItemResponse, 
    summary="Move product from wishlist to cart"
)
def move_to_cart(
    wishlist_item_id: int,
    quantity: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Move a saved product from the wishlist to the shopping cart.
    Validates product stock count. Deletes the wishlist item automatically on success.
    """
    return wishlist_service.move_wishlist_item_to_cart(
        db=db, 
        user_id=current_user.id, 
        wishlist_item_id=wishlist_item_id, 
        quantity=quantity
    )
