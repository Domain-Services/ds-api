import pytest

from src.v1.resources.users.schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)
from tests.v1.users.constants import (
    TEST_NEW_PASSWORD,
    TEST_OU,
    TEST_PASSWORD,
    TEST_SAM_ACCOUNT_NAME,
)


@pytest.fixture
def valid_create_user_specs():
    return CreateUserSpecs(
        samAccountName=TEST_SAM_ACCOUNT_NAME, OU=TEST_OU, password=TEST_PASSWORD
    )


@pytest.fixture
def invalid_create_user_specs():
    # omits required OU + password → 422 when FastAPI re-validates
    return CreateUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_delete_user_specs():
    return DeleteUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_delete_user_specs():
    return DeleteUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_unlock_user_specs():
    return UnlockUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_unlock_user_specs():
    return UnlockUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_enable_user_specs():
    return EnableUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_enable_user_specs():
    return EnableUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_disable_user_specs():
    return DisableUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_disable_user_specs():
    return DisableUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_reset_user_password_specs():
    return ResetUserPasswordSpecs(
        samAccountName=TEST_SAM_ACCOUNT_NAME, newPassword=TEST_NEW_PASSWORD
    )


@pytest.fixture
def invalid_reset_user_password_specs():
    # omits required newPassword → 422
    return ResetUserPasswordSpecs.model_construct(samAccountName=TEST_SAM_ACCOUNT_NAME)


# --- present-but-invalid samAccountName: exercises the charset/length whitelist ---
# (built via model_construct so the hostile value reaches FastAPI re-validation,
#  which is the boundary that must reject it with 422)
@pytest.fixture
def invalid_charset_create_user_specs():
    return CreateUserSpecs.model_construct(
        samAccountName="bad name!", OU=TEST_OU, password=TEST_PASSWORD
    )


@pytest.fixture
def oversized_create_user_specs():
    return CreateUserSpecs.model_construct(
        samAccountName="a" * 21, OU=TEST_OU, password=TEST_PASSWORD
    )
