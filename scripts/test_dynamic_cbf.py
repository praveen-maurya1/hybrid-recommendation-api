from app.database import SessionLocal
from app.ml.model_loader import recommendation_model
from app.ml.content_based import (
    dynamic_content_based_recommendation_system
)


def test_dynamic_cbf():
    recommendation_model.load()

    db = SessionLocal()

    try:
        recommendation_model.load_product_catalog(db)

        product_name = recommendation_model.product_catalog.iloc[0]["name"]

        result = dynamic_content_based_recommendation_system(
            model=recommendation_model,
            item_name=product_name,
            top_n=10
        )

        print("\n--- Dynamic CBF Test ---")
        print("Input Product:", product_name)
        print("Recommendations:", len(result))

        print(
            result[
                ["ProductKey", "Name", "Brand", "CBFScore"]
            ].to_string(index=False)
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_dynamic_cbf()