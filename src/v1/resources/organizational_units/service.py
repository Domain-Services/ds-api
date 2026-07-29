from t.logger import PlatformLogger

from .repository import OrganizationalUnitRepository
from .schemas.specs import (
    CreateOrganizationalUnitSpecs,
    DelegateAceOrganizationalUnitSpecs,
    DelegateOrganizationalUnitSpecs,
    DeleteOrganizationalUnitSpecs,
    MoveOrganizationalUnitSpecs,
    ProtectOrganizationalUnitSpecs,
    RenameOrganizationalUnitSpecs,
    RevokeOrganizationalUnitSpecs,
    SetOrganizationalUnitPropertiesSpecs,
    UnprotectOrganizationalUnitSpecs,
)


class OrganizationalUnitService:
    @staticmethod
    def createOu(spec: CreateOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Creating OU '{spec.name}' in '{spec.path}'")
        return OrganizationalUnitRepository.createOu(spec=spec, logger=logger)

    @staticmethod
    def deleteOu(spec: DeleteOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Deleting OU '{spec.ou}' (recursive={spec.recursive})")
        return OrganizationalUnitRepository.deleteOu(spec=spec, logger=logger)

    @staticmethod
    def renameOu(spec: RenameOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Renaming OU '{spec.ou}' to '{spec.newName}'")
        return OrganizationalUnitRepository.renameOu(spec=spec, logger=logger)

    @staticmethod
    def moveOu(spec: MoveOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Moving OU '{spec.ou}' to '{spec.targetPath}'")
        return OrganizationalUnitRepository.moveOu(spec=spec, logger=logger)

    @staticmethod
    def setOuProperties(
        spec: SetOrganizationalUnitPropertiesSpecs, logger: PlatformLogger
    ):
        logger.info(f"Setting properties on OU '{spec.ou}'")
        return OrganizationalUnitRepository.setOuProperties(spec=spec, logger=logger)

    @staticmethod
    def protectOu(spec: ProtectOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Protecting OU '{spec.ou}' from accidental deletion")
        return OrganizationalUnitRepository.protectOu(spec=spec, logger=logger)

    @staticmethod
    def unprotectOu(spec: UnprotectOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Unprotecting OU '{spec.ou}' from accidental deletion")
        return OrganizationalUnitRepository.unprotectOu(spec=spec, logger=logger)

    @staticmethod
    def delegateOu(spec: DelegateOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(
            f"Delegating '{spec.task.value}' to '{spec.principal}' on OU '{spec.ou}'"
        )
        return OrganizationalUnitRepository.delegateOu(spec=spec, logger=logger)

    @staticmethod
    def delegateOuAce(spec: DelegateAceOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(
            f"Applying {spec.accessControlType.value} {spec.rights.value} ACE for '{spec.principal}' on OU '{spec.ou}'"
        )
        return OrganizationalUnitRepository.delegateOuAce(spec=spec, logger=logger)

    @staticmethod
    def revokeOu(spec: RevokeOrganizationalUnitSpecs, logger: PlatformLogger):
        logger.info(f"Revoking permissions for '{spec.principal}' on OU '{spec.ou}'")
        return OrganizationalUnitRepository.revokeOu(spec=spec, logger=logger)
