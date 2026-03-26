import pytest

from src.v1.resources.svc_users.schemas.requests import (
    CreateSvcUserRequest,
    DeleteSvcUserRequest,
)


@pytest.fixture
def valid_create_svc_user_request(valid_create_svc_user_specs, valid_metadata):
    return CreateSvcUserRequest(
        metadata=valid_metadata, spec=valid_create_svc_user_specs
    )


@pytest.fixture
def invalid_create_svc_user_request(
    invalid_create_svc_user_specs, valid_metadata
):
    return CreateSvcUserRequest(
        metadata=valid_metadata, spec=invalid_create_svc_user_specs
    )


@pytest.fixture
def valid_remove_svc_user_request(valid_remove_svc_user_specs, valid_metadata):
    return DeleteSvcUserRequest(
        metadata=valid_metadata, spec=valid_remove_svc_user_specs
    )


@pytest.fixture
def invalid_remove_svc_user_request(
    invalid_remove_svc_user_specs, valid_metadata
):
    return DeleteSvcUserRequest(
        metadata=valid_metadata, spec=invalid_remove_svc_user_specs
    )
