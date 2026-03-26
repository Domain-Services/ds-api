from t.schemas import OperationRequest

from src.v1.naming_standard.schemas.metadatas import GeneratorMetadata

from .specs import (
    CreateDNSARecordSpec,
    CreateDNSCNAMERecordSpec,
    DeleteDNSARecordSpec,
    DeleteDNSCNAMERecordSpec,
    DnsGeneratorSpec,
)


class DeleteDNSARecordRequest(OperationRequest):
    spec: DeleteDNSARecordSpec


class DeleteDNSCNAMERecordRequest(OperationRequest):
    spec: DeleteDNSCNAMERecordSpec


class CreateDNSARecordRequest(OperationRequest):
    spec: CreateDNSARecordSpec


class CreateDNSCNAMERecordRequest(OperationRequest):
    spec: CreateDNSCNAMERecordSpec


class DnsGeneratorRequest(OperationRequest):
    spec: DnsGeneratorSpec
    metadata: GeneratorMetadata
