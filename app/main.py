from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.core.config import settings
from app.api.v1.router import api_router
from app.ml.model_loader import recommendation_model
from app.core.logging import setup_logging
import logging
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.rate_limiter import limiter
from app.database import SessionLocal
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    # 1. Load ML artifacts
    recommendation_model.load()

    # 2. Load dynamic product catalog
    db = SessionLocal()

    try:
        recommendation_model.load_product_catalog(db)
    finally:
        db.close()

    # 3. Make model available to API
    app.state.recommendation_model = recommendation_model

    logger.info(
        "Recommendation system initialized | products=%s",
        len(recommendation_model.product_catalog)
    )

    yield

    # 4. Cleanup
    app.state.recommendation_model = None


app = FastAPI(
    title=settings.APP_NAME,
    description="Hybrid Recommendation System using Content-Based and Collaborative Filtering.",
    version="1.0.0",
    debug=False,
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Health", "description": "API health and database connectivity."},
        {
            "name": "Recommendations",
            "description": (
                "Content-Based, User-Based Collaborative Filtering "
                "and Hybrid Recommendation endpoints."
            ),
        },
    ],
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled application error | path=%s | method=%s",
        request.url.path,
        request.method,
    )

    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


logger = logging.getLogger(__name__)


@app.get("/")
def root():
    logger.info("Root endpoint accessed")

    return {
        "message": "Hybrid Recommendation API is running",
        "environment": settings.APP_ENV,
    }


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)
