import sys
import os

# Add backend dir to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config.database import SessionLocal
from app.models.product import Product

db = SessionLocal()

try:
    product1 = db.query(Product).filter(Product.name == "Boat Airdopes Pro Pink").first()
    if product1:
        product1.price = 1850.0  # between 1500 and 2000
    
    product2 = db.query(Product).filter(Product.name == "Noise Buds Brown").first()
    if product2:
        product2.price = 1550.0  # between 1500 and 2000

    db.commit()
    print("Prices updated successfully!")
except Exception as e:
    db.rollback()
    print(f"Error updating prices: {e}")
finally:
    db.close()
