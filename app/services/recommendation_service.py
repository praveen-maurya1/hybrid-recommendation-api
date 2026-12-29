import pandas as pd

from fastapi import HTTPException

# from app.ml.content_based import content_based_recommendation_system
from app.ml.content_based import (
    content_based_recommendation_system,
    dynamic_content_based_recommendation_system,
)
from app.ml.dynamic_hybrid import dynamic_hybrid_recommendation_system
from app.ml.collaborative import collaborative_recommendation_system

from app.ml.hybrid import hybrid_recommendation_system

from app.ml.model_loader import RecommendationModel

from app.schemas.recommendation import RecommendedProduct, RecommendationResponse

import logging

logger = logging.getLogger(__name__)


def clean_optional_string(value):
    if pd.isna(value):
        return None
    return str(value)


def build_recommendation_response(
    result: pd.DataFrame, recommendation_type: str, user_id=None, item_name=None
):

    if result.empty:
        recommendations = []

    else:
        recommendations = []

        score_column = {
            "content": "CBFScore",
            "collaborative": "CollaborativeScore",
            "hybrid": "HybridScore",
        }[recommendation_type]

        for row in result.to_dict(orient="records"):

            score = row.get(score_column, 0.0)

            recommendations.append(
                RecommendedProduct(
                    product_key=str(row["ProductKey"]),
                    name=str(row["Name"]),
                    brand=clean_optional_string(row.get("Brand")),
                    category=clean_optional_string(row.get("Category")),
                    description=clean_optional_string(row.get("Description")),
                    image_url=clean_optional_string(row.get("ImageURL")),
                    score=float(score) if pd.notna(score) else 0.0,
                    source=(
                        "Hybrid"
                        if recommendation_type == "hybrid"
                        else clean_optional_string(row.get("RecommendationType"))
                    ),
                )
            )

    return RecommendationResponse(
        user_id=user_id,
        item_name=item_name,
        recommendation_type=recommendation_type,
        total_results=len(recommendations),
        recommendations=recommendations,
    )


def get_content_recommendations(
    model: RecommendationModel, item_name: str, top_n: int = 10
):

    try:
        logger.info(
            "Content recommendation requested | item_name=%s | top_n=%s",
            item_name,
            top_n,
        )
        result = dynamic_content_based_recommendation_system(model, item_name, top_n)
        logger.info("Content recommendation completed | results=%s", len(result))
        return build_recommendation_response(result, "content", item_name=item_name)

    except ValueError as error:
        logger.warning(
            "Content recommendation failed | item_name=%s | error=%s",
            item_name,
            str(error),
        )
        raise HTTPException(status_code=404, detail=str(error))


def get_collaborative_recommendations(
    model: RecommendationModel,
    user_id: int,
    top_n: int = 10,
    min_similarity: float = 0.0,
):
    logger.info(
        "Collaborative recommendation requested | user_id=%s | top_n=%s", user_id, top_n
    )

    try:
        result = collaborative_recommendation_system(
            model, user_id, top_n, min_similarity
        )

        logger.info(
            "Collaborative recommendation completed | user_id=%s | results=%s",
            user_id,
            len(result),
        )

        return build_recommendation_response(result, "collaborative", user_id=user_id)

    except Exception:
        logger.exception("Collaborative recommendation failed | user_id=%s", user_id)
        raise


def get_hybrid_recommendations(
    model: RecommendationModel,
    user_id: int,
    item_name: str,
    top_n: int = 10,
    content_weight: float = 0.5,
):

    try:
        logger.info(
            "Hybrid recommendation requested | user_id=%s | item_name=%s | top_n=%s",
            user_id,
            item_name,
            top_n,
        )
        result = dynamic_hybrid_recommendation_system(
            model=model,
            target_user_id=user_id,
            item_name=item_name,
            top_n=top_n,
            content_weight=content_weight,
        )
        logger.info(
            "Hybrid recommendation completed | user_id=%s | results=%s",
            user_id,
            len(result),
        )
        return build_recommendation_response(
            result, "hybrid", user_id=user_id, item_name=item_name
        )

    except ValueError as error:
        logger.warning(
            "Hybrid recommendation failed | user_id=%s | item_name=%s | error=%s",
            user_id,
            item_name,
            str(error),
        )
        raise HTTPException(status_code=404, detail=str(error))

    except Exception:
        logger.exception(
            "Hybrid recommendation failed | user_id=%s | item_name=%s",
            user_id,
            item_name,
        )
        raise


def get_dynamic_content_recommendations(
    model: RecommendationModel,
    item_name: str,
    top_n: int = 10,
):
    try:
        logger.info(
            "Dynamic content recommendation requested | item_name=%s | top_n=%s",
            item_name,
            top_n,
        )

        # Fetch latest products from PostgreSQL
        # model.load_product_catalog(db)

        result = dynamic_content_based_recommendation_system(
            model=model,
            item_name=item_name,
            top_n=top_n,
        )

        logger.info(
            "Dynamic content recommendation completed | results=%s",
            len(result),
        )

        return build_recommendation_response(
            result,
            "content",
            item_name=item_name,
        )

    except ValueError as error:
        logger.warning(
            "Dynamic content recommendation failed | item_name=%s | error=%s",
            item_name,
            str(error),
        )
        raise HTTPException(status_code=404, detail=str(error))

    except Exception:
        logger.exception(
            "Dynamic content recommendation failed | item_name=%s",
            item_name,
        )
        raise


def get_dynamic_hybrid_recommendations(
    model: RecommendationModel,
    user_id: int,
    item_name: str,
    top_n: int = 10,
    content_weight: float = 0.5,
):
    try:
        logger.info(
            "Dynamic hybrid recommendation requested | "
            "user_id=%s | item_name=%s | top_n=%s",
            user_id,
            item_name,
            top_n,
        )

        result = dynamic_hybrid_recommendation_system(
            model=model,
            target_user_id=user_id,
            item_name=item_name,
            top_n=top_n,
            content_weight=content_weight,
        )

        logger.info(
            "Dynamic hybrid recommendation completed | results=%s",
            len(result),
        )

        return build_recommendation_response(
            result,
            "hybrid",
            user_id=user_id,
            item_name=item_name,
        )

    except ValueError as error:
        logger.warning(
            "Dynamic hybrid recommendation failed | "
            "user_id=%s | item_name=%s | error=%s",
            user_id,
            item_name,
            str(error),
        )
        raise HTTPException(status_code=404, detail=str(error))

    except Exception:
        logger.exception(
            "Dynamic hybrid recommendation failed | user_id=%s",
            user_id,
        )
        raise
