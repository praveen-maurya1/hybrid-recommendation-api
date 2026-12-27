
def test_content_empty_product_name(client):
    response = client.post(
        "/api/v1/recommend/content",
        json={"item_name": "", "top_n": 10}
    )

    assert response.status_code == 422


def test_content_product_not_found(client):
    response = client.post(
        "/api/v1/recommend/content",
        json={
            "item_name": "This Product Does Not Exist XYZ 123",
            "top_n": 10
        }
    )

    assert response.status_code == 404


def test_collaborative_invalid_user_id(client):
    response = client.post(
        "/api/v1/recommend/collaborative",
        json={
            "user_id": -1,
            "top_n": 10,
            "min_similarity": 0.0
        }
    )

    assert response.status_code == 422


def test_collaborative_unknown_user(client):
    response = client.post(
        "/api/v1/recommend/collaborative",
        json={
            "user_id": 999999999,
            "top_n": 10,
            "min_similarity": 0.0
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_results"] == 0
    assert data["recommendations"] == []


def test_hybrid_recommendations(client):
    response = client.post(
        "/api/v1/recommend/hybrid",
        json={
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 0.5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recommendation_type"] == "hybrid"
    assert data["user_id"] == 317
    assert data["total_results"] > 0
    assert len(data["recommendations"]) <= 10


def test_hybrid_response_structure(client):
    response = client.post(
        "/api/v1/recommend/hybrid",
        json={
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 0.5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "user_id",
        "item_name",
        "recommendation_type",
        "total_results",
        "recommendations"
    }

    for product in data["recommendations"]:
        assert set(product.keys()) == {
            "product_key",
            "name",
            "brand",
            "category",
            "description",
            "image_url",
            "score",
            "source"
        }

def test_content_recommendations(client):
    response = client.post(
        "/api/v1/recommend/content",
        json={
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recommendation_type"] == "content"
    assert data["item_name"] == "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful"
    assert data["total_results"] > 0
    assert len(data["recommendations"]) <= 10

def test_collaborative_recommendations(client):
    response = client.post(
        "/api/v1/recommend/collaborative",
        json={
            "user_id": 317,
            "top_n": 10,
            "min_similarity": 0.0
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recommendation_type"] == "collaborative"
    assert data["user_id"] == 317
    assert data["total_results"] > 0
    assert len(data["recommendations"]) <= 10

    for product in data["recommendations"]:
        assert product["source"] == "Popularity Fallback"


def test_hybrid_invalid_content_weight(client):
    response = client.post(
        "/api/v1/recommend/hybrid",
        json={
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 1.5
        }
    )

    assert response.status_code == 422


def test_dynamic_content_recommendations(client):
    response = client.post(
        "/api/v1/recommend/content/dynamic",
        json={
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recommendation_type"] == "content"
    assert data["total_results"] > 0
    assert len(data["recommendations"]) <= 10


def test_dynamic_content_product_not_found(client):
    response = client.post(
        "/api/v1/recommend/content/dynamic",
        json={
            "item_name": "This Product Does Not Exist XYZ 123",
            "top_n": 10
        }
    )

    assert response.status_code == 404


def test_dynamic_hybrid_recommendations(client):
    response = client.post(
        "/api/v1/recommend/hybrid/dynamic",
        json={
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 0.5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recommendation_type"] == "hybrid"
    assert data["user_id"] == 317
    assert data["total_results"] > 0
    assert len(data["recommendations"]) <= 10


def test_dynamic_hybrid_invalid_content_weight(client):
    response = client.post(
        "/api/v1/recommend/hybrid/dynamic",
        json={
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 1.5
        }
    )

    assert response.status_code == 422