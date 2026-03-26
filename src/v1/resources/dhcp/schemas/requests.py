from t.schemas import OperationRequest

from .specs import (
    CreateDhcpScopeSpecs,
    DeleteDhcpScopeSpecs
)


class CreateDhcpScopeRequest(OperationRequest):
    spec: CreateDhcpScopeSpecs


class DeleteDhcpScopeRequest(OperationRequest):
    spec: DeleteDhcpScopeSpecs
