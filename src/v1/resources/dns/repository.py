from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateDNSARecordSpec,
    CreateDNSCNAMERecordSpec,
    DeleteDNSARecordSpec,
    DeleteDNSCNAMERecordSpec,
)


class DnsRepository:
    @staticmethod
    def CreateDNSARecord(spec: CreateDNSARecordSpec, logger: PlatformLogger):
        script = "Create-DNSRecord.ps1"

        logger.info(
            f"Executing script {script} to create DNS A record : '{spec.name}' "
        )

        return execute_script(
            resource="dns",
            script=script,
            name=spec.name,
            recordType="A",
            IPv4Address=spec.IPv4Address,
            zone=spec.zone,
            createPTR=spec.createPTR,
        )

    @staticmethod
    def CreateDNSCNAMERecord(spec: CreateDNSCNAMERecordSpec, logger: PlatformLogger):
        script = "Create-DNSRecord.ps1"

        logger.info(
            f"Executing script {script} to create DNS CNAME record : '{spec.name}' "
        )

        return execute_script(
            resource="dns",
            script=script,
            name=spec.name,
            recordType="CNAME",
            FQDNAddress=spec.FQDNAddress,
            zone=spec.zone,
        )

    @staticmethod
    def DeleteDNSARecord(spec: DeleteDNSARecordSpec, logger: PlatformLogger):
        script = "Delete-DNSRecord.ps1"

        logger.info(
            f"Executing script {script} to delete DNS A record : '{spec.name}' "
        )

        return execute_script(
            resource="dns",
            script=script,
            name=spec.name,
            recordType="A",
            zone=spec.zone,
        )

    @staticmethod
    def DeleteDNSCNAMERecord(spec: DeleteDNSCNAMERecordSpec, logger: PlatformLogger):
        script = "Delete-DNSRecord.ps1"

        logger.info(
            f"Executing script {script} to delete DNS CNAME record : '{spec.name}' "
        )

        return execute_script(
            resource="dns",
            script=script,
            name=spec.name,
            recordType="CNAME",
            zone=spec.zone,
        )
