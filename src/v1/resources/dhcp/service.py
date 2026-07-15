import json

from t.logger import PlatformLogger

from .repository import DhcpRepository
from .schemas.specs import (
    AddDhcpExclusionRangeSpecs,
    CreateDhcpReservationSpecs,
    CreateDhcpScopeSpecs,
    DeleteDhcpReservationSpecs,
    DeleteDhcpScopeSpecs,
    RemoveDhcpExclusionRangeSpecs,
    RemoveDhcpScopeOptionSpecs,
    RemoveDhcpServerOptionSpecs,
    SetDhcpScopeOptionSpecs,
    SetDhcpServerOptionSpecs,
    UpdateDhcpReservationSpecs,
    UpdateDhcpScopeSpecs,
)


def _parse_json_list(result):
    # The read .ps1 emits JSON via ConvertTo-Json: a JSON array for many rows, a
    # bare object for a single row, and nothing/null for none. Normalise all three
    # to a list so the response_model (list[...]) always validates.
    raw = getattr(result, "stdout", result)
    if isinstance(raw, (list, dict)):
        data = raw
    else:
        text = (str(raw) if raw is not None else "").strip()
        data = json.loads(text) if text else []
    if data is None:
        return []
    return data if isinstance(data, list) else [data]


class DhcpScopeService:
    @staticmethod
    def createDhcpScope(spec: CreateDhcpScopeSpecs, logger: PlatformLogger):
        logger.info(
            f"Creating dhcp scope '{spec.ScopeName}' between range '{spec.StartRange}' and '{spec.EndRange}' with subnet '{spec.SubnetMask}'"
        )
        return DhcpRepository.createDhcpScope(spec=spec, logger=logger)

    @staticmethod
    def deleteDhcpScope(spec: DeleteDhcpScopeSpecs, logger: PlatformLogger):
        logger.info(f"deleting dhcp scope '{spec.ScopeId}' or '{spec.ScopeName}'")
        return DhcpRepository.deleteDhcpScope(spec=spec, logger=logger)

    @staticmethod
    def updateDhcpScope(spec: UpdateDhcpScopeSpecs, logger: PlatformLogger):
        logger.info(f"updating dhcp scope '{spec.ScopeId}'")
        return DhcpRepository.updateDhcpScope(spec=spec, logger=logger)

    @staticmethod
    def getDhcpScopes(DhcpServer: str, logger: PlatformLogger):
        logger.info(f"listing dhcp scopes on '{DhcpServer}'")
        return _parse_json_list(
            DhcpRepository.getDhcpScopes(DhcpServer=DhcpServer, logger=logger)
        )


class DhcpReservationService:
    @staticmethod
    def createDhcpReservation(
        spec: CreateDhcpReservationSpecs, logger: PlatformLogger
    ):
        logger.info(
            f"reserving '{spec.IPAddress}' for '{spec.ClientId}' in scope '{spec.ScopeId}'"
        )
        return DhcpRepository.createDhcpReservation(spec=spec, logger=logger)

    @staticmethod
    def updateDhcpReservation(
        spec: UpdateDhcpReservationSpecs, logger: PlatformLogger
    ):
        logger.info(f"updating reservation '{spec.IPAddress}'")
        return DhcpRepository.updateDhcpReservation(spec=spec, logger=logger)

    @staticmethod
    def deleteDhcpReservation(
        spec: DeleteDhcpReservationSpecs, logger: PlatformLogger
    ):
        logger.info(f"removing reservation '{spec.IPAddress}'")
        return DhcpRepository.deleteDhcpReservation(spec=spec, logger=logger)

    @staticmethod
    def getDhcpReservations(DhcpServer: str, ScopeId: str, logger: PlatformLogger):
        logger.info(f"listing reservations in scope '{ScopeId}'")
        return _parse_json_list(
            DhcpRepository.getDhcpReservations(
                DhcpServer=DhcpServer, ScopeId=ScopeId, logger=logger
            )
        )


class DhcpOptionService:
    @staticmethod
    def setDhcpScopeOption(spec: SetDhcpScopeOptionSpecs, logger: PlatformLogger):
        logger.info(f"setting scope option on '{spec.ScopeId}'")
        return DhcpRepository.setDhcpScopeOption(spec=spec, logger=logger)

    @staticmethod
    def setDhcpServerOption(spec: SetDhcpServerOptionSpecs, logger: PlatformLogger):
        logger.info(f"setting server option on '{spec.DhcpServer}'")
        return DhcpRepository.setDhcpServerOption(spec=spec, logger=logger)

    @staticmethod
    def removeDhcpScopeOption(
        spec: RemoveDhcpScopeOptionSpecs, logger: PlatformLogger
    ):
        logger.info(f"removing option {spec.OptionId} on scope '{spec.ScopeId}'")
        return DhcpRepository.removeDhcpScopeOption(spec=spec, logger=logger)

    @staticmethod
    def removeDhcpServerOption(
        spec: RemoveDhcpServerOptionSpecs, logger: PlatformLogger
    ):
        logger.info(f"removing server option {spec.OptionId}")
        return DhcpRepository.removeDhcpServerOption(spec=spec, logger=logger)

    @staticmethod
    def getDhcpScopeOptions(DhcpServer: str, ScopeId: str, logger: PlatformLogger):
        logger.info(f"listing options (scope '{ScopeId or 'server'}')")
        return _parse_json_list(
            DhcpRepository.getDhcpScopeOptions(
                DhcpServer=DhcpServer, ScopeId=ScopeId, logger=logger
            )
        )


class DhcpExclusionService:
    @staticmethod
    def addDhcpExclusionRange(
        spec: AddDhcpExclusionRangeSpecs, logger: PlatformLogger
    ):
        logger.info(
            f"excluding '{spec.StartRange}'-'{spec.EndRange}' in scope '{spec.ScopeId}'"
        )
        return DhcpRepository.addDhcpExclusionRange(spec=spec, logger=logger)

    @staticmethod
    def removeDhcpExclusionRange(
        spec: RemoveDhcpExclusionRangeSpecs, logger: PlatformLogger
    ):
        logger.info(
            f"removing exclusion '{spec.StartRange}'-'{spec.EndRange}' in scope '{spec.ScopeId}'"
        )
        return DhcpRepository.removeDhcpExclusionRange(spec=spec, logger=logger)

    @staticmethod
    def getDhcpExclusionRanges(
        DhcpServer: str, ScopeId: str, logger: PlatformLogger
    ):
        logger.info(f"listing exclusions in scope '{ScopeId}'")
        return _parse_json_list(
            DhcpRepository.getDhcpExclusionRanges(
                DhcpServer=DhcpServer, ScopeId=ScopeId, logger=logger
            )
        )
