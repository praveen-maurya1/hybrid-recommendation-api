import pandas as pd

from app.ml.content_based import (
    dynamic_content_based_recommendation_system
)
from app.ml.collaborative import (
    collaborative_recommendation_system
)


def dynamic_hybrid_recommendation_system(
    model,
    target_user_id,
    item_name,
    top_n=10,
    content_weight=0.5,
    max_per_brand=2
):
    collaborative_weight = 1 - content_weight

    # Dynamic Content-Based recommendations
    content_reco = dynamic_content_based_recommendation_system(
        model,
        item_name,
        top_n=None
    )

    if content_reco.empty:
        return pd.DataFrame()

    content_scores = (
        content_reco
        .dropna(subset=["ProductKey"])
        .groupby("ProductKey", as_index=False)["CBFScore"]
        .max()
        .rename(columns={"CBFScore": "ContentScore"})
    )

    # Existing Collaborative Filtering (frozen)
    collaborative_reco = collaborative_recommendation_system(
        model,
        target_user_id,
        top_n=None
    )

    if not collaborative_reco.empty:
        genuine_cf = collaborative_reco[
            collaborative_reco["RecommendationType"] == "User-Based CF"
        ]

        collab_scores = (
            genuine_cf
            .groupby("ProductKey", as_index=False)["CollaborativeScore"]
            .max()
        )
    else:
        collab_scores = pd.DataFrame(
            columns=["ProductKey", "CollaborativeScore"]
        )

    # Merge CBF and CF scores
    hybrid = content_scores.merge(
        collab_scores,
        on="ProductKey",
        how="left"
    )

    hybrid["CollaborativeScore"] = (
        hybrid["CollaborativeScore"].fillna(0.0)
    )

    # Normalize scores
    content_max = hybrid["ContentScore"].max()
    if content_max > 0:
        hybrid["ContentScore"] /= content_max

    collab_max = hybrid["CollaborativeScore"].max()
    if collab_max > 0:
        hybrid["CollaborativeScore"] /= collab_max

    # 50:50 Hybrid score
    hybrid["HybridScore"] = (
        content_weight * hybrid["ContentScore"]
        + collaborative_weight * hybrid["CollaborativeScore"]
    )

    # Fetch product details from dynamic catalog
    product_details = model.product_catalog.drop_duplicates(
        "product_key"
    ).copy()

    product_details["ProductKey"] = product_details["product_key"]

    result = hybrid.merge(
        product_details,
        on="ProductKey",
        how="left"
    )

    result = result.dropna(
        subset=["name", "ProductKey"]
    ).drop_duplicates(
        subset=["ProductKey"]
    )

    result["_brand"] = (
        result["brand"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    result = result.sort_values(
        "HybridScore",
        ascending=False
    )

    result = (
        result.groupby("_brand", group_keys=False)
        .head(max_per_brand)
    )

    result = result.sort_values(
        "HybridScore",
        ascending=False
    ).head(top_n)

    # Map DB column names to response-compatible names
    result["Name"] = result["name"]
    result["Brand"] = result["brand"]
    result["Category"] = result["category"]
    result["Description"] = result["description"]
    result["ImageURL"] = result["image_url"]

    return result.drop(
        columns=["_brand"]
    ).reset_index(drop=True)