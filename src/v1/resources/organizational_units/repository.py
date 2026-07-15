from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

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

RESOURCE = "organizational_units"


def _blank_to_empty(value):
    # A whitespace-only value would otherwise overwrite the real AD attribute with
    # spaces (the .ps1 only skips the exactly-empty string). Treat it as absent —
    # this matches the set-properties validator, which counts whitespace as absent.
    return value if value and value.strip() else ""


class OrganizationalUnitRepository:
    @staticmethod
    def createOu(spec: CreateOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Create-OU.ps1"
        logger.info(
            f"Executing script {script} to create OU '{spec.name}' in '{spec.path}'"
        )
        # ponytail: bools marshaled as str ("True"/"False") because escape_kwargs +
        # Jinja only handle strings cleanly; the .ps1 parses them with -eq 'True'.
        return execute_script(
            resource=RESOURCE,
            script=script,
            name=spec.name,
            path=spec.path,
            description=_blank_to_empty(spec.description),
            protected=str(spec.protected),
        )

    @staticmethod
    def deleteOu(spec: DeleteOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Delete-OU.ps1"
        logger.info(
            f"Executing script {script} to delete OU '{spec.ou}' (recursive={spec.recursive})"
        )
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            recursive=str(spec.recursive),
        )

    @staticmethod
    def renameOu(spec: RenameOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Rename-OU.ps1"
        logger.info(f"Executing script {script} to rename OU '{spec.ou}' to '{spec.newName}'")
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            newName=spec.newName,
        )

    @staticmethod
    def moveOu(spec: MoveOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Move-OU.ps1"
        logger.info(f"Executing script {script} to move OU '{spec.ou}' to '{spec.targetPath}'")
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            targetPath=spec.targetPath,
        )

    @staticmethod
    def setOuProperties(
        spec: SetOrganizationalUnitPropertiesSpecs, logger: PlatformLogger
    ):
        script = "Set-OU-Properties.ps1"
        logger.info(f"Executing script {script} to set properties on OU '{spec.ou}'")
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            description=_blank_to_empty(spec.description),
            managedBy=_blank_to_empty(spec.managedBy),
        )

    @staticmethod
    def protectOu(spec: ProtectOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Protect-OU.ps1"
        logger.info(f"Executing script {script} to protect OU '{spec.ou}'")
        return execute_script(resource=RESOURCE, script=script, ou=spec.ou)

    @staticmethod
    def unprotectOu(spec: UnprotectOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Unprotect-OU.ps1"
        logger.info(f"Executing script {script} to unprotect OU '{spec.ou}'")
        return execute_script(resource=RESOURCE, script=script, ou=spec.ou)

    @staticmethod
    def delegateOu(spec: DelegateOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Delegate-OU.ps1"
        logger.info(
            f"Executing script {script} to delegate '{spec.task.value}' to '{spec.principal}' on '{spec.ou}'"
        )
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            principal=spec.principal,
            task=spec.task.value,
        )

    @staticmethod
    def delegateOuAce(spec: DelegateAceOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Delegate-OU-Ace.ps1"
        logger.info(
            f"Executing script {script} to apply {spec.accessControlType.value} {spec.rights.value} ACE for '{spec.principal}' on '{spec.ou}'"
        )
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            principal=spec.principal,
            rights=spec.rights.value,
            accessControlType=spec.accessControlType.value,
            objectType=spec.objectType or "",
            inheritanceType=spec.inheritanceType.value,
            inheritedObjectType=spec.inheritedObjectType or "",
        )

    @staticmethod
    def revokeOu(spec: RevokeOrganizationalUnitSpecs, logger: PlatformLogger):
        script = "Revoke-OU.ps1"
        logger.info(
            f"Executing script {script} to revoke permissions for '{spec.principal}' on '{spec.ou}'"
        )
        return execute_script(
            resource=RESOURCE,
            script=script,
            ou=spec.ou,
            principal=spec.principal,
        )
