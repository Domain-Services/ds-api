from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from t.logger import PlatformLogger
from t.schemas import OperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import (
    ComputerNameGeneratorRequest,
    CreateComputerObjectRequest,
    MoveComputerObjectRequest,
    RemoveComputerObjectRequest,
)
from .schemas.responses import ComputerNameGeneratorResponse
from .service import ComputerService

router = APIRouter()


@router.post(
    "/generate-name",
    summary="Generate a computer object name based on the naming standard",
    response_description="a JSON object of the generated information",
    response_model=ComputerNameGeneratorResponse,
)
def generate_name(
    generatorDetails: ComputerNameGeneratorRequest, req: Request
) -> ComputerNameGeneratorResponse:
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return ComputerService.generateNames(
            generatorDetails=generatorDetails, logger=logger
        )
    except ValidationError as e:
        logger.error(
            f"generated computer name is too long for input :{jsonable_encoder(generatorDetails)}"
        )
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(
            f"failed to generate computer name with error: {e} for input :{jsonable_encoder(generatorDetails)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("", response_model=OperationResponse)
def create_computer_object(
    reqBody: CreateComputerObjectRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return ComputerService.createComputerObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create computer: {spec.computerName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("", response_model=OperationResponse)
def remove_computer_object(
    reqBody: RemoveComputerObjectRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return ComputerService.removeComputerObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to remove computer: {spec.computerName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.put("", response_model=OperationResponse)
def move_computer_object(
    reqBody: MoveComputerObjectRequest, req: Request
) -> OperationResponse:
    """
    # Move a computer object between OUs
    """
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return ComputerService.moveComputerObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to move computer: {spec.computerName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
