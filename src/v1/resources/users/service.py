from t.logger import PlatformLogger

from .repository import UserRepository
from .schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class UserService:
    @staticmethod
    def createUser(spec: CreateUserSpecs, logger: PlatformLogger):
        logger.info(f"Creating user '{spec.samAccountName}' in '{spec.OU}'")
        return UserRepository.createUser(spec=spec, logger=logger)

    @staticmethod
    def deleteUser(spec: DeleteUserSpecs, logger: PlatformLogger):
        logger.info(f"Deleting user '{spec.samAccountName}'")
        return UserRepository.deleteUser(spec=spec, logger=logger)

    @staticmethod
    def unlockUser(spec: UnlockUserSpecs, logger: PlatformLogger):
        logger.info(f"Unlocking user '{spec.samAccountName}'")
        return UserRepository.unlockUser(spec=spec, logger=logger)

    @staticmethod
    def enableUser(spec: EnableUserSpecs, logger: PlatformLogger):
        logger.info(f"Enabling user '{spec.samAccountName}'")
        return UserRepository.enableUser(spec=spec, logger=logger)

    @staticmethod
    def disableUser(spec: DisableUserSpecs, logger: PlatformLogger):
        logger.info(f"Disabling user '{spec.samAccountName}'")
        return UserRepository.disableUser(spec=spec, logger=logger)

    @staticmethod
    def resetUserPassword(spec: ResetUserPasswordSpecs, logger: PlatformLogger):
        logger.info(f"Resetting password for user '{spec.samAccountName}'")
        return UserRepository.resetUserPassword(spec=spec, logger=logger)
