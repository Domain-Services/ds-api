from enum import Enum
from typing import Annotated, Optional

from pydantic import BaseModel, StringConstraints, model_validator

from ..constants import OU_NAME_MAX_LENGTH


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
]

# DNs (ou/path/targetPath) contain '= , space' and cannot be tightly whitelisted;
# left as free non-empty strings, validated for existence at runtime (exactly how
# the users resource treats its OU field). principal is likewise a free identifier
# (DOMAIN\name, a bare name, or a DN) — injection is neutralised by escape_kwargs.
DistinguishedName = Annotated[str, StringConstraints(min_length=1)]
Principal = Annotated[str, StringConstraints(min_length=1)]


class CreateOrganizationalUnitSpecs(BaseModel):
    name: OuName
    path: DistinguishedName
    description: Optional[str] = None
    protected: bool = True


class DeleteOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    recursive: bool = False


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
    objectType: Optional[str] = None
    inheritanceType: InheritanceType = InheritanceType.ALL
    inheritedObjectType: Optional[str] = None


class RevokeOrganizationalUnitSpecs(BaseModel):
    ou: DistinguishedName
    principal: Principal
