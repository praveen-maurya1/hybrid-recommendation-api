def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Hybrid Recommendation API is running"

def test_global_exception_handler(client):
    from unittest.mock import patch

    with patch("app.main.logger.info", side_effect=Exception("Sensitive internal error")):
        response = client.get("/")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error"
    }
    assert "Sensitive internal error" not in response.text