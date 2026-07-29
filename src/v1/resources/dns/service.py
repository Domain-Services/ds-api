import base64
import csv
import io
import json

from fastapi.encoders import jsonable_encoder
from pydantic import TypeAdapter, ValidationError
from t.logger import PlatformLogger

from src.v1.naming_standard.generator import generate_dns_record_name

from .repository import DnsRepository
from .schemas.requests import DnsGeneratorRequest
from .schemas.responses import BulkDnsResponse, BulkDnsRowResult, DnsGeneratorResponse
from .schemas.specs import (
    BulkDnsRow,
    CreateDNSARecordSpec,
    CreateDNSCNAMERecordSpec,
    DeleteDNSARecordSpec,
    DeleteDNSCNAMERecordSpec,
)

_bulk_row_adapter = TypeAdapter(BulkDnsRow)


class BulkDnsValidationError(Exception):
    """Raised when one or more CSV rows fail validation (router maps this to a 422)."""

    def __init__(self, errors):
        self.errors = errors
        super().__init__(f"{len(errors)} invalid CSV row(s)")


def _validate_rows(text: str):
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise BulkDnsValidationError([{"row": 0, "error": "empty or unreadable CSV"}])

    validated = []
    errors = []
    try:
        for i, raw in enumerate(reader, start=1):
            # drop empty cells so per-type defaults apply (createPTR->False, ttl->None);
            # normalise the discriminator to upper-case.
            row = {
                k.strip(): v.strip()
                for k, v in raw.items()
                if k is not None and v is not None and v.strip() != ""
            }
            if not row:
                # an all-empty / comma-only line (a common trailing row from spreadsheet
                # exports) is skipped like a blank line, not a validation failure.
                continue
            if "type" in row:
                row["type"] = row["type"].upper()
            try:
                validated.append((i, _bulk_row_adapter.validate_python(row)))
            except ValidationError as e:
                first = e.errors()[0]
                loc = ".".join(str(x) for x in first.get("loc", ()))
                errors.append({"row": i, "error": f"{loc}: {first.get('msg')}".strip(": ")})
    except csv.Error as e:
        # malformed / oversized CSV (e.g. a field over the csv module limit) is a client
        # error -> 422, not a gateway 502.
        raise BulkDnsValidationError([{"row": 0, "error": f"malformed CSV: {e}"}])

    if not validated and not errors:
        raise BulkDnsValidationError([{"row": 0, "error": "no data rows in CSV"}])
    if errors:
        raise BulkDnsValidationError(errors)
    return validated


def _summarize(result, total: int) -> BulkDnsResponse:
    raw = getattr(result, "stdout", result)
    if isinstance(raw, (list, dict)):
        data = raw
    else:
        text = (str(raw) if raw is not None else "").strip()
        data = json.loads(text) if text else []
    rows = data if isinstance(data, list) else [data]
    results = [BulkDnsRowResult(**r) for r in rows]
    created = sum(1 for r in results if r.status == "created")
    return BulkDnsResponse(
        total=total, created=created, failed=len(results) - created, results=results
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

    @staticmethod
    def CreateDNSRecordsBulk(
        file_bytes: bytes, logger: PlatformLogger
    ) -> BulkDnsResponse:
        # validate-all-then-create: any invalid row aborts the whole batch (422) before
        # anything is written; valid rows are created in one PowerShell pass.
        try:
            text = file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            # a non-UTF-8 / binary upload is a client error (422), not a gateway error (502)
            raise BulkDnsValidationError(
                [{"row": 0, "error": "uploaded file is not valid UTF-8 text (expected a CSV)"}]
            )
        validated = _validate_rows(text)  # raises BulkDnsValidationError -> 422
        logger.info(f"Bulk DNS: {len(validated)} valid rows, creating")

        records = [{**row.model_dump(mode="json"), "row": i} for i, row in validated]
        records_b64 = base64.b64encode(json.dumps(records).encode()).decode()

        result = DnsRepository.CreateDNSRecordsBulk(
            records_b64=records_b64, logger=logger
        )
        return _summarize(result, total=len(records))
