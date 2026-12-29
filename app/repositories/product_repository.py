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


def create_product(db: Session, product_data: dict):
    query = text("""
        INSERT INTO products (
            product_key,
            source_prod_id,
            name,
            brand,
            category,
            description,
            image_url,
            tags,
            review_count
        )
        VALUES (
            :product_key,
            :source_prod_id,
            :name,
            :brand,
            :category,
            :description,
            :image_url,
            :tags,
            :review_count
        )
        RETURNING *
    """)

    result = db.execute(query, product_data)

    return result.mappings().first()


def update_product(db: Session, product_key: str, update_data: dict):
    allowed_fields = {
        "source_prod_id",
        "name",
        "brand",
        "category",
        "description",
        "image_url",
        "tags",
        "review_count",
    }

    update_data = {
        key: value
        for key, value in update_data.items()
        if key in allowed_fields
    }

    if not update_data:
        return get_product_by_key(db, product_key)

    set_clause = ", ".join(
        f"{column} = :{column}"
        for column in update_data
    )

    query = text(f"""
        UPDATE products
        SET {set_clause}
        WHERE product_key = :current_product_key
        RETURNING *
    """)

    params = {
        **update_data,
        "current_product_key": product_key,
    }

    result = db.execute(query, params)

    return result.mappings().first()


def delete_product(db: Session, product_key: str):
    query = text("""
        DELETE FROM products
        WHERE product_key = :product_key
        RETURNING *
    """)

    result = db.execute(
        query,
        {"product_key": product_key}
    )

    return result.mappings().first()

def get_products_paginated(db: Session, page: int, limit: int):
    offset = (page - 1) * limit

    count_query = text("""
        SELECT COUNT(*) FROM products
    """)

    total = db.execute(count_query).scalar()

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
            review_count,
            created_at
        FROM products
        ORDER BY product_id
        LIMIT :limit OFFSET :offset
    """)

    result = db.execute(
        query,
        {"limit": limit, "offset": offset}
    )

    return {
        "items": [dict(row) for row in result.mappings().all()],
        "total": total
    }