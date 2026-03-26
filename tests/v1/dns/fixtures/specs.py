import pytest

from src.v1.resources.dns.schemas.specs import (
    CreateDNSARecordSpec,
    CreateDNSCNAMERecordSpec,
    DeleteDNSARecordSpec,
    DeleteDNSCNAMERecordSpec,
    DnsGeneratorSpec,
)

from ..constants import (
    TEST_A_RECORD_NAME,
    TEST_CNAME_RECORD_NAME,
    TEST_DNS_A_IP_ADDR,
    TEST_DNS_RECORD_ZONE,
)


@pytest.fixture
def valid_dns_generator_specs():
    return DnsGeneratorSpec(role="ggg", instance="1", projectShorthand="ohh")
 

@pytest.fixture
def valid_apply_A_spec():
    return CreateDNSARecordSpec(
        createPTR=False,
        IPv4Address=TEST_DNS_A_IP_ADDR,
        zone=TEST_DNS_RECORD_ZONE,
        name=TEST_A_RECORD_NAME,
    )


@pytest.fixture
def invalid_apply_A_spec():
    return CreateDNSARecordSpec.model_construct(
        createPTR=False,
        IPv4Address="hehehe",
        zone=TEST_DNS_RECORD_ZONE,
        name=TEST_A_RECORD_NAME,
    )


@pytest.fixture
def valid_delete_A_spec():
    return DeleteDNSARecordSpec.model_construct(
        zone=TEST_DNS_RECORD_ZONE, name=TEST_A_RECORD_NAME
    )


@pytest.fixture
def invalid_delete_A_spec():
    return DeleteDNSARecordSpec.model_construct(zone=TEST_DNS_RECORD_ZONE)


@pytest.fixture
def valid_apply_cname_spec():
    return CreateDNSCNAMERecordSpec(
        FQDNAddress="lalalalala.hehehe",
        name=TEST_CNAME_RECORD_NAME,
        zone=TEST_DNS_RECORD_ZONE,
    )


@pytest.fixture
def valid_delete_cname_spec():
    return CreateDNSCNAMERecordSpec.model_construct(
        zone=TEST_DNS_RECORD_ZONE, name=TEST_CNAME_RECORD_NAME
    )


@pytest.fixture
def invalid_delete_cname_spec():
    return DeleteDNSARecordSpec.model_construct(zone=TEST_DNS_RECORD_ZONE)


@pytest.fixture
def invalid_apply_cname_spec():
    return CreateDNSCNAMERecordSpec.model_construct(
        name=TEST_CNAME_RECORD_NAME, zone=TEST_DNS_RECORD_ZONE
    )
