from typing import Annotated

from pydantic import BaseModel, StringConstraints

from ..constants import SAM_ACCOUNT_NAME_MAX_LENGTH

# Defense-in-depth: reject anything outside the AD-safe sAMAccountName charset at
# the API boundary (422). PowerShell-injection via single quotes is already
# neutralised by psrp/script_handler.escape_kwargs ('->''), but a strict whitelist
# stops malformed/hostile identifiers before they ever reach the script.
SamAccountName = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=SAM_ACCOUNT_NAME_MAX_LENGTH,
        pattern=r"^[A-Za-z0-9._-]+$",
    ),
]


class CreateUserSpecs(BaseModel):
    samAccountName: SamAccountName
    OU: str
    # min_length only: reject an empty password at the boundary (422) instead of a
    # downstream PowerShell 502. No charset/complexity rule here — passwords must
    # allow arbitrary characters (escape_kwargs handles quotes) and AD domain policy
    # is the authoritative complexity backstop.
    password: Annotated[str, StringConstraints(min_length=1)]


class DeleteUserSpecs(BaseModel):
    samAccountName: SamAccountName


class UnlockUserSpecs(BaseModel):
    samAccountName: SamAccountName


class EnableUserSpecs(BaseModel):
    samAccountName: SamAccountName


class DisableUserSpecs(BaseModel):
    samAccountName: SamAccountName


class ResetUserPasswordSpecs(BaseModel):
    samAccountName: SamAccountName
    newPassword: Annotated[str, StringConstraints(min_length=1)]
