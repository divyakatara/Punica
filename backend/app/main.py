"""Punica API. Run from backend/:  uvicorn app.main:app --reload"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.db import SessionLocal
from app.errors import register_error_handlers
from app.routes import auth, chat, insights, logs, products, profile, reminders, routine, shelf, streak, weather
from app.scheduler import start_scheduler
from app.services.catalog import seed_ingredients, seed_starter_catalog

ROUTERS = [auth.router, profile.router, logs.router, routine.router, streak.router, shelf.router, products.router, insights.router, weather.router, chat.router, reminders.router]


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        with SessionLocal() as db:
            seed_ingredients(db)
            seed_starter_catalog(db)
    except SQLAlchemyError:
        logging.getLogger("punica").warning("Database not ready. Run: alembic upgrade head")
    scheduler = start_scheduler(get_settings())
    yield
    if scheduler:
        scheduler.shutdown(wait=False)


def create_app() -> FastAPI:
    app = FastAPI(title="Punica API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    register_error_handlers(app)
    for router in ROUTERS:
        app.include_router(router)

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    return app


app = create_app()
