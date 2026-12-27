from fastapi import APIRouter, Depends

from app.dependencies import get_recommendation_model
from app.ml.model_loader import RecommendationModel

from app.database import get_db
from sqlalchemy.orm import Session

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
def recommend_content(
    request: ContentRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):

    return get_content_recommendations(
        model=model, item_name=request.item_name, top_n=request.top_n
    )


@router.post("/collaborative", response_model=RecommendationResponse)
def recommend_collaborative(
    request: CollaborativeRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):

    return get_collaborative_recommendations(
        model=model,
        user_id=request.user_id,
        top_n=request.top_n,
        min_similarity=request.min_similarity,
    )


@router.post("/hybrid", response_model=RecommendationResponse)
def recommend_hybrid(
    request: HybridRecommendationRequest,
    model: RecommendationModel = Depends(get_recommendation_model),
):

    return get_hybrid_recommendations(
        model=model,
        user_id=request.user_id,
        item_name=request.item_name,
        top_n=request.top_n,
        content_weight=request.content_weight,
    )


@router.post(
    "/content/dynamic",
    response_model=RecommendationResponse,
    tags=["Dynamic Recommendations"],
)
def recommend_dynamic_content(
    request: ContentRecommendationRequest,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_dynamic_content_recommendations(
        model=model,
        db=db,
        item_name=request.item_name,
        top_n=request.top_n,
    )


@router.post(
    "/hybrid/dynamic",
    response_model=RecommendationResponse,
    tags=["Dynamic Recommendations"],
)
def recommend_dynamic_hybrid(
    request: DynamicHybridRecommendationRequest,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    return get_dynamic_hybrid_recommendations(
        model=model,
        db=db,
        user_id=request.user_id,
        item_name=request.item_name,
        top_n=request.top_n,
        content_weight=request.content_weight,
    )
