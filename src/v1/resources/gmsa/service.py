import secrets
import string
from fastapi.encoders import jsonable_encoder
from t.logger import PlatformLogger

from src.v1.naming_standard.generator import generateGMSAName
from src.v1.resources.gmsa.repository import GMSARepository

from .schemas.requests import GMSAGeneratorRequest
from .schemas.responses import GMSANameGeneratorResponse
from .schemas.specs import CreateGMSASpecs, DeleteGMSASpecs, UpdateGMSASpecs


def generatePassword(length=16):
    chars = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    genPassword = "".join(secrets.choise(chars) for _ in range(length))
    return genPassword


class GMSAService:
    @staticmethod
    def generateGMSANames(
        generatorDetails: GMSAGeneratorRequest, logger: PlatformLogger
    ) -> GMSANameGeneratorResponse:
        logger.info(
            f"generating GMSA name for input: {jsonable_encoder(generatorDetails)}"
        )

        hostname, domain = generateGMSAName(
            generatorDetails.spec.projectShorthand,
            generatorDetails.spec.role,
            generatorDetails.metadata.region,
            generatorDetails.metadata.environment,
            generatorDetails.metadata.island,
            generatorDetails.metadata.network,
        )

        print("here:\n")
        print(hostname, domain)

        return GMSANameGeneratorResponse(hostname=hostname, domain=domain)

    @staticmethod
    def createGMSAObject(spec: CreateGMSASpecs, logger: PlatformLogger):
        logger.info(f"Creating GMSA '{spec.accountName}' in '{spec.OUPath}'")

        return GMSARepository.createGMSAObject(spec=spec, logger=logger)
    
    @staticmethod
    def DeleteGMSAObject(spec: DeleteGMSASpecs, logger: PlatformLogger):
        logger.info(f"Deleting GMSA '{spec.accountName}'")

        return GMSARepository.DeleteGMSAObject(spec=spec, logger=logger)
    
    @staticmethod
    def UpdateGMSAObject(spec: UpdateGMSASpecs, logger: PlatformLogger):
        logger.info(f"Updating GMSA '{spec.accountName}'")

        return GMSARepository.DeleteGMSAObject(spec=spec, logger=logger)
