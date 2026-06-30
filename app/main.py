from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os

from app.routers import auth, category, product, cart, wishlist, admin, orders

# Ensure image uploads directory exists on server startup
os.makedirs("uploads/products", exist_ok=True)

app = FastAPI(
    title="Electronics Store API",
    version="1.0.0"
)

# Register the routers
app.include_router(auth.router)
app.include_router(category.router)
app.include_router(product.router)
app.include_router(cart.router)
app.include_router(wishlist.router)
app.include_router(admin.router)
app.include_router(orders.router)

# Mount the 'uploads' directory to '/static' prefix to serve uploaded images publicly
app.mount("/static", StaticFiles(directory="uploads"), name="static")


@app.get("/")
def root():
    return {
        "message": "Electronics Store API Running Successfully 🚀"
    }