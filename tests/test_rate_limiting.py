
import pytest

from app.core.rate_limiter import limiter


RATE_LIMIT_CASES = [
    (
        "/api/v1/recommend/content",
        {
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
        },
    ),
    (
        "/api/v1/recommend/collaborative",
        {
            "user_id": 317,
            "top_n": 10,
            "min_similarity": 0.0,
        },
    ),
    (
        "/api/v1/recommend/hybrid",
        {
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 0.5,
        },
    ),
    (
        "/api/v1/recommend/content/dynamic",
        {
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
        },
    ),
    (
        "/api/v1/recommend/hybrid/dynamic",
        {
            "user_id": 317,
            "item_name": "COVERGIRL Melting Pout Liquid Lipstick, 105 Gel-Ful",
            "top_n": 10,
            "content_weight": 0.5,
        },
    ),
]


@pytest.mark.parametrize("endpoint,payload", RATE_LIMIT_CASES)
def test_recommendation_endpoint_rate_limit(endpoint, payload, client):
    limiter.reset()

    try:
        response = None
        status_codes = []

        for _ in range(61):
            response = client.post(endpoint, json=payload)
            status_codes.append(response.status_code)

        assert status_codes.count(429) == 1
        assert status_codes[-1] == 429

        assert response.headers["X-RateLimit-Limit"] == "60"
        assert response.headers["X-RateLimit-Remaining"] == "0"

    finally:
        limiter.reset()


def test_health_endpoint_exempt_from_rate_limit(client):
    limiter.reset()

    try:
        status_codes = []

        for _ in range(65):
            response = client.get("/api/v1/health")
            status_codes.append(response.status_code)

        assert all(status == 200 for status in status_codes)

    finally:
        limiter.reset()
