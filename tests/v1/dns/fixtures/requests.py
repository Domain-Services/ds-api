import pytest

from src.v1.resources.dns.schemas.requests import (
    CreateDNSARecordRequest,
    CreateDNSCNAMERecordRequest,
    DeleteDNSARecordRequest,
    DeleteDNSCNAMERecordRequest,
    DnsGeneratorRequest,
)


@pytest.fixture
def valid_apply_cname_request(valid_metadata, valid_apply_cname_spec):
    return CreateDNSCNAMERecordRequest(
        metadata=valid_metadata, spec=valid_apply_cname_spec
    )


@pytest.fixture
def invalid_apply_cname_request(valid_metadata, invalid_apply_cname_spec):
    return CreateDNSCNAMERecordRequest.model_construct(
        metadata=valid_metadata, spec=invalid_apply_cname_spec
    )


@pytest.fixture
def valid_delete_cname_request(valid_metadata, valid_delete_A_spec):
    return DeleteDNSCNAMERecordRequest.model_construct(
        metadata=valid_metadata, spec=valid_delete_A_spec
    )


@pytest.fixture
def invalid_delete_cname_request(valid_metadata, invalid_delete_A_spec):
    return DeleteDNSCNAMERecordRequest.model_construct(
        metadata=valid_metadata, spec=invalid_delete_A_spec
    )


@pytest.fixture
def valid_delete_A_request(valid_metadata, valid_delete_A_spec):
    return DeleteDNSARecordRequest.model_construct(
        metadata=valid_metadata, spec=valid_delete_A_spec
    )


@pytest.fixture
def invalid_delete_A_request(valid_metadata, invalid_delete_A_spec):
    return DeleteDNSARecordRequest.model_construct(
        metadata=valid_metadata, spec=invalid_delete_A_spec
    )


@pytest.fixture
def valid_apply_A_request(valid_metadata, valid_apply_A_spec):
    return CreateDNSARecordRequest.model_construct(
        metadata=valid_metadata, spec=valid_apply_A_spec
    )


@pytest.fixture
def invalid_apply_A_request(valid_metadata, invalid_apply_A_spec):
    return CreateDNSARecordRequest.model_construct(
        metadata=valid_metadata, spec=invalid_apply_A_spec
    )


@pytest.fixture
def valid_dns_generator_request(valid_generator_metadata, valid_dns_generator_specs):
    return DnsGeneratorRequest.model_construct(
        metadata=valid_generator_metadata, spec=valid_dns_generator_specs
    )


@pytest.fixture
def invalid_dns_generator_request(invalid_generator_metadata, valid_dns_generator_specs):
    return DnsGeneratorRequest.model_construct(
        metadata=invalid_generator_metadata, spec=valid_dns_generator_specs
    )
