from fastapi import FastAPI

from .config import settings
from .routers import finance

app = FastAPI(title="Finance Service", version="1.0.0")

app.include_router(finance.router, prefix="/finance", tags=["finance"])


@app.get("/health", tags=["health"])
def health():
    return {"service": settings.service_name, "status": "ok"}
