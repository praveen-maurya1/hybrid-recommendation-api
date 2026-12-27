
import pandas as pd

from app.ml.content_based import (
    content_based_recommendation_system
)

from app.ml.collaborative import (
    collaborative_recommendation_system
)


def hybrid_recommendation_system(
    model,
    target_user_id,
    item_name,
    top_n=10,
    content_weight=0.5,
    max_per_brand=2
):

    df = model.train_data

    collaborative_weight = 1 - content_weight

    # 1. Content-Based Recommendations
    content_reco = content_based_recommendation_system(
        model,
        item_name,
        top_n=None
    )

    if content_reco.empty:
        return pd.DataFrame()

    content_col = (
        "CBFScore"
        if "CBFScore" in content_reco.columns
        else "similarity_score"
    )

    content_scores = (
        content_reco
        .dropna(subset=["ProductKey"])
        .groupby("ProductKey", as_index=False)[content_col]
        .max()
        .rename(columns={content_col: "ContentScore"})
    )

    # 2. Collaborative Filtering
    collaborative_reco = collaborative_recommendation_system(
        model,
        target_user_id,
        top_n=None
    )

    if not collaborative_reco.empty:

        genuine_cf = collaborative_reco[
            collaborative_reco["RecommendationType"]
            == "User-Based CF"
        ]

        collab_scores = (
            genuine_cf
            .groupby("ProductKey", as_index=False)
            ["CollaborativeScore"]
            .max()
        )

    else:
        collab_scores = pd.DataFrame(
            columns=["ProductKey", "CollaborativeScore"]
        )

    # 3. Merge scores
    hybrid = content_scores.merge(
        collab_scores,
        on="ProductKey",
        how="left"
    )

    hybrid["CollaborativeScore"] = pd.to_numeric(
        hybrid["CollaborativeScore"],
        errors="coerce"
    ).fillna(0.0)

    # 4. Normalize Content Score
    content_max = hybrid["ContentScore"].max()

    if content_max > 0:
        hybrid["ContentScore"] /= content_max

    # 5. Normalize CF Score
    collab_max = hybrid["CollaborativeScore"].max()

    if collab_max > 0:
        hybrid["CollaborativeScore"] /= collab_max

    # 6. Hybrid Score
    hybrid["HybridScore"] = (
        content_weight * hybrid["ContentScore"]
        + collaborative_weight * hybrid["CollaborativeScore"]
    )

    # 7. Product details
    product_details = df.drop_duplicates("ProductKey")

    result = hybrid.merge(
        product_details,
        on="ProductKey",
        how="left"
    )

    # 8. Remove invalid products and duplicate keys
    result = (
        result
        .dropna(subset=["Name", "ProductKey"])
        .drop_duplicates(subset=["ProductKey"])
    )

    # 9. Brand diversity
    result["_brand"] = (
        result["Brand"]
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

    # 10. Final ranking
    result = result.sort_values(
        "HybridScore",
        ascending=False
    ).head(top_n)

    return (
        result
        .drop(columns=["_brand"])
        .reset_index(drop=True)
    )
