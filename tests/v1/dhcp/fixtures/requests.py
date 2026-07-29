import pytest

from src.v1.resources.dhcp.schemas.requests import (
    AddDhcpExclusionRangeRequest,
    CreateDhcpReservationRequest,
    DeleteDhcpReservationRequest,
    RemoveDhcpExclusionRangeRequest,
    RemoveDhcpScopeOptionRequest,
    RemoveDhcpServerOptionRequest,
    SetDhcpScopeOptionRequest,
    SetDhcpServerOptionRequest,
    UpdateDhcpReservationRequest,
    UpdateDhcpScopeRequest,
)


def _req(cls, spec, valid_metadata):
    return cls.model_construct(metadata=valid_metadata, spec=spec)


# update scope
@pytest.fixture
def valid_update_scope_request(valid_update_scope_specs, valid_metadata):
    return _req(UpdateDhcpScopeRequest, valid_update_scope_specs, valid_metadata)


@pytest.fixture
def invalid_update_scope_request(invalid_update_scope_specs, valid_metadata):
    return _req(UpdateDhcpScopeRequest, invalid_update_scope_specs, valid_metadata)


@pytest.fixture
def no_mutable_update_scope_request(no_mutable_update_scope_specs, valid_metadata):
    return _req(UpdateDhcpScopeRequest, no_mutable_update_scope_specs, valid_metadata)


# create reservation
@pytest.fixture
def valid_create_reservation_request(valid_create_reservation_specs, valid_metadata):
    return _req(CreateDhcpReservationRequest, valid_create_reservation_specs, valid_metadata)


@pytest.fixture
def invalid_create_reservation_request(invalid_create_reservation_specs, valid_metadata):
    return _req(CreateDhcpReservationRequest, invalid_create_reservation_specs, valid_metadata)


@pytest.fixture
def bad_mac_create_reservation_request(bad_mac_create_reservation_specs, valid_metadata):
    return _req(CreateDhcpReservationRequest, bad_mac_create_reservation_specs, valid_metadata)


@pytest.fixture
def bad_type_create_reservation_request(bad_type_create_reservation_specs, valid_metadata):
    return _req(CreateDhcpReservationRequest, bad_type_create_reservation_specs, valid_metadata)


# update reservation
@pytest.fixture
def valid_update_reservation_request(valid_update_reservation_specs, valid_metadata):
    return _req(UpdateDhcpReservationRequest, valid_update_reservation_specs, valid_metadata)


@pytest.fixture
def invalid_update_reservation_request(invalid_update_reservation_specs, valid_metadata):
    return _req(UpdateDhcpReservationRequest, invalid_update_reservation_specs, valid_metadata)


@pytest.fixture
def no_mutable_update_reservation_request(no_mutable_update_reservation_specs, valid_metadata):
    return _req(UpdateDhcpReservationRequest, no_mutable_update_reservation_specs, valid_metadata)


# delete reservation
@pytest.fixture
def valid_delete_reservation_request(valid_delete_reservation_specs, valid_metadata):
    return _req(DeleteDhcpReservationRequest, valid_delete_reservation_specs, valid_metadata)


@pytest.fixture
def invalid_delete_reservation_request(invalid_delete_reservation_specs, valid_metadata):
    return _req(DeleteDhcpReservationRequest, invalid_delete_reservation_specs, valid_metadata)


# scope options
@pytest.fixture
def valid_set_scope_option_named_request(valid_set_scope_option_named_specs, valid_metadata):
    return _req(SetDhcpScopeOptionRequest, valid_set_scope_option_named_specs, valid_metadata)


@pytest.fixture
def valid_set_scope_option_generic_request(valid_set_scope_option_generic_specs, valid_metadata):
    return _req(SetDhcpScopeOptionRequest, valid_set_scope_option_generic_specs, valid_metadata)


@pytest.fixture
def neither_set_scope_option_request(neither_set_scope_option_specs, valid_metadata):
    return _req(SetDhcpScopeOptionRequest, neither_set_scope_option_specs, valid_metadata)


@pytest.fixture
def both_set_scope_option_request(both_set_scope_option_specs, valid_metadata):
    return _req(SetDhcpScopeOptionRequest, both_set_scope_option_specs, valid_metadata)


@pytest.fixture
def invalid_set_scope_option_request(invalid_set_scope_option_specs, valid_metadata):
    return _req(SetDhcpScopeOptionRequest, invalid_set_scope_option_specs, valid_metadata)


# server options
@pytest.fixture
def valid_set_server_option_request(valid_set_server_option_specs, valid_metadata):
    return _req(SetDhcpServerOptionRequest, valid_set_server_option_specs, valid_metadata)


@pytest.fixture
def invalid_set_server_option_request(invalid_set_server_option_specs, valid_metadata):
    return _req(SetDhcpServerOptionRequest, invalid_set_server_option_specs, valid_metadata)


@pytest.fixture
def valid_remove_scope_option_request(valid_remove_scope_option_specs, valid_metadata):
    return _req(RemoveDhcpScopeOptionRequest, valid_remove_scope_option_specs, valid_metadata)


@pytest.fixture
def invalid_remove_scope_option_request(invalid_remove_scope_option_specs, valid_metadata):
    return _req(RemoveDhcpScopeOptionRequest, invalid_remove_scope_option_specs, valid_metadata)


@pytest.fixture
def valid_remove_server_option_request(valid_remove_server_option_specs, valid_metadata):
    return _req(RemoveDhcpServerOptionRequest, valid_remove_server_option_specs, valid_metadata)


@pytest.fixture
def invalid_remove_server_option_request(invalid_remove_server_option_specs, valid_metadata):
    return _req(RemoveDhcpServerOptionRequest, invalid_remove_server_option_specs, valid_metadata)


# exclusions
@pytest.fixture
def valid_add_exclusion_request(valid_add_exclusion_specs, valid_metadata):
    return _req(AddDhcpExclusionRangeRequest, valid_add_exclusion_specs, valid_metadata)


@pytest.fixture
def invalid_add_exclusion_request(invalid_add_exclusion_specs, valid_metadata):
    return _req(AddDhcpExclusionRangeRequest, invalid_add_exclusion_specs, valid_metadata)


@pytest.fixture
def bad_ip_add_exclusion_request(bad_ip_add_exclusion_specs, valid_metadata):
    return _req(AddDhcpExclusionRangeRequest, bad_ip_add_exclusion_specs, valid_metadata)


@pytest.fixture
def valid_remove_exclusion_request(valid_remove_exclusion_specs, valid_metadata):
    return _req(RemoveDhcpExclusionRangeRequest, valid_remove_exclusion_specs, valid_metadata)


@pytest.fixture
def invalid_remove_exclusion_request(invalid_remove_exclusion_specs, valid_metadata):
    return _req(RemoveDhcpExclusionRangeRequest, invalid_remove_exclusion_specs, valid_metadata)
