from fastapi import APIRouter, Depends, HTTPException, Request
from t.logger import PlatformLogger
from t.schemas import OperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import (
    CreateOrganizationalUnitRequest,
    DelegateAceOrganizationalUnitRequest,
    DelegateOrganizationalUnitRequest,
    DeleteOrganizationalUnitRequest,
    MoveOrganizationalUnitRequest,
    ProtectOrganizationalUnitRequest,
    RenameOrganizationalUnitRequest,
    RevokeOrganizationalUnitRequest,
    SetOrganizationalUnitPropertiesRequest,
    UnprotectOrganizationalUnitRequest,
)
from .service import OrganizationalUnitService

router = APIRouter()


@router.post("/create", response_model=OperationResponse)
def create_ou(
    reqBody: CreateOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.createOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to create OU: {spec.name} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/delete", response_model=OperationResponse)
def delete_ou(
    reqBody: DeleteOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.deleteOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to delete OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/rename", response_model=OperationResponse)
def rename_ou(
    reqBody: RenameOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.renameOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to rename OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/move", response_model=OperationResponse)
def move_ou(reqBody: MoveOrganizationalUnitRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.moveOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to move OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/set-properties", response_model=OperationResponse)
def set_ou_properties(
    reqBody: SetOrganizationalUnitPropertiesRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.setOuProperties(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to set properties on OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/protect", response_model=OperationResponse)
def protect_ou(
    reqBody: ProtectOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.protectOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to protect OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/unprotect", response_model=OperationResponse)
def unprotect_ou(
    reqBody: UnprotectOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.unprotectOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to unprotect OU: {spec.ou} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/delegate", response_model=OperationResponse)
def delegate_ou(
    reqBody: DelegateOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.delegateOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delegate '{spec.task.value}' to {spec.principal} on OU {spec.ou} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/delegate-ace", response_model=OperationResponse)
def delegate_ou_ace(
    reqBody: DelegateAceOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.delegateOuAce(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to apply ACE for {spec.principal} on OU {spec.ou} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/revoke", response_model=OperationResponse)
def revoke_ou(
    reqBody: RevokeOrganizationalUnitRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return OrganizationalUnitService.revokeOu(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to revoke permissions for {spec.principal} on OU {spec.ou} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
