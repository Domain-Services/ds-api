import pytest

from src.v1.resources.computers.schemas.specs import (
    CreateComputerObjectSpecs,
    RemoveComputerObjectSpecs,
    ComputerNameGeneratorSpecs,
)
from tests.v1.computers.constants import TEST_COMPUTER_NAME, TEST_OU_NAME


@pytest.fixture
def valid_computer_name_generator_specs():
    return ComputerNameGeneratorSpecs(role="ggg", instance="1", projectShorthand="ohh")


@pytest.fixture
def too_long_computer_name_generator_specs():
    return ComputerNameGeneratorSpecs.model_construct(
        role="ahhhhhhhhhhh", instance="1", projectShorthand="ohh"
    )


@pytest.fixture
def valid_create_computer_specs():
    return CreateComputerObjectSpecs(computerName=TEST_COMPUTER_NAME, OU=TEST_OU_NAME)


@pytest.fixture
def invalid_create_computer_specs():
    # omit required OU -> 422 (the old over-long-name case is now a valid long name)
    return CreateComputerObjectSpecs.model_construct(computerName=TEST_COMPUTER_NAME)


@pytest.fixture
def valid_remove_computer_specs():
    return RemoveComputerObjectSpecs(computerName=TEST_COMPUTER_NAME, OU=TEST_OU_NAME)


@pytest.fixture
def invalid_remove_computer_specs():
    # omit required OU -> 422
    return RemoveComputerObjectSpecs.model_construct(computerName=TEST_COMPUTER_NAME)
