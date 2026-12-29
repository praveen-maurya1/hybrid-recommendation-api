
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi.encoders import jsonable_encoder
from app.database import get_db
from app.repositories import product_repository
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
)
from app.services.product_service import CatalogSyncError
from fastapi import Query
from app.services import product_service
from app.dependencies import get_recommendation_model
from app.ml.model_loader import RecommendationModel

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    try:
        product = product_service.create_product_service(
            db,
            payload.model_dump(),model,
        )

        return {
            "success": True,
            "message": "Product created successfully",
            "data": jsonable_encoder(dict(product)),
        }
    except CatalogSyncError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Product already exists or violates a database constraint",
        )


@router.get("")
def get_products(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = product_repository.get_products_paginated(
        db, page, limit,
    )

    total = result["total"]

    return {
        "success": True,
        "message": "Products fetched successfully",
        "data": jsonable_encoder(result["items"]),
        "pagination": {
            "page": page,
            "limit": limit,
            "total_products": total,
            "total_pages": (total + limit - 1) // limit
        }
    }

@router.get("/{product_key}")
def get_product(
    product_key: str,
    db: Session = Depends(get_db),
):
    product = product_repository.get_product_by_key(
        db,
        product_key,
    )

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return {
        "success": True,
        "message": "Product fetched successfully",
        "data": jsonable_encoder(dict(product)),
    }


@router.patch("/{product_key}")
def update_product(
    product_key: str,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    try:
        update_data = payload.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="At least one field is required for update"
            )
        product = product_service.update_product_service(
            db, product_key, update_data,model,
        )

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found",
            )

        return {
            "success": True,
            "message": "Product updated successfully",
            "data": jsonable_encoder(dict(product)),
        }
    except CatalogSyncError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Product update violates a database constraint",
        )


@router.delete("/{product_key}")
def delete_product(
    product_key: str,
    db: Session = Depends(get_db),
    model: RecommendationModel = Depends(get_recommendation_model),
):
    try:
        product = product_service.delete_product_service(
            db,
            product_key,model,
        )

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found",
            )

        return {
            "success": True,
            "message": "Product deleted successfully",
            "data": jsonable_encoder(dict(product)),
        }
    except CatalogSyncError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Product cannot be deleted because it is referenced by other records",
        )
