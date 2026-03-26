from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateComputerObjectSpecs,
    MoveComputerObjectSpecs,
    RemoveComputerObjectSpecs,
)


class ComputersRepository:
    @staticmethod
    def createComputerObject(spec: CreateComputerObjectSpecs, logger: PlatformLogger):
        script = "Create-ComputerObject.ps1"

        logger.info(
            f"Executing script {script} to create '{spec.computerName}' in '{spec.OU}'"
        )

        return execute_script(
            resource="computers",
            script=script,
            computerName=spec.computerName,
            OU=spec.OU,
        )

    @staticmethod
    def removeComputerObject(spec: RemoveComputerObjectSpecs, logger: PlatformLogger):
        script = "Remove-ComputerObject.ps1"

        logger.info(
            f"Executing script {script} to remove '{spec.computerName}' from '{spec.OU}'"
        )

        return execute_script(
            resource="computers",
            script=script,
            computerName=spec.computerName,
            OU=spec.OU,
        )

    @staticmethod
    def moveComputerObject(spec: MoveComputerObjectSpecs, logger: PlatformLogger):
        script = "Move-ComputerObject.ps1"

        logger.info(
            f"Executing script {script} to move '{spec.computerName}' from '{spec.srcOU} to '{spec.dstOU}'"
        )

        return execute_script(
            resource="computers",
            script=script,
            computerName=spec.computerName,
            srcOU=spec.srcOU,
            dstOU=spec.dstOU,
        )
