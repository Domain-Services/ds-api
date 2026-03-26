from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateSvcUserSpecs,
    DeleteSvcUserSpecs,
)
class SvcRepository:
    @staticmethod
    def createSvcUser(spec: CreateSvcUserSpecs, logger: PlatformLogger):
        script = "Create-Svc-User.ps1"

        logger.info(
            f"Executing script {script} to create '{spec.accountName}' in '{spec.OU}' "
        )

        return execute_script(
            resource="svc_users",
            script=script,
            accountName=spec.accountName,
            OU=spec.OU,
            password=spec.password
        )

    @staticmethod
    def deleteSvcUser(spec: DeleteSvcUserSpecs, logger: PlatformLogger):
        script = "Delete-Svc-User.ps1"

        logger.info(
            f"Executing script {script} to remove '{spec.accountName}'"
        )

        return execute_script(
            resource="svc_users",
            script=script,
            accountName=spec.accountName
        )
