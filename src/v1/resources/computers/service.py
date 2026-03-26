# from src.v1.computers.repository import ComputerRepository
from fastapi.encoders import jsonable_encoder
from t.logger import PlatformLogger

from src.v1.naming_standard.generator import generate_computer_name

from .repository import ComputersRepository
from .schemas.requests import ComputerNameGeneratorRequest
from .schemas.responses import ComputerNameGeneratorResponse
from .schemas.specs import (
    CreateComputerObjectSpecs,
    MoveComputerObjectSpecs,
    RemoveComputerObjectSpecs,
)


class ComputerService:
    @staticmethod
    def generateNames(
        generatorDetails: ComputerNameGeneratorRequest, logger: PlatformLogger
    ) -> ComputerNameGeneratorResponse:
        logger.info(
            f"generating computer name for input: {jsonable_encoder(generatorDetails)}"
        )

        # TODO: make it less ugly
        hostname, domain = generate_computer_name(
            generatorDetails.spec.projectShorthand,
            generatorDetails.spec.role,
            generatorDetails.spec.instance,
            generatorDetails.metadata.region,
            generatorDetails.metadata.environment,
            generatorDetails.metadata.island,
            generatorDetails.metadata.network,
        )

        return ComputerNameGeneratorResponse(hostname=hostname, domain=domain)

    @staticmethod
    def createComputerObject(spec: CreateComputerObjectSpecs, logger: PlatformLogger):
        logger.info(f"Creating computer '{spec.computerName}' in '{spec.OU}'")

        return ComputersRepository.createComputerObject(spec=spec, logger=logger)

    @staticmethod
    def removeComputerObject(spec: RemoveComputerObjectSpecs, logger: PlatformLogger):
        logger.info(f"Removing computer '{spec.computerName}' from '{spec.OU}'")

        return ComputersRepository.removeComputerObject(spec=spec, logger=logger)

    @staticmethod
    def moveComputerObject(spec: MoveComputerObjectSpecs, logger: PlatformLogger):
        logger.info(
            f"Moving computer '{spec.computerName}' from '{spec.srcOU}' to '{spec.dstOU}'"
        )

        return ComputersRepository.moveComputerObject(spec=spec, logger=logger)
