from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.order import Order, OrderItem
from app.models.cart import CartItem
from app.models.product import Product
from app.schemas.order import CheckoutRequest, OrderResponse
from app.schemas.razorpay import RazorpayVerification
import json
# pyrefly: ignore [missing-import]
import razorpay
import os

router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)

def get_razorpay_client():
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_id or not key_secret:
        raise HTTPException(status_code=500, detail="Razorpay credentials not configured")
    return razorpay.Client(auth=(key_id, key_secret))

@router.post("/checkout", response_model=OrderResponse)
def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Checkout for Cash on Delivery.
    """
    if request.paymentMethod != "Cash on Delivery":
        raise HTTPException(status_code=400, detail="Invalid payment method for this endpoint")

    # 1. Fetch user's cart items
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty"
        )
    
    # 2. Check stock and deduct stock
    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product or product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product {product.name if product else item.product_id} is out of stock"
            )
        product.stock -= item.quantity
    
    # 3. Create the Order
    shipping_address_dict = request.shippingAddress.model_dump()
    new_order = Order(
        user_id=current_user.id,
        total_amount=request.pricing.grandTotal,
        payment_method=request.paymentMethod,
        shipping_address=shipping_address_dict,
        status="completed" # COD is marked completed immediately for processing
    )
    db.add(new_order)
    db.flush() # to get new_order.id
    
    # 4. Create OrderItems
    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=product.price
        )
        db.add(order_item)
        
    # 5. Clear cart
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    
    db.commit()
    db.refresh(new_order)
    return new_order


@router.post("/checkout-razorpay")
def checkout_razorpay(
    request: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Checkout for Razorpay (Online Payment).
    Creates a pending order and a Razorpay order.
    """
    if request.paymentMethod != "Credit/Debit Card" and request.paymentMethod != "Online Payment":
        raise HTTPException(status_code=400, detail="Invalid payment method for Razorpay")

    # 1. Fetch user's cart items
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty"
        )
    
    # 2. Check stock and deduct stock (we deduct immediately to reserve)
    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product or product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product {product.name if product else item.product_id} is out of stock"
            )
        product.stock -= item.quantity
    
    # 3. Create the Order in DB (status pending)
    shipping_address_dict = request.shippingAddress.model_dump()
    new_order = Order(
        user_id=current_user.id,
        total_amount=request.pricing.grandTotal,
        payment_method="Razorpay",
        shipping_address=shipping_address_dict,
        status="pending"
    )
    db.add(new_order)
    db.flush()
    
    # 4. Create OrderItems
    for item in cart_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=product.price
        )
        db.add(order_item)
        
    # 5. Create Razorpay Order
    client = get_razorpay_client()
    try:
        # Amount is in paise (multiply by 100)
        rzp_order = client.order.create({
            "amount": int(request.pricing.grandTotal * 100),
            "currency": "INR",
            "receipt": f"receipt_order_{new_order.id}",
            "payment_capture": 1
        })
        new_order.razorpay_order_id = rzp_order['id']
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Razorpay Error: {str(e)}")

    # 6. Clear cart
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    
    db.commit()
    db.refresh(new_order)
    
    return {
        "order_id": new_order.id,
        "razorpay_order_id": rzp_order['id'],
        "amount": rzp_order['amount'],
        "currency": rzp_order['currency'],
        "key": os.getenv("RAZORPAY_KEY_ID")
    }

@router.post("/verify-payment")
def verify_payment(
    data: RazorpayVerification,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Verifies the Razorpay payment signature.
    """
    client = get_razorpay_client()
    
    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': data.razorpay_order_id,
            'razorpay_payment_id': data.razorpay_payment_id,
            'razorpay_signature': data.razorpay_signature
        })
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Payment signature verification failed")

    # Update order in DB
    order = db.query(Order).filter(Order.razorpay_order_id == data.razorpay_order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    order.status = "completed"
    order.razorpay_payment_id = data.razorpay_payment_id
    order.razorpay_signature = data.razorpay_signature
    db.commit()
    
    return {"status": "success", "message": "Payment verified successfully", "order_id": order.id}
