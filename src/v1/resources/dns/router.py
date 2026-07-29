from fastapi import APIRouter, File, HTTPException, Request, Response, UploadFile
from fastapi.encoders import jsonable_encoder
from t.logger import PlatformLogger
from t.schemas import AWXOperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import (
    CreateDNSARecordRequest,
    CreateDNSCNAMERecordRequest,
    DeleteDNSARecordRequest,
    DeleteDNSCNAMERecordRequest,
    DnsGeneratorRequest,
)
from .schemas.responses import BulkDnsResponse, DnsGeneratorResponse
from .service import BulkDnsValidationError, DnsService

router = APIRouter()


@router.post(
    "/generate-name",
    summary="Generate a DNS record name based on the naming standard",
    response_description="a JSON object of the generated information",
    response_model=DnsGeneratorResponse,
)
def generate_name(
    generatorDetails: DnsGeneratorRequest, req: Request
) -> DnsGeneratorResponse:
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DnsService.generateName(generatorDetails=generatorDetails, logger=logger)
    except Exception as e:
        logger.error(
            f"failed to generate DNS record name with error: {e} for input :{jsonable_encoder(generatorDetails)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post(
    path="/record/A",
    summary="Create DNS A record",
)
def create_dns_a_record(reqBody: CreateDNSARecordRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DnsService.CreateDNSARecord(
            spec=spec,
            logger=logger,
        )
    except Exception as e:
        logger.error(f"Failed to apply DNS A record: {spec.name} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post(
    path="/record/CNAME",
    summary="Create DNS CNAME record",
)
def create_dns_cname_record(reqBody: CreateDNSCNAMERecordRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DnsService.CreateDNSCNAMERecord(
            spec=spec,
            logger=logger,
        )
    except Exception as e:
        logger.error(
            f"Failed to apply DNS CNAME record: {spec.name} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete(path="/record/A", summary="Delete a DNS A record")
def delete_dns_a_record(reqBody: DeleteDNSARecordRequest, req: Request):
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    spec = reqBody.spec
    try:
        return DnsService.DeleteDNSARecord(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to delete DNS A record {spec.name} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.delete(path="/record/CNAME", summary="Delete a DNS CNAME record")
def delete_dns_cname_record(reqBody: DeleteDNSCNAMERecordRequest, req: Request):
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    spec = reqBody.spec
    try:
        return DnsService.DeleteDNSCNAMERecord(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delete DNS CNAME record {spec.name} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post(
    path="/record/bulk",
    summary="Create DNS records in bulk from an uploaded CSV",
    response_description="Per-row creation summary",
    response_model=BulkDnsResponse,
)
async def create_dns_records_bulk(req: Request, file: UploadFile = File(...)):
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        contents = await file.read()
        return DnsService.CreateDNSRecordsBulk(file_bytes=contents, logger=logger)
    except BulkDnsValidationError as e:
        # every invalid row is reported; nothing was created (validate-all-then-create)
        logger.error(f"Bulk DNS validation failed: {len(e.errors)} invalid row(s)")
        raise HTTPException(status_code=422, detail=e.errors)
    except Exception as e:
        logger.error(f"Failed to bulk-create DNS records with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))
