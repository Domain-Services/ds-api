import pytest
from fastapi.testclient import TestClient
from t.schemas import MetadataRequest

from main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def valid_metadata():
    return MetadataRequest.model_construct(
        project="test",
        network="hori",
        region="telaviav",
        space="hr",
        island="aria",
        environment="prod",
    )
