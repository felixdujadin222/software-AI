"""FastAPI application entrypoint."""
from fastapi import FastAPI

from app.routes import health, users

app = FastAPI(
    title="secureai-backend",
    version="0.1.0",
    description="FastAPI scaffold with PostgreSQL via SQLAlchemy and Alembic migrations.",
)

app.include_router(health.router)
app.include_router(users.router)
