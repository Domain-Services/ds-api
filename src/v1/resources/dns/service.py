from fastapi.encoders import jsonable_encoder
from t.logger import PlatformLogger

from src.v1.naming_standard.generator import generate_dns_record_name

from .repository import DnsRepository
from .schemas.requests import DnsGeneratorRequest
from .schemas.responses import DnsGeneratorResponse
from .schemas.specs import (
    CreateDNSARecordSpec,
    CreateDNSCNAMERecordSpec,
    DeleteDNSARecordSpec,
    DeleteDNSCNAMERecordSpec,
)


class DnsService:
    @staticmethod
    def generateName(
        generatorDetails: DnsGeneratorRequest, logger: PlatformLogger
    ) -> DnsGeneratorResponse:
        logger.info(
            f"generating DNS record name for input: {jsonable_encoder(generatorDetails)}"
        )

        # TODO: make it less ugly
        recordName, zone = generate_dns_record_name(
            generatorDetails.spec.projectShorthand,
            generatorDetails.spec.role,
            generatorDetails.spec.instance,
            generatorDetails.metadata.region,
            generatorDetails.metadata.environment,
            generatorDetails.metadata.island,
            generatorDetails.metadata.network,
            generatorDetails.metadata.space,
        )

        fqdn = f"{recordName}.{zone}"

        return DnsGeneratorResponse(recordName=recordName, zone=zone, fqdn=fqdn)

    @staticmethod
    def CreateDNSARecord(spec: CreateDNSARecordSpec, logger: PlatformLogger):
        logger.info(f"Creating a DNS A record: {spec.name}")
        return DnsRepository.CreateDNSARecord(spec=spec, logger=logger)

    @staticmethod
    def CreateDNSCNAMERecord(spec: CreateDNSCNAMERecordSpec, logger: PlatformLogger):
        logger.info(f"Creating a DNS CNAME record: {spec.name}")
        return DnsRepository.CreateDNSCNAMERecord(spec=spec, logger=logger)

    @staticmethod
    def DeleteDNSARecord(spec: DeleteDNSARecordSpec, logger: PlatformLogger):
        logger.info(f"Deleting a DNS A record: {spec.name}")

        return DnsRepository.DeleteDNSARecord(spec=spec, logger=logger)

    @staticmethod
    def DeleteDNSCNAMERecord(spec: DeleteDNSCNAMERecordSpec, logger: PlatformLogger):
        logger.info(f"Deleting a DNS CNAME record: {spec.name}")

        return DnsRepository.DeleteDNSCNAMERecord(spec=spec, logger=logger)
