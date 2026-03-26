from t.schemas import OperationRequest

from src.v1.naming_standard.schemas.metadatas import GeneratorMetadata

from .specs import CreateGMSASpecs, DeleteGMSASpecs, GMSANameGeneratorSpecs, UpdateGMSASpecs


class GMSAGeneratorRequest(OperationRequest):
    spec: GMSANameGeneratorSpecs
    metadata: GeneratorMetadata


class CreateGMSAObjectRequest(OperationRequest):
    spec: CreateGMSASpecs


class DeleteGMSAObjectRequest(OperationRequest):
    spec: DeleteGMSASpecs


class UpdateGMSAObjectRequest(OperationRequest):
    spec: UpdateGMSASpecs
