from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from t.logger import PlatformLogger

from .constants import RESOURCE_NAME
from .schemas.requests import (
    CreateGMSAObjectRequest,
    DeleteGMSAObjectRequest,
    GMSAGeneratorRequest,
    UpdateGMSAObjectRequest,
)
from .service import GMSAService

router = APIRouter()


@router.post("/generate-name")
def generate_gmsa_name(generatorDetails: GMSAGeneratorRequest, req: Request):
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return GMSAService.generateGMSANames(
            generatorDetails=generatorDetails, logger=logger
        )
    except ValidationError as e:
        logger.error(
            f"generated gMSA name is too long for input :{jsonable_encoder(generatorDetails)}"
        )
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(
            f"failed to generate gMSA name with error: {e} for input :{jsonable_encoder(generatorDetails)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/createGMSA")
def create_GMSA_object(reqBody: CreateGMSAObjectRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return GMSAService.createGMSAObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to create GMSA: {spec.accountName} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/deleteGMSA")
def delete_GMSA_object(reqBody: DeleteGMSAObjectRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return GMSAService.DeleteGMSAObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to delete GMSA: {spec.accountName} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))


@router.put("/updateGMSA")
def update_GMSA_object(reqBody: UpdateGMSAObjectRequest, req: Request):
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)

    try:
        return GMSAService.UpdateGMSAObject(spec=spec, logger=logger)
    except Exception as e:
        logger.error(f"Failed to update GMSA: {spec.accountName} with error: {str(e)}")
        raise HTTPException(status_code=502, detail=str(e))
