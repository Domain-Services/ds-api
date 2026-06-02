from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateDhcpScopeSpecs,
    DeleteDhcpScopeSpecs
)


class DhcpRepository:
    @staticmethod
    def createDhcpScope(spec: CreateDhcpScopeSpecs, logger: PlatformLogger):
        script = "Create-DhcpScope.ps1"

        logger.info(
            f"Executing script {script} to create dhcp scope '{spec.ScopeName}' between range '{spec.StartRange}' and '{spec.EndRange}' with subnet '{spec.SubnetMask}'"
        )

        return execute_script(
            resource="dhcp",
            psrp_server="dhcp",
            script=script,
            ScopeName= spec.ScopeName,
            StartRange= str(spec.StartRange),
            EndRange= str(spec.EndRange),
            SubnetMask= str(spec.SubnetMask),
            Router= str(spec.Router),
            DhcpServer= str(spec.DhcpServer)
        )

    @staticmethod
    def deleteDhcpScope(spec: DeleteDhcpScopeSpecs, logger: PlatformLogger):
        script = "Delete-DhcpScope.ps1"

        logger.info(
            f"Executing script {script} to delete dhcp scope '{spec.ScopeId}' or '{spec.ScopeName}'"
        )

        return execute_script(
            resource="dhcp",
            psrp_server="dhcp",
            script=script,
            ScopeId=str(spec.ScopeId),
            ScopeName=spec.ScopeName,
            DhcpServer=spec.DhcpServer
        )
