from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class UserRepository:
    @staticmethod
    def createUser(spec: CreateUserSpecs, logger: PlatformLogger):
        script = "Create-User.ps1"
        logger.info(
            f"Executing script {script} to create '{spec.samAccountName}' in '{spec.OU}'"
        )
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
            OU=spec.OU,
            password=spec.password,
        )

    @staticmethod
    def deleteUser(spec: DeleteUserSpecs, logger: PlatformLogger):
        script = "Delete-User.ps1"
        logger.info(f"Executing script {script} to delete '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def unlockUser(spec: UnlockUserSpecs, logger: PlatformLogger):
        script = "Unlock-User.ps1"
        logger.info(f"Executing script {script} to unlock '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def enableUser(spec: EnableUserSpecs, logger: PlatformLogger):
        script = "Enable-User.ps1"
        logger.info(f"Executing script {script} to enable '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def disableUser(spec: DisableUserSpecs, logger: PlatformLogger):
        script = "Disable-User.ps1"
        logger.info(f"Executing script {script} to disable '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def resetUserPassword(spec: ResetUserPasswordSpecs, logger: PlatformLogger):
        script = "Reset-User-Password.ps1"
        logger.info(
            f"Executing script {script} to reset password for '{spec.samAccountName}'"
        )
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
            newPassword=spec.newPassword,
        )
