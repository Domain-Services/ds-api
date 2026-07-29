import pytest

from src.v1.resources.organizational_units.schemas.specs import (
    CreateOrganizationalUnitSpecs,
    DelegateAceOrganizationalUnitSpecs,
    DelegateOrganizationalUnitSpecs,
    DeleteOrganizationalUnitSpecs,
    MoveOrganizationalUnitSpecs,
    ProtectOrganizationalUnitSpecs,
    RenameOrganizationalUnitSpecs,
    RevokeOrganizationalUnitSpecs,
    SetOrganizationalUnitPropertiesSpecs,
    UnprotectOrganizationalUnitSpecs,
)
from tests.v1.organizational_units.constants import (
    TEST_DESCRIPTION,
    TEST_MANAGED_BY,
    TEST_NEW_NAME,
    TEST_OBJECT_TYPE,
    TEST_OU_DN,
    TEST_OU_NAME,
    TEST_OU_PATH,
    TEST_PRINCIPAL,
    TEST_RIGHTS,
    TEST_TARGET_PATH,
    TEST_TASK,
)


# ------------------------------------------------------------------- create
@pytest.fixture
def valid_create_ou_specs():
    return CreateOrganizationalUnitSpecs(
        name=TEST_OU_NAME, path=TEST_OU_PATH, description=TEST_DESCRIPTION
    )


@pytest.fixture
def invalid_create_ou_specs():
    # omits required name + path → 422 when FastAPI re-validates
    return CreateOrganizationalUnitSpecs.model_construct(notName="oops")


@pytest.fixture
def invalid_charset_create_ou_specs():
    # present-but-hostile name reaches FastAPI re-validation → 422 (charset whitelist)
    return CreateOrganizationalUnitSpecs.model_construct(
        name="Bad;Name=x", path=TEST_OU_PATH
    )


@pytest.fixture
def oversized_create_ou_specs():
    return CreateOrganizationalUnitSpecs.model_construct(
        name="a" * 65, path=TEST_OU_PATH
    )


# ------------------------------------------------------------------- delete
@pytest.fixture
def valid_delete_ou_specs():
    return DeleteOrganizationalUnitSpecs(ou=TEST_OU_DN)


@pytest.fixture
def invalid_delete_ou_specs():
    return DeleteOrganizationalUnitSpecs.model_construct(notOu="oops")


# ------------------------------------------------------------------- rename
@pytest.fixture
def valid_rename_ou_specs():
    return RenameOrganizationalUnitSpecs(ou=TEST_OU_DN, newName=TEST_NEW_NAME)


@pytest.fixture
def invalid_rename_ou_specs():
    return RenameOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN)


# --------------------------------------------------------------------- move
@pytest.fixture
def valid_move_ou_specs():
    return MoveOrganizationalUnitSpecs(ou=TEST_OU_DN, targetPath=TEST_TARGET_PATH)


@pytest.fixture
def invalid_move_ou_specs():
    return MoveOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN)


# ----------------------------------------------------------- set-properties
@pytest.fixture
def valid_set_ou_properties_specs():
    return SetOrganizationalUnitPropertiesSpecs(
        ou=TEST_OU_DN, description=TEST_DESCRIPTION, managedBy=TEST_MANAGED_BY
    )


@pytest.fixture
def invalid_set_ou_properties_specs():
    # omits required ou → 422
    return SetOrganizationalUnitPropertiesSpecs.model_construct(
        description=TEST_DESCRIPTION
    )


@pytest.fixture
def noop_set_ou_properties_specs():
    # ou present but neither description nor managedBy → model_validator rejects → 422
    return SetOrganizationalUnitPropertiesSpecs.model_construct(ou=TEST_OU_DN)


@pytest.fixture
def empty_string_set_ou_properties_specs():
    # ou present, description="" (empty, not None) → treated as absent → 422.
    # model_construct because a normal ctor would already raise the validator.
    return SetOrganizationalUnitPropertiesSpecs.model_construct(
        ou=TEST_OU_DN, description=""
    )


# ------------------------------------------------------------------ protect
@pytest.fixture
def valid_protect_ou_specs():
    return ProtectOrganizationalUnitSpecs(ou=TEST_OU_DN)


@pytest.fixture
def invalid_protect_ou_specs():
    return ProtectOrganizationalUnitSpecs.model_construct(notOu="oops")


# ---------------------------------------------------------------- unprotect
@pytest.fixture
def valid_unprotect_ou_specs():
    return UnprotectOrganizationalUnitSpecs(ou=TEST_OU_DN)


@pytest.fixture
def invalid_unprotect_ou_specs():
    return UnprotectOrganizationalUnitSpecs.model_construct(notOu="oops")


# ----------------------------------------------------------------- delegate
@pytest.fixture
def valid_delegate_ou_specs():
    return DelegateOrganizationalUnitSpecs(
        ou=TEST_OU_DN, principal=TEST_PRINCIPAL, task=TEST_TASK
    )


@pytest.fixture
def invalid_delegate_ou_specs():
    return DelegateOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN)


@pytest.fixture
def invalid_task_delegate_ou_specs():
    # present-but-unknown task reaches FastAPI re-validation → enum rejects → 422
    return DelegateOrganizationalUnitSpecs.model_construct(
        ou=TEST_OU_DN, principal=TEST_PRINCIPAL, task="not-a-real-task"
    )


# ------------------------------------------------------------- delegate-ace
@pytest.fixture
def valid_delegate_ace_ou_specs():
    return DelegateAceOrganizationalUnitSpecs(
        ou=TEST_OU_DN,
        principal=TEST_PRINCIPAL,
        rights=TEST_RIGHTS,
        objectType=TEST_OBJECT_TYPE,
    )


@pytest.fixture
def invalid_delegate_ace_ou_specs():
    # omits required principal + rights → 422
    return DelegateAceOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN)


@pytest.fixture
def invalid_rights_delegate_ace_ou_specs():
    # present-but-unknown rights → enum rejects → 422
    return DelegateAceOrganizationalUnitSpecs.model_construct(
        ou=TEST_OU_DN, principal=TEST_PRINCIPAL, rights="NotARight"
    )


# ------------------------------------------------------------------- revoke
@pytest.fixture
def valid_revoke_ou_specs():
    return RevokeOrganizationalUnitSpecs(ou=TEST_OU_DN, principal=TEST_PRINCIPAL)


@pytest.fixture
def invalid_revoke_ou_specs():
    return RevokeOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN)


# --- edge-whitespace OU names (regression: leading/trailing space defeats the RDN
#     idempotency guard, so the no-edge-whitespace validator must 422) ---
@pytest.fixture
def edge_whitespace_create_ou_specs():
    return CreateOrganizationalUnitSpecs.model_construct(name="Sales ", path=TEST_OU_PATH)


@pytest.fixture
def edge_whitespace_rename_ou_specs():
    return RenameOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN, newName=" Sales")


# --- principal permission-injection (regression: a ':' in principal would smuggle a
#     broader grant into the dsacls "trustee:permission" spec, so it must 422) ---
@pytest.fixture
def injection_principal_delegate_ou_specs():
    return DelegateOrganizationalUnitSpecs.model_construct(
        ou=TEST_OU_DN, principal="CORP\\bob:GA", task=TEST_TASK
    )


@pytest.fixture
def injection_principal_revoke_ou_specs():
    return RevokeOrganizationalUnitSpecs.model_construct(
        ou=TEST_OU_DN, principal="CORP\\bob:GA"
    )


# --- boundary-hardening regressions (malformed GUID / blank DN / non-bool flag /
#     punctuation-only name must all 422 rather than fail at AD runtime) ---
@pytest.fixture
def invalid_guid_delegate_ace_ou_specs():
    return DelegateAceOrganizationalUnitSpecs.model_construct(
        ou=TEST_OU_DN, principal=TEST_PRINCIPAL, rights=TEST_RIGHTS, objectType="not-a-guid"
    )


@pytest.fixture
def blank_dn_delete_ou_specs():
    return DeleteOrganizationalUnitSpecs.model_construct(ou="   ")


@pytest.fixture
def nonbool_protected_create_ou_specs():
    # StrictBool: a stringy "true" must not silently coerce
    return CreateOrganizationalUnitSpecs.model_construct(
        name=TEST_OU_NAME, path=TEST_OU_PATH, protected="true"
    )


@pytest.fixture
def nonbool_recursive_delete_ou_specs():
    return DeleteOrganizationalUnitSpecs.model_construct(ou=TEST_OU_DN, recursive="yes")


@pytest.fixture
def dot_name_create_ou_specs():
    return CreateOrganizationalUnitSpecs.model_construct(name="..", path=TEST_OU_PATH)
