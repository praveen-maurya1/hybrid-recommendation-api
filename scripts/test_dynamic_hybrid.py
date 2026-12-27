from app.ml.model_loader import recommendation_model
from app.ml.dynamic_hybrid import dynamic_hybrid_recommendation_system
from app.database import SessionLocal


def test_dynamic_hybrid():

    recommendation_model.load()

    db = SessionLocal()

    try:
        recommendation_model.load_product_catalog(db)

        result = dynamic_hybrid_recommendation_system(
            model=recommendation_model,
            target_user_id=3233,
            item_name="$6 Mail-In Rebate Available Braun Epilator Silk-epil 3-270 with Bikini Trimmer and 3 Extras",
            top_n=10,
            content_weight=0.5,
            max_per_brand=2
        )

        print("\nDynamic Hybrid Recommendations:")
        print(
            result[
                [
                    "ProductKey",
                    "Name",
                    "Brand",
                    "ContentScore",
                    "CollaborativeScore",
                    "HybridScore"
                ]
            ].to_string(index=False)
        )

        print("\nTotal recommendations:", len(result))

        print(
            "\nMaximum products per brand:",
            result["Brand"].value_counts().max()
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_dynamic_hybrid()