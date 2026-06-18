from fastapi import APIRouter, Depends, HTTPException, Request
from t.logger import PlatformLogger
from t.schemas import OperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import (
    CreateUserRequest,
    DeleteUserRequest,
    DisableUserRequest,
    EnableUserRequest,
    ResetUserPasswordRequest,
    UnlockUserRequest,
)
from .service import UserService

router = APIRouter()


@router.post("/create", response_model=OperationResponse)
def create_user(reqBody: CreateUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.createUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/delete", response_model=OperationResponse)
def delete_user(reqBody: DeleteUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.deleteUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delete user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/unlock", response_model=OperationResponse)
def unlock_user(reqBody: UnlockUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.unlockUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to unlock user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/enable", response_model=OperationResponse)
def enable_user(reqBody: EnableUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.enableUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to enable user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/disable", response_model=OperationResponse)
def disable_user(reqBody: DisableUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.disableUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to disable user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/reset-password", response_model=OperationResponse)
def reset_user_password(
    reqBody: ResetUserPasswordRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.resetUserPassword(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to reset password for user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
