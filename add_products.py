import sys
import os

# Add backend dir to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config.database import SessionLocal
from app.models.product import Product

db = SessionLocal()

try:
    product1 = Product(
        name="Boat Airdopes Pro Pink",
        description="True Wireless Earbuds with immersive sound, active noise cancellation, and a sleek pink finish.",
        price=1999.0,
        stock=50,
        brand="Boat",
        image="boat_airdopes_pro_pink.png",
        category_id=13
    )

    product2 = Product(
        name="Noise Buds Brown",
        description="Experience crystal clear audio and rich bass with these stylish dark brown true wireless earbuds.",
        price=1599.0,
        stock=30,
        brand="Noise",
        image="noise_buds_brown.png",
        category_id=13
    )

    db.add(product1)
    db.add(product2)
    db.commit()
    print("Products added successfully!")
except Exception as e:
    db.rollback()
    print(f"Error adding products: {e}")
finally:
    db.close()
