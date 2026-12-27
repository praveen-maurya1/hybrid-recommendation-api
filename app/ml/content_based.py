
import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import linear_kernel


generic_categories = {
    "beauty", "premium", "brands", "brand",
    "shop", "household", "essentials"
}


def extract_category_tokens(category):

    if not isinstance(category, str):
        return set()

    tokens = {
        x.strip().lower()
        for x in category.split(",")
        if x.strip()
    }

    return tokens - generic_categories


def content_based_recommendation_system(
    model,
    item_name,
    top_n=10
):

    df = model.train_data
    tfidf_matrix_content = model.tfidf_matrix_content

    item_positions = np.where(
        df["Name"].fillna("").astype(str)
        .str.strip().str.lower().values
        == str(item_name).strip().lower()
    )[0]

    if len(item_positions) == 0:
        raise ValueError("Product not found")

    item_index = item_positions[0]

    query_category = extract_category_tokens(
        df.iloc[item_index]["Category"]
    )

    category_tokens = [
        extract_category_tokens(category)
        for category in df["Category"]
    ]

    priorities = []

    for i, categories in enumerate(category_tokens):

        if i == item_index:
            priorities.append(-1)
            continue

        common = query_category.intersection(categories)

        if not common:
            priorities.append(0)

        elif query_category == categories:
            priorities.append(3)

        elif len(common) >= 2:
            priorities.append(2)

        else:
            priorities.append(1)

    priorities = np.array(priorities)

    candidate_positions = np.where(priorities >= 0)[0]

    scores = linear_kernel(
        tfidf_matrix_content[item_index],
        tfidf_matrix_content[candidate_positions]
    ).ravel()

    recommendations = df.iloc[candidate_positions].copy()

    recommendations["similarity_score"] = scores

    recommendations["category_priority"] = (
        priorities[candidate_positions]
    )

    recommendations = recommendations.sort_values(
        ["category_priority", "similarity_score"],
        ascending=[False, False]
    )

    if top_n is not None:
        recommendations = recommendations.head(top_n)

    recommendations["CategoryScore"] = (
        recommendations["category_priority"] / 3
    )

    recommendations["CBFScore"] = (
        0.15 * recommendations["CategoryScore"]
        + 0.85 * recommendations["similarity_score"]
    )

    recommendations = recommendations.sort_values(
        "CBFScore",
        ascending=False
    )

    recommendations = recommendations.groupby(
        "Brand",
        group_keys=False
    ).head(2)

    if top_n is not None:
        recommendations = recommendations.head(top_n)

    return recommendations


def dynamic_content_based_recommendation_system(
    model, item_name, top_n=10
):
    df = model.product_catalog
    tfidf_matrix = model.tfidf_matrix_catalog

    if df is None or tfidf_matrix is None:
        raise ValueError("Dynamic product catalog is not loaded")

    item_positions = np.where(
        df["name"].fillna("").astype(str)
        .str.strip().str.lower().values
        == str(item_name).strip().lower()
    )[0]

    if len(item_positions) == 0:
        raise ValueError("Product not found")

    item_index = item_positions[0]

    query_category = extract_category_tokens(
        df.iloc[item_index]["category"]
    )

    category_tokens = [
        extract_category_tokens(category)
        for category in df["category"]
    ]

    priorities = []

    for i, categories in enumerate(category_tokens):
        if i == item_index:
            priorities.append(-1)
            continue

        common = query_category.intersection(categories)

        if not common:
            priorities.append(0)
        elif query_category == categories:
            priorities.append(3)
        elif len(common) >= 2:
            priorities.append(2)
        else:
            priorities.append(1)

    priorities = np.array(priorities)
    candidate_positions = np.where(priorities >= 0)[0]

    scores = linear_kernel(
        tfidf_matrix[item_index],
        tfidf_matrix[candidate_positions]
    ).ravel()

    recommendations = df.iloc[candidate_positions].copy()

    recommendations["ProductKey"] = recommendations["product_key"]
    recommendations["Name"] = recommendations["name"]
    recommendations["Brand"] = recommendations["brand"]
    recommendations["Category"] = recommendations["category"]
    recommendations["Description"] = recommendations["description"]
    recommendations["ImageURL"] = recommendations["image_url"]

    recommendations["similarity_score"] = scores
    recommendations["category_priority"] = priorities[candidate_positions]
    recommendations = recommendations.sort_values(
        ["category_priority", "similarity_score"],
        ascending=[False, False]
    )

    if top_n is not None:
        recommendations = recommendations.head(top_n)

    recommendations["CategoryScore"] = (
        recommendations["category_priority"] / 3
    )

    recommendations["CBFScore"] = (
        0.15 * recommendations["CategoryScore"]
        + 0.85 * recommendations["similarity_score"]
    )

    recommendations = recommendations.sort_values(
        "CBFScore", ascending=False
    )

    recommendations = recommendations.groupby(
        "Brand", group_keys=False
    ).head(2)

    if top_n is not None:
        recommendations = recommendations.head(top_n)
        
    recommendations["RecommendationType"] = "Content-Based"

    return recommendations.reset_index(drop=True)