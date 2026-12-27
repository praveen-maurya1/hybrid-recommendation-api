from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class ContentRecommendationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    item_name: str = Field(
        ..., min_length=1, description="Product name for content-based recommendations"
    )

    top_n: int = Field(default=10, ge=1, le=50)


class CollaborativeRecommendationRequest(BaseModel):
    user_id: int = Field(..., gt=0, description="Target user ID")

    top_n: int = Field(default=10, ge=1, le=50)

    min_similarity: float = Field(default=0.0, ge=0.0, le=1.0)


class HybridRecommendationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    user_id: int = Field(..., gt=0)

    item_name: str = Field(..., min_length=1)

    top_n: int = Field(default=10, ge=1, le=50)

    content_weight: float = Field(default=0.5, ge=0.0, le=1.0)


# class RecommendedProduct(BaseModel):
#     product_key: str
#     name: str
#     brand: Optional[str] = None
#     category: Optional[str] = None
#     description: Optional[str] = None
#     image_url: Optional[str] = None
#     score: float


class RecommendedProduct(BaseModel):
    product_key: str
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    score: float
    source: Optional[str] = None


class RecommendationResponse(BaseModel):
    user_id: Optional[int] = None
    item_name: Optional[str] = None
    recommendation_type: str
    total_results: int
    recommendations: list[RecommendedProduct]

class DynamicHybridRecommendationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    user_id: int = Field(..., gt=0)
    item_name: str = Field(..., min_length=1)
    top_n: int = Field(default=10, ge=1, le=50)
    content_weight: float = Field(default=0.5, ge=0.0, le=1.0)