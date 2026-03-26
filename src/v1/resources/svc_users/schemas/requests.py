from t.schemas import OperationRequest

from .specs import (
    CreateSvcUserSpecs,
    DeleteSvcUserSpecs,
)

class CreateSvcUserRequest(OperationRequest):
    spec: CreateSvcUserSpecs

class DeleteSvcUserRequest(OperationRequest):
    spec:  DeleteSvcUserSpecs

