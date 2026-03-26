import pytest

from src.v1.resources.svc_users.schemas.specs import (
    CreateSvcUserSpecs,
    DeleteSvcUserSpecs,
)
from tests.v1.computers.constants import TEST_COMPUTER_NAME, TEST_OU_NAME


@pytest.fixture
def valid_create_svc_user_specs():
    return CreateSvcUserSpecs(accountName="svc-ayala", OU="Ayala_Api", password="testpassword")


@pytest.fixture
def invalid_create_svc_user_specs():
    return CreateSvcUserSpecs.model_construct(
        computerName="ihateilaicohenihatetalshuclitzki", OU="Ayala_api1234"
    )


@pytest.fixture
def valid_remove_svc_user_specs():
    return DeleteSvcUserSpecs(accountName="svc-ayala")


@pytest.fixture
def invalid_remove_svc_user_specs():
    return DeleteSvcUserSpecs.model_construct(
        accountName="ihateilaicohenihatetalshuclitzki"
)
