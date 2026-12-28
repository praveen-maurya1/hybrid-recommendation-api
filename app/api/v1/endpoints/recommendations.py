from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.rate_limiter import limiter
from app.dependencies import get_recommendation_model
from app.ml.model_loader import RecommendationModel
from app.database import get_db

from app.schemas.recommendation import (
    ContentRecommendationRequest,
    CollaborativeRecommendationRequest,
    HybridRecommendationRequest,
    RecommendationResponse,
    DynamicHybridRecommendationRequest,
)

from app.services.recommendation_service import (
    get_content_recommendations,
    get_collaborative_recommendations,
    get_hybrid_recommendations,
    get_dynamic_content_recommendations,
    get_dynamic_hybrid_recommendations,
)

router = APIRouter(prefix="/recommend", tags=["Recommendations"])


@router.post("/content", response_model=RecommendationResponse)
@limiter.limit("60/minute")
def recommend_content(
    request: Request,
    response: Response,
    payload: ContentRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_content_recommendations(
        model=model,
        item_name=payload.item_name,
        top_n=payload.top_n
    )


@router.post("/collaborative", response_model=RecommendationResponse)
@limiter.limit("60/minute")
def recommend_collaborative(
    request: Request,
    response: Response,
    payload: CollaborativeRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_collaborative_recommendations(
        model=model,
        user_id=payload.user_id,
        top_n=payload.top_n,
        min_similarity=payload.min_similarity,
    )


@router.post("/hybrid", response_model=RecommendationResponse)
@limiter.limit("60/minute")
def recommend_hybrid(
    request: Request,
    response: Response,
    payload: HybridRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_hybrid_recommendations(
        model=model,
        user_id=payload.user_id,
        item_name=payload.item_name,
        top_n=payload.top_n,
        content_weight=payload.content_weight,
    )

@router.post(
    "/content/dynamic",
    response_model=RecommendationResponse,
    tags=["Dynamic Recommendations"],
)
@limiter.limit("60/minute")
def recommend_dynamic_content(
    request: Request,
    response: Response,
    payload: ContentRecommendationRequest,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_dynamic_content_recommendations(
        model=model,
        db=db,
        item_name=payload.item_name,
        top_n=payload.top_n,
    )


@router.post(
    "/hybrid/dynamic",
    response_model=RecommendationResponse,
    tags=["Dynamic Recommendations"],
)
@limiter.limit("60/minute")
def recommend_dynamic_hybrid(
    request: Request,
    response: Response,
    payload: DynamicHybridRecommendationRequest,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_dynamic_hybrid_recommendations(
        model=model,
        db=db,
        user_id=payload.user_id,
        item_name=payload.item_name,
        top_n=payload.top_n,
        content_weight=payload.content_weight,
    )
