from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import auth, bookings, events
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.db.base import Base
from app.db.seed import seed_initial_data
from app.db.session import SessionLocal, engine


def create_app(seed_on_startup: bool = True) -> FastAPI:
    """Construct and configure the FastAPI application."""
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if seed_on_startup:
            Base.metadata.create_all(bind=engine)
            db = SessionLocal()
            try:
                seed_initial_data(db)
            finally:
                db.close()
        yield

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="RESTful API for the Event Ticket Booking System.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )

    @app.get("/api/health", tags=["Health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    return app


app = create_app()
