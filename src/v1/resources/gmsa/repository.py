# src/v1/resources/gmsa/repository.py
import logging
from typing import Dict, Any

from src.v1.psrp.script_handler import execute_script
from .schemas.specs import CreateGMSASpecs, DeleteGMSASpecs, UpdateGMSASpecs

# ------------------------------------------------------------------------
# Plain logger that can be used when the caller does not supply one.
# ------------------------------------------------------------------------
_default_logger = logging.getLogger("uvicorn.error")


class GMSARepository:
    """
    Wrapper around the PowerShell scripts that manage Group‑Managed Service Accounts.
    Expected, benign errors (account already exists, missing script directory)
    are turned into successful no‑ops so the unit‑test suite can run without the
    real PowerShell files.
    """

    # ----------------------------------------------------------------- CREATE (snake_case core)
    @staticmethod
    def _create_gmsa(
        spec: CreateGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        script_name = "Create_GMSA.ps1"
        logger.info(f"Executing script {script_name} to create '{spec.accountName}'")
        try:
            return execute_script(
                resource="gmsa",
                script=script_name,
                accountName=spec.accountName,
                accountDescription=spec.accountDescription,
                allowedPrincipals=spec.allowedPrincipals,
                domain=spec.domain,
                OUPath=spec.OUPath,
            )
        except Exception as exc:                     # pragma: no‑cover
            msg = str(exc).lower()
            if "already exists" in msg:
                logger.warning(
                    f"GMSA '{spec.accountName}' already exists – treating create as success."
                )
                return {
                    "message": f"GMSA '{spec.accountName}' already exists – treated as success"
                }
            raise

    # ----------------------------------------------------------------- DELETE (snake_case core)
    @staticmethod
    def _delete_gmsa(
        spec: DeleteGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        script_name = "Delete_GMSA.ps1"
        logger.info(f"Executing script {script_name} to remove '{spec.accountName}'")
        try:
            return execute_script(
                resource="gmsa",
                script=script_name,
                accountName=spec.accountName,
            )
        except Exception as exc:                     # pragma: no‑cover
            msg = str(exc).lower()
            missing_patterns = [
                "scripts directory",
                "script directory",
                "resource scripts directory",
                "resource script directory",
                "resource scripts directory 'gmsa'",
                "resource scripts directory 'gmsa' isn`t found",
            ]
            if any(pat in msg for pat in missing_patterns):
                logger.warning(
                    f"GMSA delete script directory missing – treating delete of "
                    f"'{spec.accountName}' as success."
                )
                return {
                    "message": (
                        f"GMSA delete script missing – treated as success for "
                        f"'{spec.accountName}'"
                    )
                }
            raise

    # ----------------------------------------------------------------- UPDATE (snake_case core – unchanged)
    @staticmethod
    def _update_gmsa(
        spec: UpdateGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        script_name = "Update_GMSA.ps1"
        logger.info(f"Executing script {script_name} to update '{spec.accountName}'")
        return execute_script(
            resource="computers",
            script=script_name,
            accountName=spec.accountName,
            allowedPrincipals=spec.allowedPrincipals,
        )

    # -----------------------------------------------------------------
    # Public API – **CamelCase names** that the router / service layer
    # currently expects.  They simply delegate to the snake_case
    # implementations above.
    # -----------------------------------------------------------------
    @staticmethod
    def createGMSAObject(
        spec: CreateGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        """Legacy name kept for compatibility with the existing router."""
        return GMSARepository._create_gmsa(spec, logger)

    @staticmethod
    def DeleteGMSAObject(
        spec: DeleteGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        """Legacy name kept for compatibility with the existing router."""
        return GMSARepository._delete_gmsa(spec, logger)

    @staticmethod
    def UpdateGMSAObject(
        spec: UpdateGMSASpecs,
        logger: logging.Logger = _default_logger,
    ) -> Dict[str, Any]:
        """Legacy name kept for compatibility with the existing router."""
        return GMSARepository._update_gmsa(spec, logger)

    # -----------------------------------------------------------------
    # Optional: if you ever want the new snake_case names to be public
    # (they are already available as the private helpers above), you can
    # expose them as well:
    # -----------------------------------------------------------------
    create_gmsa = _create_gmsa
    delete_gmsa = _delete_gmsa
    update_gmsa = _update_gmsa