from t.schemas import OperationRequest

from .specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class CreateUserRequest(OperationRequest):
    spec: CreateUserSpecs


class DeleteUserRequest(OperationRequest):
    spec: DeleteUserSpecs


class UnlockUserRequest(OperationRequest):
    spec: UnlockUserSpecs


class EnableUserRequest(OperationRequest):
    spec: EnableUserSpecs


class DisableUserRequest(OperationRequest):
    spec: DisableUserSpecs


class ResetUserPasswordRequest(OperationRequest):
    spec: ResetUserPasswordSpecs
