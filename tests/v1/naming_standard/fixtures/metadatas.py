import pytest
from src.v1.naming_standard.schemas.metadatas import GeneratorMetadata


@pytest.fixture
def valid_generator_metadata():
    return GeneratorMetadata(
        environment="unclassified",
        project="unclassified",
        network="unclassified",
        region="unclassified",
        island="unclassified",
        space="unclassified",
    )


@pytest.fixture
def invalid_generator_metadata():
    return GeneratorMetadata.model_construct(
        environment="unclassified",
        project="unclassified",
        network="unclassified",
        region="unclassified",
        island="unclassified",
        space="unclassified",
    )