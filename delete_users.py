import os
import sys

# Add the parent directory to sys.path so we can import 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.config.database import SessionLocal
from app.models.user import User
from app.models.otp import OTP
from app.models.order import Order
from app.models.cart import CartItem

db = SessionLocal()

try:
    print("Deleting all users...")
    
    # Due to foreign key constraints without CASCADE on some tables, we might need to delete related data first manually just to be safe.
    db.query(CartItem).delete()
    db.query(Order).delete()
    db.query(OTP).delete()
    db.query(User).delete()
    
    db.commit()
    print("Successfully deleted all users and their related data!")
except Exception as e:
    db.rollback()
    print(f"Error occurred: {e}")
finally:
    db.close()
