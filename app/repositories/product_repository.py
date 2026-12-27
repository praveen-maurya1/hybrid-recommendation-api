import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_all_products(db: Session) -> pd.DataFrame:
    query = text("""
        SELECT
            product_id,
            product_key,
            name,
            brand,
            category,
            description,
            image_url,
            tags,
            review_count
        FROM products
        ORDER BY product_id
    """)

    result = db.execute(query)

    return pd.DataFrame(
        result.mappings().all()
    )


def get_product_by_key(db: Session, product_key: str):
    query = text("""
        SELECT
            product_id,
            product_key,
            name,
            brand,
            category,
            description,
            image_url,
            tags,
            review_count
        FROM products
        WHERE product_key = :product_key
    """)

    result = db.execute(
        query,
        {"product_key": product_key}
    )

    return result.mappings().first()