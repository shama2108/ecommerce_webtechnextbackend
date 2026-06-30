from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.cart import CartItem
from app.models.product import Product


def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int) -> CartItem:
    """
    Add a product to the user's cart.
    Validates product existence, checks stock, and increments quantity if the item is already present.
    """
    # 1. Verify product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found."
        )

    # 2. Verify stock availability for requested amount
    if quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Only {product.stock} items available."
        )

    # 3. Check if the product already exists in this user's cart
    existing_item = db.query(CartItem).filter(
        CartItem.user_id == user_id, 
        CartItem.product_id == product_id
    ).first()

    if existing_item:
        # Increment quantity
        new_quantity = existing_item.quantity + quantity
        # Run stock check on combined quantity
        if new_quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot add. Total quantity in cart ({new_quantity}) would exceed available stock ({product.stock})."
            )
        existing_item.quantity = new_quantity
        db.commit()
        db.refresh(existing_item)
        existing_item.item_total = existing_item.product.price * existing_item.quantity
        return existing_item
    else:
        # Create a new cart item entry
        new_item = CartItem(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        new_item.item_total = new_item.product.price * new_item.quantity
        return new_item


def get_user_cart(db: Session, user_id: int) -> dict:
    """
    Retrieve the full cart for a user.
    Calculates individual item totals, subtotal, and grand total.
    """
    items = db.query(CartItem).filter(CartItem.user_id == user_id).all()

    subtotal = 0.0
    for item in items:
        # Calculate dynamic item total (quantity * product price)
        item.item_total = item.product.price * item.quantity
        subtotal += item.item_total

    return {
        "items": items,
        "subtotal": subtotal,
        "grand_total": subtotal  # grand_total equals subtotal for simple checkout flows
    }


def update_cart_item(db: Session, user_id: int, cart_item_id: int, quantity: int) -> CartItem:
    """
    Update the quantity of an item in the cart. Validates product stock.
    """
    cart_item = db.query(CartItem).filter(
        CartItem.id == cart_item_id, 
        CartItem.user_id == user_id
    ).first()
    
    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found in your cart."
        )

    # Validate stock limits
    if quantity > cart_item.product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Only {cart_item.product.stock} items available."
        )

    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)
    cart_item.item_total = cart_item.product.price * cart_item.quantity
    return cart_item


def remove_cart_item(db: Session, user_id: int, cart_item_id: int) -> None:
    """
    Remove a single item from the user's cart.
    """
    cart_item = db.query(CartItem).filter(
        CartItem.id == cart_item_id, 
        CartItem.user_id == user_id
    ).first()
    
    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found in your cart."
        )

    db.delete(cart_item)
    db.commit()


def clear_cart(db: Session, user_id: int) -> None:
    """
    Remove all items from the user's cart.
    """
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()
