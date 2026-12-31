from fastapi import FastAPI

from app.films import router as films_router
from app.health import router as health_router

app = FastAPI(title="FirstShow API", version="0.1.0")
app.include_router(health_router)
app.include_router(films_router, prefix="/v1")
