from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from t.logger import PlatformLogger
from t.schemas import OperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import CreateSvcUserRequest, DeleteSvcUserRequest
from .service import SvcService

router = APIRouter()


@router.post("", response_model=OperationResponse)
def create_svc_user(
    reqBody: CreateSvcUserRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return SvcService.createSvcUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create user: {spec.accountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("", response_model=OperationResponse)
def delete_svc_user(
    reqBody: DeleteSvcUserRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return SvcService.deleteSvcUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to remove user: {spec.accountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
