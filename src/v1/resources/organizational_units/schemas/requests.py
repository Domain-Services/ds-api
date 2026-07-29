from t.schemas import OperationRequest

from .specs import (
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


class CreateOrganizationalUnitRequest(OperationRequest):
    spec: CreateOrganizationalUnitSpecs


class DeleteOrganizationalUnitRequest(OperationRequest):
    spec: DeleteOrganizationalUnitSpecs


class RenameOrganizationalUnitRequest(OperationRequest):
    spec: RenameOrganizationalUnitSpecs


class MoveOrganizationalUnitRequest(OperationRequest):
    spec: MoveOrganizationalUnitSpecs


class SetOrganizationalUnitPropertiesRequest(OperationRequest):
    spec: SetOrganizationalUnitPropertiesSpecs


class ProtectOrganizationalUnitRequest(OperationRequest):
    spec: ProtectOrganizationalUnitSpecs


class UnprotectOrganizationalUnitRequest(OperationRequest):
    spec: UnprotectOrganizationalUnitSpecs


class DelegateOrganizationalUnitRequest(OperationRequest):
    spec: DelegateOrganizationalUnitSpecs


class DelegateAceOrganizationalUnitRequest(OperationRequest):
    spec: DelegateAceOrganizationalUnitSpecs


class RevokeOrganizationalUnitRequest(OperationRequest):
    spec: RevokeOrganizationalUnitSpecs
