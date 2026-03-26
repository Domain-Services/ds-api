# from src.v1.computers.repository import ComputerRepository
import secrets
import string

from fastapi.encoders import jsonable_encoder
from t.logger import PlatformLogger

from src.v1.naming_standard.generator import generate_computer_name

from .repository import SvcRepository
from .constants import PASSWORD_LENGTH, specsIAL_CHARS, alphabet
from .schemas.specs import (
    CreateSvcUserSpecs,
    DeleteSvcUserSpecs,
)

class SvcService:
    @staticmethod
    def createSvcUser(spec: CreateSvcUserSpecs, logger: PlatformLogger):
        logger.info(f"Creating svc user '{spec.accountName}' in '{spec.OU}'")

        return SvcRepository.createSvcUser(spec=spec, logger=logger)

    @staticmethod
    def deleteSvcUser(spec: DeleteSvcUserSpecs, logger: PlatformLogger):
        logger.info(f"Removing user '{spec.accountName}'")

        return SvcRepository.deleteSvcUser(spec=spec, logger=logger)
