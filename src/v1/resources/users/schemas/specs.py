from typing import Annotated

from pydantic import BaseModel, StringConstraints

from ..constants import SAM_ACCOUNT_NAME_MAX_LENGTH

SamAccountName = Annotated[
    str, StringConstraints(max_length=SAM_ACCOUNT_NAME_MAX_LENGTH)
]


class CreateUserSpecs(BaseModel):
    samAccountName: SamAccountName
    OU: str
    password: str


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
    newPassword: str
