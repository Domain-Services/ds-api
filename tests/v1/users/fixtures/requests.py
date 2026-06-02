import pytest

from src.v1.resources.users.schemas.requests import (
    CreateUserRequest,
    DeleteUserRequest,
    DisableUserRequest,
    EnableUserRequest,
    ResetUserPasswordRequest,
    UnlockUserRequest,
)


@pytest.fixture
def valid_create_user_request(valid_create_user_specs, valid_metadata):
    return CreateUserRequest(metadata=valid_metadata, spec=valid_create_user_specs)


@pytest.fixture
def invalid_create_user_request(invalid_create_user_specs, valid_metadata):
    return CreateUserRequest(metadata=valid_metadata, spec=invalid_create_user_specs)


@pytest.fixture
def valid_delete_user_request(valid_delete_user_specs, valid_metadata):
    return DeleteUserRequest(metadata=valid_metadata, spec=valid_delete_user_specs)


@pytest.fixture
def invalid_delete_user_request(invalid_delete_user_specs, valid_metadata):
    return DeleteUserRequest(metadata=valid_metadata, spec=invalid_delete_user_specs)


@pytest.fixture
def valid_unlock_user_request(valid_unlock_user_specs, valid_metadata):
    return UnlockUserRequest(metadata=valid_metadata, spec=valid_unlock_user_specs)


@pytest.fixture
def invalid_unlock_user_request(invalid_unlock_user_specs, valid_metadata):
    return UnlockUserRequest(metadata=valid_metadata, spec=invalid_unlock_user_specs)


@pytest.fixture
def valid_enable_user_request(valid_enable_user_specs, valid_metadata):
    return EnableUserRequest(metadata=valid_metadata, spec=valid_enable_user_specs)


@pytest.fixture
def invalid_enable_user_request(invalid_enable_user_specs, valid_metadata):
    return EnableUserRequest(metadata=valid_metadata, spec=invalid_enable_user_specs)


@pytest.fixture
def valid_disable_user_request(valid_disable_user_specs, valid_metadata):
    return DisableUserRequest(metadata=valid_metadata, spec=valid_disable_user_specs)


@pytest.fixture
def invalid_disable_user_request(invalid_disable_user_specs, valid_metadata):
    return DisableUserRequest(metadata=valid_metadata, spec=invalid_disable_user_specs)


@pytest.fixture
def valid_reset_user_password_request(valid_reset_user_password_specs, valid_metadata):
    return ResetUserPasswordRequest(
        metadata=valid_metadata, spec=valid_reset_user_password_specs
    )


@pytest.fixture
def invalid_reset_user_password_request(
    invalid_reset_user_password_specs, valid_metadata
):
    return ResetUserPasswordRequest(
        metadata=valid_metadata, spec=invalid_reset_user_password_specs
    )


@pytest.fixture
def invalid_charset_create_user_request(
    invalid_charset_create_user_specs, valid_metadata
):
    return CreateUserRequest(
        metadata=valid_metadata, spec=invalid_charset_create_user_specs
    )


@pytest.fixture
def oversized_create_user_request(oversized_create_user_specs, valid_metadata):
    return CreateUserRequest(metadata=valid_metadata, spec=oversized_create_user_specs)
