
from app.ml.model_loader import recommendation_model
from app.ml.content_based import (
    content_based_recommendation_system
)


# Load model artifacts
recommendation_model.load()


# Test product
item_name = "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful"


# Generate recommendations
result = content_based_recommendation_system(
    model=recommendation_model,
    item_name=item_name,
    top_n=10
)


# Display results
print("\nContent-Based Recommendations:\n")

print(
    result[
        [
            "ProductKey",
            "Name",
            "Brand",
            "similarity_score",
            "CBFScore"
        ]
    ]
)

print("\nTotal recommendations:", len(result))
