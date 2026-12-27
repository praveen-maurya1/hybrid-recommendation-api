
from fastapi import Request, HTTPException

from app.ml.model_loader import RecommendationModel


def get_recommendation_model(
    request: Request
) -> RecommendationModel:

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

    return model
