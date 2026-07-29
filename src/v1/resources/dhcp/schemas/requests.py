from t.schemas import OperationRequest

from .specs import (
    AddDhcpExclusionRangeSpecs,
    CreateDhcpReservationSpecs,
    CreateDhcpScopeSpecs,
    DeleteDhcpReservationSpecs,
    DeleteDhcpScopeSpecs,
    RemoveDhcpExclusionRangeSpecs,
    RemoveDhcpScopeOptionSpecs,
    RemoveDhcpServerOptionSpecs,
    SetDhcpScopeOptionSpecs,
    SetDhcpServerOptionSpecs,
    UpdateDhcpReservationSpecs,
    UpdateDhcpScopeSpecs,
)


class CreateDhcpScopeRequest(OperationRequest):
    spec: CreateDhcpScopeSpecs


class DeleteDhcpScopeRequest(OperationRequest):
    spec: DeleteDhcpScopeSpecs


class UpdateDhcpScopeRequest(OperationRequest):
    spec: UpdateDhcpScopeSpecs


class CreateDhcpReservationRequest(OperationRequest):
    spec: CreateDhcpReservationSpecs


class UpdateDhcpReservationRequest(OperationRequest):
    spec: UpdateDhcpReservationSpecs


class DeleteDhcpReservationRequest(OperationRequest):
    spec: DeleteDhcpReservationSpecs


class SetDhcpScopeOptionRequest(OperationRequest):
    spec: SetDhcpScopeOptionSpecs


class SetDhcpServerOptionRequest(OperationRequest):
    spec: SetDhcpServerOptionSpecs


class RemoveDhcpScopeOptionRequest(OperationRequest):
    spec: RemoveDhcpScopeOptionSpecs


class RemoveDhcpServerOptionRequest(OperationRequest):
    spec: RemoveDhcpServerOptionSpecs


class AddDhcpExclusionRangeRequest(OperationRequest):
    spec: AddDhcpExclusionRangeSpecs


class RemoveDhcpExclusionRangeRequest(OperationRequest):
    spec: RemoveDhcpExclusionRangeSpecs
