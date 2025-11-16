from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import purchase_orders


app = FastAPI(
    title="Purchasing Service",
    version="1.0.0",
)

origins = [
    "http://localhost:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routes for purchase orders only
app.include_router(
    purchase_orders.router,
    prefix="/purchase-orders",
    tags=["purchase-orders"],
)


@app.get("/health", tags=["health"])
def health():
    return {"service": settings.service_name, "status": "ok"}
