import pytest

from src.v1.resources.gmsa.schemas.requests import (
    CreateGMSAObjectRequest,
    DeleteGMSAObjectRequest,
    UpdateGMSAObjectRequest
)

@pytest.fixture
def valid_create_gmsa_request(valid_create_gmsa_user_specs, valid_metadata):
    return CreateGMSAObjectRequest(
        metadata=valid_metadata, spec=valid_create_gmsa_user_specs 
    )


@pytest.fixture
def invalid_create_gmsa_request(invalid_create_gmsa_user_specs, valid_metadata):
    return CreateGMSAObjectRequest(
        metadata=valid_metadata, spec=invalid_create_gmsa_user_specs
    )


@pytest.fixture
def valid_remove_gmsa_request(valid_remove_gmsa_user_specs, valid_metadata):
    return DeleteGMSAObjectRequest(
        metadata=valid_metadata, spec=valid_remove_gmsa_user_specs
    )


@pytest.fixture
def invalid_remove_gmsa_request(invalid_remove_gmsa_user_specs, valid_metadata):
    return DeleteGMSAObjectRequest(
        metadata=valid_metadata, spec=invalid_remove_gmsa_user_specs
    )


#Add here to check the gmsa name
# Add here to check that the gmsa has the right principal names and was created in the right place