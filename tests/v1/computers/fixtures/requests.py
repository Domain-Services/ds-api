import pytest

from src.v1.resources.computers.schemas.requests import (
    ComputerNameGeneratorRequest,
    CreateComputerObjectRequest,
    RemoveComputerObjectRequest,
)


@pytest.fixture
def valid_create_computer_object_request(valid_create_computer_specs, valid_metadata):
    return CreateComputerObjectRequest(
        metadata=valid_metadata, spec=valid_create_computer_specs
    )


@pytest.fixture
def invalid_create_computer_object_request(
    invalid_create_computer_specs, valid_metadata
):
    return CreateComputerObjectRequest(
        metadata=valid_metadata, spec=invalid_create_computer_specs
    )


@pytest.fixture
def valid_remove_computer_object_request(valid_remove_computer_specs, valid_metadata):
    return RemoveComputerObjectRequest(
        metadata=valid_metadata, spec=valid_remove_computer_specs
    )


@pytest.fixture
def invalid_remove_computer_object_request(
    invalid_remove_computer_specs, valid_metadata
):
    return RemoveComputerObjectRequest(
        metadata=valid_metadata, spec=invalid_remove_computer_specs
    )


@pytest.fixture
def valid_computer_name_generator_request(valid_generator_metadata, valid_computer_name_generator_specs):
    return ComputerNameGeneratorRequest.model_construct(
        metadata=valid_generator_metadata, spec=valid_computer_name_generator_specs
    )


@pytest.fixture
def invalid_computer_name_generator_request(invalid_generator_metadata, valid_computer_name_generator_specs):
    return ComputerNameGeneratorRequest.model_construct(
        metadata=invalid_generator_metadata, spec=valid_computer_name_generator_specs
    )


@pytest.fixture
def too_long_computer_name_generator_request(valid_generator_metadata, too_long_computer_name_generator_specs):
    return ComputerNameGeneratorRequest.model_construct(
        metadata=valid_generator_metadata, spec=too_long_computer_name_generator_specs
    )
