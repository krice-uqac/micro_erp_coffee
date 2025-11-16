import os
from pydantic import BaseModel


class Settings(BaseModel):
    service_name: str = os.getenv("SERVICE_NAME", "orders")

    pg_host: str = os.getenv("PGHOST", "db")
    pg_port: int = int(os.getenv("PGPORT", "5432"))
    pg_user: str = os.getenv("PGUSER", "coffee_dev")
    pg_password: str = os.getenv("PGPASSWORD", "coffee_dev_pw")
    pg_database: str = os.getenv("PGDATABASE", "coffee_dev")

    redis_cache_url: str = os.getenv("REDIS_CACHE_URL", "redis://redis:6379/3")
    celery_broker_url: str = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
    celery_result_backend: str = os.getenv(
        "CELERY_RESULT_BACKEND", "redis://redis:6379/1"
    )

    inventory_api_url: str = os.getenv(
        "INVENTORY_API_URL",
        "http://inventory-api:8000",
    )
    catalog_api_url: str = os.getenv(
        "CATALOG_API_URL",
        "http://catalog-api:8000",
    )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )


settings = Settings()
