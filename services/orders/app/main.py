from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import orders

app = FastAPI(title="Orders Service", version="1.0.0")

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

app.include_router(
    orders.router,
    prefix="/orders",
    tags=["orders"],
)


@app.get("/health", tags=["health"])
def healthcheck():
    return {"service": settings.service_name, "status": "ok"}
