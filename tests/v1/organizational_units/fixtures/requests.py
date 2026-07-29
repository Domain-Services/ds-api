import pytest

from src.v1.resources.organizational_units.schemas.requests import (
    CreateOrganizationalUnitRequest,
    DelegateAceOrganizationalUnitRequest,
    DelegateOrganizationalUnitRequest,
    DeleteOrganizationalUnitRequest,
    MoveOrganizationalUnitRequest,
    ProtectOrganizationalUnitRequest,
    RenameOrganizationalUnitRequest,
    RevokeOrganizationalUnitRequest,
    SetOrganizationalUnitPropertiesRequest,
    UnprotectOrganizationalUnitRequest,
)


# ------------------------------------------------------------------- create
@pytest.fixture
def valid_create_ou_request(valid_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_create_ou_specs
    )


@pytest.fixture
def invalid_create_ou_request(invalid_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_create_ou_specs
    )


@pytest.fixture
def invalid_charset_create_ou_request(invalid_charset_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_charset_create_ou_specs
    )


@pytest.fixture
def oversized_create_ou_request(oversized_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=oversized_create_ou_specs
    )


# ------------------------------------------------------------------- delete
@pytest.fixture
def valid_delete_ou_request(valid_delete_ou_specs, valid_metadata):
    return DeleteOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_delete_ou_specs
    )


@pytest.fixture
def invalid_delete_ou_request(invalid_delete_ou_specs, valid_metadata):
    return DeleteOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_delete_ou_specs
    )


# ------------------------------------------------------------------- rename
@pytest.fixture
def valid_rename_ou_request(valid_rename_ou_specs, valid_metadata):
    return RenameOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_rename_ou_specs
    )


@pytest.fixture
def invalid_rename_ou_request(invalid_rename_ou_specs, valid_metadata):
    return RenameOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_rename_ou_specs
    )


# --------------------------------------------------------------------- move
@pytest.fixture
def valid_move_ou_request(valid_move_ou_specs, valid_metadata):
    return MoveOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_move_ou_specs
    )


@pytest.fixture
def invalid_move_ou_request(invalid_move_ou_specs, valid_metadata):
    return MoveOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_move_ou_specs
    )


# ----------------------------------------------------------- set-properties
@pytest.fixture
def valid_set_ou_properties_request(valid_set_ou_properties_specs, valid_metadata):
    return SetOrganizationalUnitPropertiesRequest(
        metadata=valid_metadata, spec=valid_set_ou_properties_specs
    )


@pytest.fixture
def invalid_set_ou_properties_request(invalid_set_ou_properties_specs, valid_metadata):
    return SetOrganizationalUnitPropertiesRequest(
        metadata=valid_metadata, spec=invalid_set_ou_properties_specs
    )


@pytest.fixture
def noop_set_ou_properties_request(noop_set_ou_properties_specs, valid_metadata):
    return SetOrganizationalUnitPropertiesRequest(
        metadata=valid_metadata, spec=noop_set_ou_properties_specs
    )


@pytest.fixture
def empty_string_set_ou_properties_request(
    empty_string_set_ou_properties_specs, valid_metadata
):
    return SetOrganizationalUnitPropertiesRequest(
        metadata=valid_metadata, spec=empty_string_set_ou_properties_specs
    )


# ------------------------------------------------------------------ protect
@pytest.fixture
def valid_protect_ou_request(valid_protect_ou_specs, valid_metadata):
    return ProtectOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_protect_ou_specs
    )


@pytest.fixture
def invalid_protect_ou_request(invalid_protect_ou_specs, valid_metadata):
    return ProtectOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_protect_ou_specs
    )


# ---------------------------------------------------------------- unprotect
@pytest.fixture
def valid_unprotect_ou_request(valid_unprotect_ou_specs, valid_metadata):
    return UnprotectOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_unprotect_ou_specs
    )


@pytest.fixture
def invalid_unprotect_ou_request(invalid_unprotect_ou_specs, valid_metadata):
    return UnprotectOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_unprotect_ou_specs
    )


# ----------------------------------------------------------------- delegate
@pytest.fixture
def valid_delegate_ou_request(valid_delegate_ou_specs, valid_metadata):
    return DelegateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_delegate_ou_specs
    )


@pytest.fixture
def invalid_delegate_ou_request(invalid_delegate_ou_specs, valid_metadata):
    return DelegateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_delegate_ou_specs
    )


@pytest.fixture
def invalid_task_delegate_ou_request(invalid_task_delegate_ou_specs, valid_metadata):
    return DelegateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_task_delegate_ou_specs
    )


# ------------------------------------------------------------- delegate-ace
@pytest.fixture
def valid_delegate_ace_ou_request(valid_delegate_ace_ou_specs, valid_metadata):
    return DelegateAceOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_delegate_ace_ou_specs
    )


@pytest.fixture
def invalid_delegate_ace_ou_request(invalid_delegate_ace_ou_specs, valid_metadata):
    return DelegateAceOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_delegate_ace_ou_specs
    )


@pytest.fixture
def invalid_rights_delegate_ace_ou_request(
    invalid_rights_delegate_ace_ou_specs, valid_metadata
):
    return DelegateAceOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_rights_delegate_ace_ou_specs
    )


# ------------------------------------------------------------------- revoke
@pytest.fixture
def valid_revoke_ou_request(valid_revoke_ou_specs, valid_metadata):
    return RevokeOrganizationalUnitRequest(
        metadata=valid_metadata, spec=valid_revoke_ou_specs
    )


@pytest.fixture
def invalid_revoke_ou_request(invalid_revoke_ou_specs, valid_metadata):
    return RevokeOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_revoke_ou_specs
    )


@pytest.fixture
def edge_whitespace_create_ou_request(edge_whitespace_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=edge_whitespace_create_ou_specs
    )


@pytest.fixture
def edge_whitespace_rename_ou_request(edge_whitespace_rename_ou_specs, valid_metadata):
    return RenameOrganizationalUnitRequest(
        metadata=valid_metadata, spec=edge_whitespace_rename_ou_specs
    )


@pytest.fixture
def injection_principal_delegate_ou_request(
    injection_principal_delegate_ou_specs, valid_metadata
):
    return DelegateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=injection_principal_delegate_ou_specs
    )


@pytest.fixture
def injection_principal_revoke_ou_request(
    injection_principal_revoke_ou_specs, valid_metadata
):
    return RevokeOrganizationalUnitRequest(
        metadata=valid_metadata, spec=injection_principal_revoke_ou_specs
    )


@pytest.fixture
def invalid_guid_delegate_ace_ou_request(
    invalid_guid_delegate_ace_ou_specs, valid_metadata
):
    return DelegateAceOrganizationalUnitRequest(
        metadata=valid_metadata, spec=invalid_guid_delegate_ace_ou_specs
    )


@pytest.fixture
def blank_dn_delete_ou_request(blank_dn_delete_ou_specs, valid_metadata):
    return DeleteOrganizationalUnitRequest(
        metadata=valid_metadata, spec=blank_dn_delete_ou_specs
    )


@pytest.fixture
def nonbool_protected_create_ou_request(
    nonbool_protected_create_ou_specs, valid_metadata
):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=nonbool_protected_create_ou_specs
    )


@pytest.fixture
def nonbool_recursive_delete_ou_request(
    nonbool_recursive_delete_ou_specs, valid_metadata
):
    return DeleteOrganizationalUnitRequest(
        metadata=valid_metadata, spec=nonbool_recursive_delete_ou_specs
    )


@pytest.fixture
def dot_name_create_ou_request(dot_name_create_ou_specs, valid_metadata):
    return CreateOrganizationalUnitRequest(
        metadata=valid_metadata, spec=dot_name_create_ou_specs
    )
