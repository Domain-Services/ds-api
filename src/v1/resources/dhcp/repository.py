from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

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


def _joined_ips(values):
    # list[IPvAnyAddress] -> "10.0.0.10,10.0.0.11" (the .ps1 splits on ',') / "" if None.
    return ",".join(str(v) for v in values) if values else ""


def _blank_to_empty(value):
    # Whitespace-only strings are treated as absent (the .ps1 drops the empty string),
    # so a blank value riding alongside a valid field isn't written to DHCP as spaces.
    return value if value and value.strip() else ""


def _run(script, **kwargs):
    return execute_script(resource="dhcp", psrp_server="dhcp", script=script, **kwargs)


def _option_kwargs(spec, scope_id):
    # shared kwargs for scope- and server-level Set-DhcpOptionValue.ps1
    # (server level passes scope_id="" so the script omits -ScopeId).
    return dict(
        ScopeId=scope_id,
        DhcpServer=spec.DhcpServer,
        DnsServers=_joined_ips(spec.DnsServers),
        Router=str(spec.Router) if spec.Router is not None else "",
        DnsDomain=_blank_to_empty(spec.DnsDomain),
        WinsServers=_joined_ips(spec.WinsServers),
        OptionId=str(spec.OptionId) if spec.OptionId is not None else "",
        Value=",".join(spec.Value) if spec.Value else "",
    )


class DhcpRepository:
    # ---------------------------------------------------------------- scope
    @staticmethod
    def createDhcpScope(spec: CreateDhcpScopeSpecs, logger: PlatformLogger):
        script = "Create-DhcpScope.ps1"
        logger.info(
            f"Executing script {script} to create dhcp scope '{spec.ScopeName}' between range '{spec.StartRange}' and '{spec.EndRange}' with subnet '{spec.SubnetMask}'"
        )
        return _run(
            script,
            ScopeName=spec.ScopeName,
            StartRange=str(spec.StartRange),
            EndRange=str(spec.EndRange),
            SubnetMask=str(spec.SubnetMask),
            Router=str(spec.Router),
            DhcpServer=str(spec.DhcpServer),
        )

    @staticmethod
    def deleteDhcpScope(spec: DeleteDhcpScopeSpecs, logger: PlatformLogger):
        script = "Delete-DhcpScope.ps1"
        logger.info(
            f"Executing script {script} to delete dhcp scope '{spec.ScopeId}' or '{spec.ScopeName}'"
        )
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            ScopeName=spec.ScopeName,
            DhcpServer=spec.DhcpServer,
        )

    @staticmethod
    def updateDhcpScope(spec: UpdateDhcpScopeSpecs, logger: PlatformLogger):
        script = "Set-DhcpScope.ps1"
        logger.info(f"Executing script {script} to update dhcp scope '{spec.ScopeId}'")
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            DhcpServer=spec.DhcpServer,
            Name=_blank_to_empty(spec.Name),
            Description=_blank_to_empty(spec.Description),
            LeaseDurationDays=str(spec.LeaseDurationDays)
            if spec.LeaseDurationDays is not None
            else "",
            State=spec.State.value if spec.State is not None else "",
        )

    # ---------------------------------------------------------- reservation
    @staticmethod
    def createDhcpReservation(
        spec: CreateDhcpReservationSpecs, logger: PlatformLogger
    ):
        script = "Add-DhcpReservation.ps1"
        logger.info(
            f"Executing script {script} to reserve '{spec.IPAddress}' for '{spec.ClientId}' in scope '{spec.ScopeId}'"
        )
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            IPAddress=str(spec.IPAddress),
            ClientId=spec.ClientId,
            DhcpServer=spec.DhcpServer,
            Name=_blank_to_empty(spec.Name),
            Description=_blank_to_empty(spec.Description),
            Type=spec.Type.value,
        )

    @staticmethod
    def updateDhcpReservation(
        spec: UpdateDhcpReservationSpecs, logger: PlatformLogger
    ):
        script = "Set-DhcpReservation.ps1"
        logger.info(
            f"Executing script {script} to update reservation '{spec.IPAddress}'"
        )
        return _run(
            script,
            IPAddress=str(spec.IPAddress),
            DhcpServer=spec.DhcpServer,
            ClientId=spec.ClientId or "",
            Name=_blank_to_empty(spec.Name),
            Description=_blank_to_empty(spec.Description),
            Type=spec.Type.value if spec.Type is not None else "",
        )

    @staticmethod
    def deleteDhcpReservation(
        spec: DeleteDhcpReservationSpecs, logger: PlatformLogger
    ):
        script = "Remove-DhcpReservation.ps1"
        logger.info(
            f"Executing script {script} to remove reservation '{spec.IPAddress}'"
        )
        return _run(
            script,
            IPAddress=str(spec.IPAddress),
            DhcpServer=spec.DhcpServer,
        )

    # -------------------------------------------------------------- options
    @staticmethod
    def setDhcpScopeOption(spec: SetDhcpScopeOptionSpecs, logger: PlatformLogger):
        script = "Set-DhcpOptionValue.ps1"
        logger.info(
            f"Executing script {script} to set scope option on '{spec.ScopeId}'"
        )
        return _run(script, **_option_kwargs(spec, str(spec.ScopeId)))

    @staticmethod
    def setDhcpServerOption(spec: SetDhcpServerOptionSpecs, logger: PlatformLogger):
        script = "Set-DhcpOptionValue.ps1"
        logger.info(f"Executing script {script} to set server option on '{spec.DhcpServer}'")
        return _run(script, **_option_kwargs(spec, ""))

    @staticmethod
    def removeDhcpScopeOption(
        spec: RemoveDhcpScopeOptionSpecs, logger: PlatformLogger
    ):
        script = "Remove-DhcpOptionValue.ps1"
        logger.info(
            f"Executing script {script} to remove option {spec.OptionId} on scope '{spec.ScopeId}'"
        )
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            OptionId=str(spec.OptionId),
            DhcpServer=spec.DhcpServer,
        )

    @staticmethod
    def removeDhcpServerOption(
        spec: RemoveDhcpServerOptionSpecs, logger: PlatformLogger
    ):
        script = "Remove-DhcpOptionValue.ps1"
        logger.info(
            f"Executing script {script} to remove server option {spec.OptionId}"
        )
        return _run(
            script,
            ScopeId="",
            OptionId=str(spec.OptionId),
            DhcpServer=spec.DhcpServer,
        )

    # ------------------------------------------------------------ exclusions
    @staticmethod
    def addDhcpExclusionRange(
        spec: AddDhcpExclusionRangeSpecs, logger: PlatformLogger
    ):
        script = "Add-DhcpExclusionRange.ps1"
        logger.info(
            f"Executing script {script} to exclude '{spec.StartRange}'-'{spec.EndRange}' in scope '{spec.ScopeId}'"
        )
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            StartRange=str(spec.StartRange),
            EndRange=str(spec.EndRange),
            DhcpServer=spec.DhcpServer,
        )

    @staticmethod
    def removeDhcpExclusionRange(
        spec: RemoveDhcpExclusionRangeSpecs, logger: PlatformLogger
    ):
        script = "Remove-DhcpExclusionRange.ps1"
        logger.info(
            f"Executing script {script} to remove exclusion '{spec.StartRange}'-'{spec.EndRange}' in scope '{spec.ScopeId}'"
        )
        return _run(
            script,
            ScopeId=str(spec.ScopeId),
            StartRange=str(spec.StartRange),
            EndRange=str(spec.EndRange),
            DhcpServer=spec.DhcpServer,
        )

    # ------------------------------------------------------------------ reads
    @staticmethod
    def getDhcpScopes(DhcpServer: str, logger: PlatformLogger):
        script = "Get-DhcpScopes.ps1"
        logger.info(f"Executing script {script} to list scopes on '{DhcpServer}'")
        return _run(script, DhcpServer=DhcpServer)

    @staticmethod
    def getDhcpReservations(DhcpServer: str, ScopeId: str, logger: PlatformLogger):
        script = "Get-DhcpReservations.ps1"
        logger.info(
            f"Executing script {script} to list reservations in scope '{ScopeId}'"
        )
        return _run(script, DhcpServer=DhcpServer, ScopeId=ScopeId)

    @staticmethod
    def getDhcpScopeOptions(DhcpServer: str, ScopeId: str, logger: PlatformLogger):
        script = "Get-DhcpOptionValues.ps1"
        logger.info(
            f"Executing script {script} to list options (scope '{ScopeId or 'server'}')"
        )
        return _run(script, DhcpServer=DhcpServer, ScopeId=ScopeId)

    @staticmethod
    def getDhcpExclusionRanges(
        DhcpServer: str, ScopeId: str, logger: PlatformLogger
    ):
        script = "Get-DhcpExclusionRanges.ps1"
        logger.info(
            f"Executing script {script} to list exclusions in scope '{ScopeId}'"
        )
        return _run(script, DhcpServer=DhcpServer, ScopeId=ScopeId)
