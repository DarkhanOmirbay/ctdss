"""Ward API — FastAPI application factory."""
from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis import Redis
from sqlalchemy.orm import sessionmaker

from .api.routes import auth, clinician, data, decision, health, memory, recommendations, ward
from .core.config import get_settings
from .db.session import Base, make_engine
from .services.seed import seed_demo_users
from .services.ward_service import WardService
from .services.working_memory import WorkingMemoryStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("ward.api")

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Cache-Control": "no-store",
}


def create_app(redis_factory: Callable[[str], Redis] | None = None) -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = make_engine(settings.database_url)
        if settings.auto_create_tables:
            Base.metadata.create_all(engine)
        app.state.session_factory = sessionmaker(engine, expire_on_commit=False)
        connect = redis_factory or (lambda url: Redis.from_url(url, decode_responses=True))
        app.state.redis = connect(settings.redis_url)
        app.state.ward = WardService(settings, engine,
                                     WorkingMemoryStore(app.state.redis, settings.working_memory_ttl_seconds))
        with app.state.session_factory() as db:
            seed_demo_users(db, settings, app.state.ward.patient_id)
        settings.uploads_dir.mkdir(parents=True, exist_ok=True)
        if settings.use_models and settings.warm_models:
            threading.Thread(target=app.state.ward.warm_models, name="warm-models", daemon=True).start()
        log.info("Ward API ready (%s)", settings.environment)
        yield
        app.state.redis.close()
        engine.dispose()

    app = FastAPI(title="Ward API", version="1.0.0", lifespan=lifespan,
                  docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception):  # never leak stack traces to clients
        log.exception("unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse({"detail": "Something went wrong on our side. Please try again."}, status_code=500)

    for router in (health.router, auth.router, data.router, ward.router, recommendations.router,
                   memory.router, clinician.router, decision.router):
        app.include_router(router, prefix="/api")
    return app


app = create_app()
