import pytest

from src.v1.resources.dhcp.schemas.specs import (
    AddDhcpExclusionRangeSpecs,
    CreateDhcpReservationSpecs,
    DeleteDhcpReservationSpecs,
    RemoveDhcpExclusionRangeSpecs,
    RemoveDhcpScopeOptionSpecs,
    RemoveDhcpServerOptionSpecs,
    SetDhcpScopeOptionSpecs,
    SetDhcpServerOptionSpecs,
    UpdateDhcpReservationSpecs,
    UpdateDhcpScopeSpecs,
)
from tests.v1.dhcp.constants import (
    TEST_CLIENT_ID,
    TEST_DHCP_SERVER,
    TEST_DNS_DOMAIN,
    TEST_DNS_SERVER,
    TEST_EXCL_END,
    TEST_EXCL_START,
    TEST_RESERVATION_IP,
    TEST_ROUTER,
    TEST_SCOPE_ID,
)


# ---------------------------------------------------------------- update scope
@pytest.fixture
def valid_update_scope_specs():
    return UpdateDhcpScopeSpecs(
        ScopeId=TEST_SCOPE_ID, DhcpServer=TEST_DHCP_SERVER, Name="renamed", State="Active"
    )


@pytest.fixture
def invalid_update_scope_specs():
    # omits required ScopeId -> 422
    return UpdateDhcpScopeSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER, Name="x")


@pytest.fixture
def no_mutable_update_scope_specs():
    # ScopeId present but no mutable field -> model_validator -> 422
    return UpdateDhcpScopeSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID, DhcpServer=TEST_DHCP_SERVER
    )


# ---------------------------------------------------------- create reservation
@pytest.fixture
def valid_create_reservation_specs():
    return CreateDhcpReservationSpecs(
        ScopeId=TEST_SCOPE_ID,
        IPAddress=TEST_RESERVATION_IP,
        ClientId=TEST_CLIENT_ID,
        DhcpServer=TEST_DHCP_SERVER,
    )


@pytest.fixture
def invalid_create_reservation_specs():
    return CreateDhcpReservationSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def bad_mac_create_reservation_specs():
    return CreateDhcpReservationSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID,
        IPAddress=TEST_RESERVATION_IP,
        ClientId="ZZ-not-a-mac",
        DhcpServer=TEST_DHCP_SERVER,
    )


@pytest.fixture
def bad_type_create_reservation_specs():
    return CreateDhcpReservationSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID,
        IPAddress=TEST_RESERVATION_IP,
        ClientId=TEST_CLIENT_ID,
        DhcpServer=TEST_DHCP_SERVER,
        Type="Nonsense",
    )


# ---------------------------------------------------------- update reservation
@pytest.fixture
def valid_update_reservation_specs():
    return UpdateDhcpReservationSpecs(
        IPAddress=TEST_RESERVATION_IP, DhcpServer=TEST_DHCP_SERVER, Name="new-name"
    )


@pytest.fixture
def invalid_update_reservation_specs():
    return UpdateDhcpReservationSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def no_mutable_update_reservation_specs():
    return UpdateDhcpReservationSpecs.model_construct(
        IPAddress=TEST_RESERVATION_IP, DhcpServer=TEST_DHCP_SERVER
    )


# ---------------------------------------------------------- delete reservation
@pytest.fixture
def valid_delete_reservation_specs():
    return DeleteDhcpReservationSpecs(
        IPAddress=TEST_RESERVATION_IP, DhcpServer=TEST_DHCP_SERVER
    )


@pytest.fixture
def invalid_delete_reservation_specs():
    return DeleteDhcpReservationSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


# ------------------------------------------------------------- scope options
@pytest.fixture
def valid_set_scope_option_named_specs():
    return SetDhcpScopeOptionSpecs(
        ScopeId=TEST_SCOPE_ID, DhcpServer=TEST_DHCP_SERVER, DnsServers=[TEST_DNS_SERVER]
    )


@pytest.fixture
def valid_set_scope_option_generic_specs():
    return SetDhcpScopeOptionSpecs(
        ScopeId=TEST_SCOPE_ID, DhcpServer=TEST_DHCP_SERVER, OptionId=6, Value=[TEST_DNS_SERVER]
    )


@pytest.fixture
def neither_set_scope_option_specs():
    # no named field and no OptionId+Value -> 422
    return SetDhcpScopeOptionSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID, DhcpServer=TEST_DHCP_SERVER
    )


@pytest.fixture
def both_set_scope_option_specs():
    # named AND generic -> 422
    return SetDhcpScopeOptionSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID,
        DhcpServer=TEST_DHCP_SERVER,
        Router=TEST_ROUTER,
        OptionId=3,
        Value=[TEST_ROUTER],
    )


@pytest.fixture
def invalid_set_scope_option_specs():
    # omits required ScopeId -> 422
    return SetDhcpScopeOptionSpecs.model_construct(
        DhcpServer=TEST_DHCP_SERVER, DnsServers=[TEST_DNS_SERVER]
    )


# ------------------------------------------------------------ server options
@pytest.fixture
def valid_set_server_option_specs():
    return SetDhcpServerOptionSpecs(DhcpServer=TEST_DHCP_SERVER, DnsDomain=TEST_DNS_DOMAIN)


@pytest.fixture
def invalid_set_server_option_specs():
    return SetDhcpServerOptionSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def valid_remove_scope_option_specs():
    return RemoveDhcpScopeOptionSpecs(
        ScopeId=TEST_SCOPE_ID, OptionId=6, DhcpServer=TEST_DHCP_SERVER
    )


@pytest.fixture
def invalid_remove_scope_option_specs():
    return RemoveDhcpScopeOptionSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def valid_remove_server_option_specs():
    return RemoveDhcpServerOptionSpecs(OptionId=15, DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def invalid_remove_server_option_specs():
    return RemoveDhcpServerOptionSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


# --------------------------------------------------------------- exclusions
@pytest.fixture
def valid_add_exclusion_specs():
    return AddDhcpExclusionRangeSpecs(
        ScopeId=TEST_SCOPE_ID,
        StartRange=TEST_EXCL_START,
        EndRange=TEST_EXCL_END,
        DhcpServer=TEST_DHCP_SERVER,
    )


@pytest.fixture
def invalid_add_exclusion_specs():
    return AddDhcpExclusionRangeSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)


@pytest.fixture
def bad_ip_add_exclusion_specs():
    return AddDhcpExclusionRangeSpecs.model_construct(
        ScopeId=TEST_SCOPE_ID,
        StartRange="not-an-ip",
        EndRange=TEST_EXCL_END,
        DhcpServer=TEST_DHCP_SERVER,
    )


@pytest.fixture
def valid_remove_exclusion_specs():
    return RemoveDhcpExclusionRangeSpecs(
        ScopeId=TEST_SCOPE_ID,
        StartRange=TEST_EXCL_START,
        EndRange=TEST_EXCL_END,
        DhcpServer=TEST_DHCP_SERVER,
    )


@pytest.fixture
def invalid_remove_exclusion_specs():
    return RemoveDhcpExclusionRangeSpecs.model_construct(DhcpServer=TEST_DHCP_SERVER)
