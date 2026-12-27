from app.database import SessionLocal
from app.repositories.product_repository import get_all_products
from app.ml.model_loader import recommendation_model


def check_product_key_sync():

    recommendation_model.load()

    db = SessionLocal()

    try:
        db_products = get_all_products(db)

        db_keys = set(
            db_products["product_key"].dropna()
        )

        model_keys = set(
            recommendation_model.train_data["ProductKey"].dropna()
        )

        db_only = db_keys - model_keys
        model_only = model_keys - db_keys

        print("Database unique products:", len(db_keys))
        print("Model unique products:", len(model_keys))
        print("Database-only products:", len(db_only))
        print("Model-only products:", len(model_only))

        print("\nDatabase-only examples:", list(db_only)[:5])
        print("Model-only examples:", list(model_only)[:5])

    finally:
        db.close()


if __name__ == "__main__":
    check_product_key_sync()
    