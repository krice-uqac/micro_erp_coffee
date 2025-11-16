from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import items, ingredients, recipes

app = FastAPI(title="Catalog Service", version="1.0.0")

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

app.include_router(items.router, prefix="/items", tags=["items"])
app.include_router(ingredients.router, prefix="/ingredients", tags=["ingredients"])
app.include_router(recipes.router, prefix="/recipes", tags=["recipes"])


@app.get("/health", tags=["health"])
def healthcheck():
    return {"service": settings.service_name, "status": "ok"}
