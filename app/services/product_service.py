
import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories import product_repository

class CatalogSyncError(Exception):
    """Raised when a committed product change cannot sync the ML catalog."""
    pass
logger = logging.getLogger(__name__)


def create_product_service(db: Session, product_data: dict,model):
    try:
        product = product_repository.create_product(db, product_data)

        db.commit()
        try:
            model.refresh_product_catalog(db)
        except Exception as exc:
            logger.exception("Product created but catalog synchronization failed")
            raise CatalogSyncError(
                "Product was created, but recommendation catalog synchronization failed"
            ) from exc
        return product

    except IntegrityError:
        db.rollback()
        logger.exception("Product creation failed due to database constraint")
        raise

    except CatalogSyncError:
        raise

    except Exception:
        db.rollback()
        logger.exception("Product creation failed")
        raise


def update_product_service(
    db: Session,
    product_key: str,
    update_data: dict,
    model
):
    try:
        product = product_repository.update_product(
            db, product_key, update_data
        )

        if product is None:
            db.rollback()
            return None

        db.commit()

        try:
            model.refresh_product_catalog(db)
        except Exception as exc:
            logger.exception("Product updated but catalog synchronization failed")
            raise CatalogSyncError(
                "Product was updated, but recommendation catalog synchronization failed"
            ) from exc

        return product

    except IntegrityError:
        db.rollback()
        logger.exception("Product update failed due to database constraint")
        raise
    except CatalogSyncError:
        raise
    except Exception:
        db.rollback()
        logger.exception("Product update failed")
        raise


def delete_product_service(db: Session, product_key: str,model):
    try:
        product = product_repository.delete_product(db, product_key)

        if product is None:
            db.rollback()
            return None
        db.commit()

        try:
            model.refresh_product_catalog(db)
        except Exception as exc:
            logger.exception("Product deleted but catalog synchronization failed")
            raise CatalogSyncError(
                "Product was deleted, but recommendation catalog synchronization failed"
            ) from exc

        return product
    except IntegrityError:
        db.rollback()
        logger.exception("Product deletion failed due to database constraint")
        raise
    except CatalogSyncError:
        raise
    except Exception:
        db.rollback()
        logger.exception("Product deletion failed")
        raise
