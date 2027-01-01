from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth import router as auth_router
from app.cards import router as cards_router
from app.code_delivery import check_settings
from app.config import get_settings
from app.films import router as films_router
from app.health import router as health_router
from app.payments import check_payment_settings
from app.pledges import router as pledges_router
from app.presaves import router as presaves_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Refuse to start with broken settings, rather than fail when a fan tries them.
    check_settings(get_settings())
    check_payment_settings(get_settings())
    yield


app = FastAPI(title="FirstShow API", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(films_router, prefix="/v1")
app.include_router(auth_router, prefix="/v1")
app.include_router(presaves_router, prefix="/v1")
app.include_router(pledges_router, prefix="/v1")
app.include_router(cards_router, prefix="/v1")
