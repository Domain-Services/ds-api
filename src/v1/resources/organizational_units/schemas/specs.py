from enum import Enum
from typing import Annotated, Optional

from pydantic import (
    AfterValidator,
    BaseModel,
    StrictBool,
    StringConstraints,
    model_validator,
)

from ..constants import OU_NAME_MAX_LENGTH


def _valid_ou_name(v: str) -> str:
    # A leading/trailing (or all-)whitespace RDN is malformed and defeats the
    # idempotency guard (AD trims stored RDNs, so "Sales " never matches "Sales").
    if v != v.strip():
        raise ValueError("must not have leading or trailing whitespace")
    # Reject punctuation-only names ('.', '..', '._-') which are pathological RDNs.
    if not any(c.isalnum() for c in v):
        raise ValueError("must contain at least one letter or digit")
    return v


def _not_blank(v: str) -> str:
    # min_length=1 rejects "" but not "   "; a whitespace-only DN is never valid.
    if not v.strip():
        raise ValueError("must not be blank")
    return v


class DelegationTask(str, Enum):
    RESET_USER_PASSWORDS = "reset-user-passwords"
    CREATE_DELETE_USERS = "create-delete-users"
    CREATE_DELETE_GROUPS = "create-delete-groups"
    CREATE_DELETE_COMPUTERS = "create-delete-computers"
    MANAGE_GROUP_MEMBERSHIP = "manage-group-membership"
    LINK_GPO = "link-gpo"
    FULL_CONTROL = "full-control"


class AccessControlType(str, Enum):
    ALLOW = "Allow"
    DENY = "Deny"


class InheritanceType(str, Enum):
    NONE = "None"
    ALL = "All"
    DESCENDENTS = "Descendents"
    SELF_AND_CHILDREN = "SelfAndChildren"
    CHILDREN = "Children"


class ADRights(str, Enum):
    GENERIC_ALL = "GenericAll"
    GENERIC_READ = "GenericRead"
    GENERIC_WRITE = "GenericWrite"
    READ_PROPERTY = "ReadProperty"
    WRITE_PROPERTY = "WriteProperty"
    CREATE_CHILD = "CreateChild"
    DELETE_CHILD = "DeleteChild"
    SELF = "Self"
    WRITE_DACL = "WriteDacl"
    WRITE_OWNER = "WriteOwner"


# Defense-in-depth: reject anything outside an AD-safe OU-name charset at the API
# boundary (422). escape_kwargs ('->'') already neutralises PowerShell-injection,
# but a whitelist stops RDN-special chars (, \ # + < > ; " =) and quotes before
# they ever reach AD. Spaces are allowed (real OU names, e.g. "Service Accounts").
OuName = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=OU_NAME_MAX_LENGTH,
        pattern=r"^[A-Za-z0-9 ._-]+$",
    ),
    AfterValidator(_valid_ou_name),
]

# DNs (ou/path/targetPath) contain '= , space' and cannot be tightly whitelisted;
# left as free non-blank strings, validated for existence at runtime (exactly how
# the users resource treats its OU field). Injection is neutralised by escape_kwargs.
DistinguishedName = Annotated[str, StringConstraints(min_length=1), AfterValidator(_not_blank)]

# GUID for the raw-ACE objectType/inheritedObjectType. Validated at the boundary so a
# malformed GUID is a 422 rather than a downstream [Guid] cast failure (502).
GuidStr = Annotated[
    str,
    StringConstraints(
        pattern=r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
    ),
]

# Principal (DOMAIN\name or a bare name — NOT a DN, which the ACE/dsacls paths can't
# resolve). A ':' or ';' MUST be rejected: dsacls parses "trustee:permission", so a
# principal like 'DOMAIN\bob:GA' would smuggle a broader grant into the permission
# field. Whitelist letters/digits/space/dot/underscore/hyphen/backslash only.
Principal = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=256,
        pattern=r"^[A-Za-z0-9 ._\\-]+$",
    ),
]


class CreateOrganizationalUnitSpecs(BaseModel):
    name: OuName
    path: DistinguishedName
    description: Optional[str] = None
    # StrictBool: only a real JSON boolean, never "yes"/"true"/1 — a stringy value
    # silently disabling accidental-deletion protection is a security footgun.
    protected: StrictBool = True


class DeleteOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    # StrictBool: a stringy truthy value must not silently escalate into a
    # protected-subtree recursive delete.
    recursive: StrictBool = False


class RenameOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    newName: OuName


class MoveOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    targetPath: DistinguishedName


class SetOrganizationalUnitPropertiesSpecs(BaseModel):
    ou: DistinguishedName
    description: Optional[str] = None
    managedBy: Optional[str] = None

    @model_validator(mode="after")
    def _require_at_least_one(self):
        # Reject a no-op edit at the boundary (422) rather than silently doing
        # nothing downstream. Empty/whitespace-only strings count as absent —
        # the repository collapses them to "" and the .ps1 skips them, so they
        # would otherwise slip past this guard and yield a silent 200 no-op.
        if not (self.description or "").strip() and not (self.managedBy or "").strip():
            raise ValueError(
                "at least one of 'description' or 'managedBy' must be provided"
            )
        return self


class ProtectOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName


class UnprotectOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName


class DelegateOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    principal: Principal
    task: DelegationTask


class DelegateAceOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    principal: Principal
    rights: ADRights
    accessControlType: AccessControlType = AccessControlType.ALLOW
    objectType: Optional[GuidStr] = None
    inheritanceType: InheritanceType = InheritanceType.ALL
    inheritedObjectType: Optional[GuidStr] = None


class RevokeOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    principal: Principal
