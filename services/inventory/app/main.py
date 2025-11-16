from fastapi import FastAPI

from .config import settings
from .routers import inventory

app = FastAPI(title="Inventory Service")

app.include_router(inventory.router, prefix="/inventory", tags=["inventory"])


@app.get("/health", tags=["health"])
def healthcheck():
    return {
        "service": settings.service_name,
        "status": "ok",
    }
