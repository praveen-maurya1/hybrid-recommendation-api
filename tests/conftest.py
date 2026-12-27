# import pytest
# from fastapi.testclient import TestClient

# from app.main import app


# @pytest.fixture(scope="session")
# def client():
#     with TestClient(app) as test_client:
#         yield test_client

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(
        app,
        raise_server_exceptions=False
    ) as test_client:
        yield test_client