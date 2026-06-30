from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartItemResponse, CartResponse
from app.services import cart_service
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(
    prefix="/api/cart",
    tags=["Shopping Cart"]
)


@router.post(
    "", 
    response_model=CartItemResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Add a product to the cart"
)
def add_item_to_cart(
    cart_data: CartItemCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a product to the logged-in user's cart.
    Validates product stock. Increments quantity if item already exists.
    """
    return cart_service.add_to_cart(
        db=db, 
        user_id=current_user.id, 
        product_id=cart_data.product_id, 
        quantity=cart_data.quantity
    )


@router.get(
    "", 
    response_model=CartResponse, 
    summary="Get current user's cart details"
)
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieve all products in the logged-in user's cart, including subtotal and grand total.
    """
    return cart_service.get_user_cart(db=db, user_id=current_user.id)


@router.put(
    "/{cart_item_id}", 
    response_model=CartItemResponse, 
    summary="Update cart item quantity"
)
def update_item_quantity(
    cart_item_id: int,
    cart_data: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Modify the quantity of a specific item in the logged-in user's cart.
    Checks stock constraints before committing.
    """
    return cart_service.update_cart_item(
        db=db, 
        user_id=current_user.id, 
        cart_item_id=cart_item_id, 
        quantity=cart_data.quantity
    )


@router.delete(
    "/{cart_item_id}", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="Remove a single item from cart"
)
def remove_item(
    cart_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a specific product row from the logged-in user's cart.
    """
    cart_service.remove_cart_item(
        db=db, 
        user_id=current_user.id, 
        cart_item_id=cart_item_id
    )
    return None


@router.delete(
    "", 
    status_code=status.HTTP_204_NO_CONTENT, 
    summary="Clear the entire cart"
)
def clear_user_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Remove all items from the logged-in user's cart.
    """
    cart_service.clear_cart(db=db, user_id=current_user.id)
    return None
