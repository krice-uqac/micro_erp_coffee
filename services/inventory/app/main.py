from fastapi import FastAPI

from .config import settings
from .routers import inventory, purchase_orders

app = FastAPI(title="Inventory Service")

app.include_router(inventory.router, prefix="/inventory", tags=["inventory"])
app.include_router(
    purchase_orders.router, prefix="/purchase-orders", tags=["purchase-orders"]
)


@app.get("/health", tags=["health"])
def healthcheck():
    return {
        "service": settings.service_name,
        "status": "ok",
    }
