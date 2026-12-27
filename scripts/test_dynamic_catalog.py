from app.database import SessionLocal
from app.ml.model_loader import recommendation_model


def test_dynamic_catalog():
    recommendation_model.load()

    db = SessionLocal()

    try:
        recommendation_model.load_product_catalog(db)

        print("\n--- Dynamic Catalog Test ---")
        print("Products:", len(recommendation_model.product_catalog))
        print(
            "TF-IDF Matrix:",
            recommendation_model.tfidf_matrix_catalog.shape
        )

        print("\nSample Products:")
        print(
            recommendation_model.product_catalog[
                ["product_key", "name", "brand"]
            ].head()
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_dynamic_catalog()