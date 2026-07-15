from typing import List, Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic.networks import IPvAnyAddress
from t.logger import PlatformLogger

from .constants import (
    DHCP_EXCLUSION_OBJECT,
    DHCP_OPTION_OBJECT,
    DHCP_RESERVATION_OBJECT,
    RESOURCE_NAME,
)
from .schemas.requests import (
    AddDhcpExclusionRangeRequest,
    CreateDhcpReservationRequest,
    CreateDhcpScopeRequest,
    DeleteDhcpReservationRequest,
    DeleteDhcpScopeRequest,
    RemoveDhcpExclusionRangeRequest,
    RemoveDhcpScopeOptionRequest,
    RemoveDhcpServerOptionRequest,
    SetDhcpScopeOptionRequest,
    SetDhcpServerOptionRequest,
    UpdateDhcpReservationRequest,
    UpdateDhcpScopeRequest,
)
from .schemas.responses import (
    DhcpExclusionRangeResponse,
    DhcpOptionResponse,
    DhcpReservationResponse,
    DhcpScopeResponse,
)
from .service import (
    DhcpExclusionService,
    DhcpOptionService,
    DhcpReservationService,
    DhcpScopeService,
)

router = APIRouter()


# ==================================================================== scope
@router.post("/createDhcpScope")
def create_dhcp_scope(reqBody: CreateDhcpScopeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DhcpScopeService.createDhcpScope(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to create dhcp scope: {spec.ScopeName} with error: {str(e)}")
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


@router.post("/updateDhcpScope")
def update_dhcp_scope(reqBody: UpdateDhcpScopeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DhcpScopeService.updateDhcpScope(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to update dhcp scope: '{spec.ScopeId}' with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


# ============================================================== reservations
@router.post("/createDhcpReservation")
def create_dhcp_reservation(reqBody: CreateDhcpReservationRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_RESERVATION_OBJECT, req.url.path, req.method)
    try:
        return DhcpReservationService.createDhcpReservation(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create dhcp reservation: '{spec.IPAddress}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/updateDhcpReservation")
def update_dhcp_reservation(reqBody: UpdateDhcpReservationRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_RESERVATION_OBJECT, req.url.path, req.method)
    try:
        return DhcpReservationService.updateDhcpReservation(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to update dhcp reservation: '{spec.IPAddress}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/deleteDhcpReservation")
def delete_dhcp_reservation(reqBody: DeleteDhcpReservationRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_RESERVATION_OBJECT, req.url.path, req.method)
    try:
        return DhcpReservationService.deleteDhcpReservation(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delete dhcp reservation: '{spec.IPAddress}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


# =================================================================== options
@router.post("/setDhcpScopeOption")
def set_dhcp_scope_option(reqBody: SetDhcpScopeOptionRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_OPTION_OBJECT, req.url.path, req.method)
    try:
        return DhcpOptionService.setDhcpScopeOption(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to set dhcp scope option on '{spec.ScopeId}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/setDhcpServerOption")
def set_dhcp_server_option(reqBody: SetDhcpServerOptionRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_OPTION_OBJECT, req.url.path, req.method)
    try:
        return DhcpOptionService.setDhcpServerOption(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to set dhcp server option on '{spec.DhcpServer}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/removeDhcpScopeOption")
def remove_dhcp_scope_option(reqBody: RemoveDhcpScopeOptionRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_OPTION_OBJECT, req.url.path, req.method)
    try:
        return DhcpOptionService.removeDhcpScopeOption(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to remove dhcp scope option {spec.OptionId} on '{spec.ScopeId}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/removeDhcpServerOption")
def remove_dhcp_server_option(reqBody: RemoveDhcpServerOptionRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_OPTION_OBJECT, req.url.path, req.method)
    try:
        return DhcpOptionService.removeDhcpServerOption(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to remove dhcp server option {spec.OptionId} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


# ================================================================ exclusions
@router.post("/addDhcpExclusionRange")
def add_dhcp_exclusion_range(reqBody: AddDhcpExclusionRangeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_EXCLUSION_OBJECT, req.url.path, req.method)
    try:
        return DhcpExclusionService.addDhcpExclusionRange(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to add dhcp exclusion '{spec.StartRange}'-'{spec.EndRange}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/removeDhcpExclusionRange")
def remove_dhcp_exclusion_range(reqBody: RemoveDhcpExclusionRangeRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(DHCP_EXCLUSION_OBJECT, req.url.path, req.method)
    try:
        return DhcpExclusionService.removeDhcpExclusionRange(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to remove dhcp exclusion '{spec.StartRange}'-'{spec.EndRange}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


# ===================================================================== reads
@router.get("/getDhcpScopes", response_model=List[DhcpScopeResponse])
def get_dhcp_scopes(DhcpServer: str, req: Request):
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return DhcpScopeService.getDhcpScopes(DhcpServer=DhcpServer, logger=logger)
    except Exception as e:
        logger.error(f"Failed to list dhcp scopes on '{DhcpServer}' with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/getDhcpReservations", response_model=List[DhcpReservationResponse])
def get_dhcp_reservations(DhcpServer: str, ScopeId: IPvAnyAddress, req: Request):
    logger = PlatformLogger(DHCP_RESERVATION_OBJECT, req.url.path, req.method)
    try:
        return DhcpReservationService.getDhcpReservations(
            DhcpServer=DhcpServer, ScopeId=str(ScopeId), logger=logger
        )
    except Exception as e:
        logger.error(
            f"Failed to list dhcp reservations in scope '{ScopeId}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/getDhcpScopeOptions", response_model=List[DhcpOptionResponse])
def get_dhcp_scope_options(
    DhcpServer: str, req: Request, ScopeId: Optional[IPvAnyAddress] = None
):
    logger = PlatformLogger(DHCP_OPTION_OBJECT, req.url.path, req.method)
    try:
        return DhcpOptionService.getDhcpScopeOptions(
            DhcpServer=DhcpServer, ScopeId=str(ScopeId) if ScopeId else "", logger=logger
        )
    except Exception as e:
        logger.error(f"Failed to list dhcp options with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/getDhcpExclusionRanges", response_model=List[DhcpExclusionRangeResponse])
def get_dhcp_exclusion_ranges(DhcpServer: str, ScopeId: IPvAnyAddress, req: Request):
    logger = PlatformLogger(DHCP_EXCLUSION_OBJECT, req.url.path, req.method)
    try:
        return DhcpExclusionService.getDhcpExclusionRanges(
            DhcpServer=DhcpServer, ScopeId=str(ScopeId), logger=logger
        )
    except Exception as e:
        logger.error(
            f"Failed to list dhcp exclusions in scope '{ScopeId}' with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
