from fastapi import FastAPI

from .config import settings
from .routers import orders

app = FastAPI(title="Orders Service", version="1.0.0")

app.include_router(
    orders.router,
    prefix="/orders",
    tags=["orders"],
)


@app.get("/health", tags=["health"])
def healthcheck():
    return {"service": settings.service_name, "status": "ok"}
