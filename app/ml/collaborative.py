
import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity


def collaborative_recommendation_system(
    model,
    target_user_id,
    top_n=10,
    min_similarity=0.0
):

    user_index = model.user_index
    item_columns = model.item_columns
    user_item_sparse = model.user_item_sparse
    rated = model.rated

    if target_user_id not in user_index:
        return pd.DataFrame()

    target_idx = user_index.get_loc(target_user_id)

    target_row = user_item_sparse[target_idx]

    target_rated = set(target_row.indices)

    similarities = cosine_similarity(
        target_row,
        user_item_sparse
    ).ravel()

    similarities[target_idx] = 0.0

    similar_user_indices = np.where(
        similarities > min_similarity
    )[0]

    item_scores = {}
    item_weights = {}
    item_support = {}

    for user_idx in similar_user_indices:

        similarity = similarities[user_idx]
        user_row = user_item_sparse[user_idx]

        for item_idx, rating in zip(
            user_row.indices,
            user_row.data
        ):

            if item_idx in target_rated:
                continue

            item_scores[item_idx] = (
                item_scores.get(item_idx, 0.0)
                + similarity * rating
            )

            item_weights[item_idx] = (
                item_weights.get(item_idx, 0.0)
                + similarity
            )

            item_support[item_idx] = (
                item_support.get(item_idx, 0) + 1
            )

    results = []

    for item_idx, weighted_score in item_scores.items():

        normalized_score = (
            weighted_score / item_weights[item_idx]
        )

        results.append({
            "ProductKey": item_columns[item_idx],
            "CollaborativeScore": normalized_score,
            "SimilarUserSupport": item_support[item_idx],
            "RecommendationType": "User-Based CF"
        })

    # Popularity fallback
    if not results:

        item_rating_sum = np.asarray(
            user_item_sparse.sum(axis=0)
        ).ravel()

        item_interaction_count = np.diff(
            user_item_sparse.tocsc().indptr
        )

        global_mean = rated["Rating"].mean()

        min_votes = 5

        for item_idx in range(user_item_sparse.shape[1]):

            if item_idx in target_rated:
                continue

            count = item_interaction_count[item_idx]

            if count == 0:
                continue

            avg_rating = item_rating_sum[item_idx] / count

            score = (
                (count / (count + min_votes)) * avg_rating
                + (min_votes / (count + min_votes)) * global_mean
            )

            results.append({
                "ProductKey": item_columns[item_idx],
                "CollaborativeScore": score,
                "SimilarUserSupport": 0,
                "RecommendationType": "Popularity Fallback"
            })

    recommendations = pd.DataFrame(results)

    if recommendations.empty:
        return recommendations

    recommendations = recommendations.sort_values(
        by=["CollaborativeScore", "SimilarUserSupport"],
        ascending=False
    )

    if top_n is not None:
        recommendations = recommendations.head(top_n)

    product_details = model.train_data.drop_duplicates(
        "ProductKey"
    )

    recommendations = recommendations.merge(
        product_details,
        on="ProductKey",
        how="left"
    )

    return recommendations.reset_index(drop=True)
