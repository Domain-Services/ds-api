from typing import Annotated

from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from t.logger import PlatformLogger

from .constants import RESOURCE_NAME
from .schemas.requests import CreateDhcpScopeRequest, DeleteDhcpScopeRequest
from .service import DhcpScopeService

router = APIRouter()


@router.post("/createDhcpScope")
def create_dhcp_scope(reqBody: CreateDhcpScopeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return DhcpScopeService.createDhcpScope(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create dhcp scope: {spec.ScopeName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/deleteDhcpScope")
def delete_dhcp_scope(reqBody: DeleteDhcpScopeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return DhcpScopeService.deleteDhcpScope(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delete dhcp scope: '{spec.ScopeId}' or '{spec.ScopeName}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
