from sqlalchemy import text

from app.database import SessionLocal
from app.ml.model_loader import recommendation_model
from app.ml.content_based import dynamic_content_based_recommendation_system


def test_dynamic_product_insert():
    recommendation_model.load()

    db = SessionLocal()

    try:
        recommendation_model.load_product_catalog(db)

        # Existing product se category aur tags lena
        source = recommendation_model.product_catalog.iloc[0]

        test_name = "Dynamic Test Epilator Product"
        test_brand = "dynamic_test_brand"

        product_key = f"{test_name.strip().lower()} | " f"{test_brand.strip().lower()}"

        # Temporary product insert
        db.execute(
            text("""
                INSERT INTO products (
                    product_key,
                    name,
                    brand,
                    category,
                    description,
                    tags
                )
                VALUES (
                    :product_key,
                    :name,
                    :brand,
                    :category,
                    :description,
                    :tags
                )
            """),
            {
                "product_key": product_key,
                "name": test_name,
                "brand": test_brand,
                "category": source["category"],
                "description": "Temporary dynamic catalog test product",
                "tags": source["tags"],
            },
        )

        db.flush()

        # Database se catalog dobara load
        recommendation_model.load_product_catalog(db)

        catalog = recommendation_model.product_catalog

        assert product_key in set(catalog["product_key"])

        # New product ka recommendation candidate test
        result = dynamic_content_based_recommendation_system(
            model=recommendation_model, item_name=source["name"], top_n=None
        )

        assert product_key in set(result["ProductKey"])

        print("New product found in catalog!")
        print("New product found in CBF recommendations!")
        print("Updated catalog size:", len(catalog))
        print("Updated TF-IDF shape:", recommendation_model.tfidf_matrix_catalog.shape)

    finally:
        # Temporary insertion permanently save nahi hogi
        db.rollback()

        # Memory catalog ko bhi original state mein restore karo
        recommendation_model.load_product_catalog(db)

        db.close()


if __name__ == "__main__":
    test_dynamic_product_insert()
