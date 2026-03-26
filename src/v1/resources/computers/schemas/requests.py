from t.schemas import OperationRequest

from src.v1.naming_standard.schemas.metadatas import GeneratorMetadata

from .specs import (
    CreateComputerObjectSpecs,
    MoveComputerObjectSpecs,
    RemoveComputerObjectSpecs,
    ComputerNameGeneratorSpecs
)


class ComputerNameGeneratorRequest(OperationRequest):
    spec: ComputerNameGeneratorSpecs
    metadata: GeneratorMetadata


class CreateComputerObjectRequest(OperationRequest):
    spec: CreateComputerObjectSpecs


class RemoveComputerObjectRequest(OperationRequest):
    spec: RemoveComputerObjectSpecs


class MoveComputerObjectRequest(OperationRequest):
    spec: MoveComputerObjectSpecs
