import pytest

from src.v1.resources.gmsa.schemas.specs import (
    GMSANameGeneratorSpecs,
    CreateGMSASpecs,
    DeleteGMSASpecs,
    UpdateGMSASpecs
)

# Add here to check that the gmsa has the right principal names and was created in the right place -  TWO TESTS
# Add here Update Test

@pytest.fixture
def valid__gmsa_name_generator_spec():
    return GMSANameGeneratorSpecs(role="tomer", projectShorthand= "gol")

@pytest.fixture
def valid_create_gmsa_user_specs():
    return CreateGMSASpecs(accountName="tomer2", accountDescription="asd", allowedPrincipals="asd", domain="domain", OUPath="guy")

@pytest.fixture
def invalid_create_gmsa_user_specs():
    # omit required OUPath -> 422 (the old over-long-name case is now a valid long name)
    return CreateGMSASpecs.model_construct(
        accountName="tomer2", accountDescription="asd", allowedPrincipals="DEV-FEIN", domain="domain")

@pytest.fixture
def valid_remove_gmsa_user_specs():
    return DeleteGMSASpecs(accountName="tomer2")


@pytest.fixture
def invalid_remove_gmsa_user_specs():
    # omit required accountName -> 422
    return DeleteGMSASpecs.model_construct(notAccountName="oops")
