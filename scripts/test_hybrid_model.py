
from app.ml.model_loader import recommendation_model

from app.ml.hybrid import (
    hybrid_recommendation_system
)


# Load model artifacts
recommendation_model.load()


# Test parameters
result = hybrid_recommendation_system(
    model=recommendation_model,
    target_user_id=317,
    item_name="COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
    top_n=10,
    content_weight=0.5,
    max_per_brand=2
)


print("\nHybrid Recommendations:\n")

if result.empty:
    print("No recommendations available.")

else:
    print(
        result[
            [
                "ProductKey",
                "Name",
                "Brand",
                "ContentScore",
                "CollaborativeScore",
                "HybridScore"
            ]
        ]
    )

print("\nTotal recommendations:", len(result))
