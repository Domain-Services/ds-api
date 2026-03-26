from t.logger import PlatformLogger

from .repository import DhcpRepository

from .schemas.specs import (
    CreateDhcpScopeSpecs,
    DeleteDhcpScopeSpecs
)


class DhcpScopeService:
    @staticmethod
    def createDhcpScope(spec: CreateDhcpScopeSpecs, logger: PlatformLogger):
        logger.info(f"Creating dhcp scope '{spec.ScopeName}' between range '{spec.StartRange}' and '{spec.EndRange}' with subnet '{spec.SubnetMask}'")

        return DhcpRepository.createDhcpScope(spec=spec, logger=logger)

    @staticmethod
    def deleteDhcpScope(spec: DeleteDhcpScopeSpecs, logger: PlatformLogger):
        logger.info(f"deleting dhcp scope '{spec.ScopeId}' or '{spec.ScopeName}'")

        return DhcpRepository.deleteDhcpScope(spec=spec, logger=logger)

