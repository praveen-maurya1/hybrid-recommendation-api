
from app.ml.model_loader import recommendation_model

from app.ml.collaborative import (
    collaborative_recommendation_system
)


# Load model artifacts
recommendation_model.load()


# Test user
target_user_id = 317


# Generate recommendations
result = collaborative_recommendation_system(
    model=recommendation_model,
    target_user_id=target_user_id,
    top_n=10,
    min_similarity=0.0
)


print("\nCollaborative Recommendations:\n")

if result.empty:
    print("No recommendations available.")

else:
    print(
        result[
            [
                "ProductKey",
                "Name",
                "Brand",
                "CollaborativeScore",
                "SimilarUserSupport",
                "RecommendationType"
            ]
        ]
    )

print("\nTotal recommendations:", len(result))
