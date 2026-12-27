import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_all_ratings(db: Session) -> pd.DataFrame:
    query = text("""
        SELECT
            r.user_id AS "UserId",
            p.product_key AS "ProductKey",
            r.rating AS "Rating",
            p.name AS "Name",
            p.brand AS "Brand",
            p.category AS "Category",
            p.description AS "Description",
            p.image_url AS "ImageURL",
            p.tags AS "Tags"
        FROM ratings r
        INNER JOIN products p
            ON r.product_id = p.product_id
        ORDER BY r.rating_id
    """)

    result = db.execute(query)

    return pd.DataFrame(result.mappings().all())


def get_user_ratings(
    db: Session,
    user_id: int
) -> pd.DataFrame:

    query = text("""
        SELECT
            r.user_id AS "UserId",
            p.product_key AS "ProductKey",
            r.rating AS "Rating",
            p.name AS "Name",
            p.brand AS "Brand",
            p.category AS "Category",
            p.description AS "Description",
            p.image_url AS "ImageURL",
            p.tags AS "Tags"
        FROM ratings r
        INNER JOIN products p
            ON r.product_id = p.product_id
        WHERE r.user_id = :user_id
        ORDER BY r.rating_id
    """)

    result = db.execute(
        query,
        {"user_id": user_id}
    )

    return pd.DataFrame(result.mappings().all())