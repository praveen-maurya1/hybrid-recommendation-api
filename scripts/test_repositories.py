from app.database import SessionLocal

from app.repositories.product_repository import (
    get_all_products,
    get_product_by_key
)

from app.repositories.interaction_repository import (
    get_all_ratings,
    get_user_ratings
)


def test_repositories():
    db = SessionLocal()

    try:
        # Test products
        products = get_all_products(db)

        print("\n--- PRODUCTS ---")
        print("Total products:", len(products))
        print("Columns:", products.columns.tolist())

        # Test single product
        if not products.empty:
            product_key = products.iloc[0]["product_key"]

            product = get_product_by_key(
                db, product_key
            )

            print("Single product found:", product is not None)

        # Test all ratings
        ratings = get_all_ratings(db)

        print("\n--- RATINGS ---")
        print("Total ratings:", len(ratings))
        print("Columns:", ratings.columns.tolist())

        # Test individual user ratings
        if not ratings.empty:
            user_id = int(ratings.iloc[0]["UserId"])

            user_ratings = get_user_ratings(
                db, user_id
            )

            print("\n--- USER RATINGS ---")
            print("Test User ID:", user_id)
            print("User ratings:", len(user_ratings))

    except Exception as error:
        print("Repository test failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    test_repositories()