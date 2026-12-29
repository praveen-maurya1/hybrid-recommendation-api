from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.ml.model_loader import RecommendationModel


def get_recommendation_model(request: Request) -> RecommendationModel:

    model = getattr(
        request.app.state,
        "recommendation_model",
        None
    )

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Recommendation model is not available"
        )

    if not model.catalog_ready:
        raise HTTPException(
            status_code=503,
            detail="Product recommendation catalog is temporarily unavailable"
        )

    return model

def get_ready_recommendation_model(
    request: Request,
    db: Session = Depends(get_db),
) -> RecommendationModel:

    model = get_recommendation_model(request)

    if not model.catalog_ready:
        with model.catalog_refresh_lock:
            # Another request may already have recovered the catalog
            if not model.catalog_ready:
                try:
                    model.refresh_product_catalog(db)
                except Exception:
                    raise HTTPException(
                        status_code=503,
                        detail="Product recommendation catalog is temporarily unavailable"
                    )

    return model

