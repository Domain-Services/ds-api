from enum import Enum
from typing import Annotated, List, Optional

from pydantic import BaseModel, Field, StringConstraints, model_validator
from pydantic.networks import IPvAnyAddress


# ------------------------------------------------------------------ existing
class CreateDhcpScopeSpecs(BaseModel):
    ScopeName: str
    StartRange: IPvAnyAddress
    EndRange: IPvAnyAddress
    SubnetMask: IPvAnyAddress
    Router: IPvAnyAddress
    DhcpServer: str


class DeleteDhcpScopeSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    ScopeName: str
    DhcpServer: str


# ------------------------------------------------------------------ shared
class ScopeState(str, Enum):
    ACTIVE = "Active"
    # MS spells the inactive state "InActive" (capital A) for -State.
    INACTIVE = "InActive"


class ReservationType(str, Enum):
    DHCP = "Dhcp"
    BOOTP = "Bootp"
    BOTH = "Both"


# MAC / client id: 6 hex octets, optional '-' or ':' separators (or none).
MacAddress = Annotated[
    str, StringConstraints(pattern=r"^([0-9A-Fa-f]{2}[-:]?){5}[0-9A-Fa-f]{2}$")
]

# DHCP option code (1 byte; 0/255 are reserved control codes).
OptionCode = Annotated[int, Field(ge=1, le=255)]


def _str_present(v) -> bool:
    # Validators must treat "" / "   " as absent, matching the repository (`or ""`) and
    # the .ps1 (`-ne ''`) — otherwise an empty string slips the "provide something" gate
    # and yields a silent no-op (or a 500 where the cmdlet needs a value).
    return v is not None and str(v).strip() != ""


def _list_present(v) -> bool:
    return v is not None and len(v) > 0


# ------------------------------------------------------------------ scope
class UpdateDhcpScopeSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    DhcpServer: str
    Name: Optional[str] = None
    Description: Optional[str] = None
    LeaseDurationDays: Optional[Annotated[int, Field(gt=0)]] = None
    State: Optional[ScopeState] = None

    @model_validator(mode="after")
    def _require_one_mutable(self):
        if not (
            _str_present(self.Name)
            or _str_present(self.Description)
            or self.LeaseDurationDays is not None
            or self.State is not None
        ):
            raise ValueError(
                "at least one of Name/Description/LeaseDurationDays/State must be provided"
            )
        return self


# --------------------------------------------------------------- reservation
class CreateDhcpReservationSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    IPAddress: IPvAnyAddress
    ClientId: MacAddress
    DhcpServer: str
    Name: Optional[str] = None
    Description: Optional[str] = None
    Type: ReservationType = ReservationType.BOTH


class UpdateDhcpReservationSpecs(BaseModel):
    # keyed on IPAddress (Set-DhcpServerv4Reservation identifies by IP, not ScopeId)
    IPAddress: IPvAnyAddress
    DhcpServer: str
    ClientId: Optional[MacAddress] = None
    Name: Optional[str] = None
    Description: Optional[str] = None
    Type: Optional[ReservationType] = None

    @model_validator(mode="after")
    def _require_one_mutable(self):
        if not (
            _str_present(self.ClientId)
            or _str_present(self.Name)
            or _str_present(self.Description)
            or self.Type is not None
        ):
            raise ValueError(
                "at least one of ClientId/Name/Description/Type must be provided"
            )
        return self


class DeleteDhcpReservationSpecs(BaseModel):
    # by IPAddress only — never a bare ScopeId (which would wipe the whole scope).
    IPAddress: IPvAnyAddress
    DhcpServer: str


# -------------------------------------------------------------------- options
class _DhcpOptionSetBase(BaseModel):
    DhcpServer: str
    # named convenience (map to -DnsServer/-Router/-DnsDomain/-WinsServer)
    DnsServers: Optional[List[IPvAnyAddress]] = None
    Router: Optional[IPvAnyAddress] = None
    DnsDomain: Optional[str] = None
    WinsServers: Optional[List[IPvAnyAddress]] = None
    # generic escape hatch (map to -OptionId -Value)
    OptionId: Optional[OptionCode] = None
    Value: Optional[List[str]] = None

    @model_validator(mode="after")
    def _exactly_one_mode(self):
        # Generic mode: OptionId and a NON-EMPTY Value list, together. An empty Value
        # list (or one without the other) is a degenerate write, not a valid option.
        if (self.OptionId is not None) and not _list_present(self.Value):
            raise ValueError("OptionId requires a non-empty Value list")
        if _list_present(self.Value) and self.OptionId is None:
            raise ValueError("Value requires OptionId")
        # Value elements are transported comma-joined and re-split in PowerShell, so a
        # literal comma inside one element would be silently split into two values.
        if self.Value is not None and any("," in v for v in self.Value):
            raise ValueError("option Value elements must not contain a comma")
        # Named mode: effective-emptiness so ""/[] don't slip the gate (they would
        # reach the .ps1 as "" and be dropped -> a degenerate no-option write / 500).
        has_named = (
            _list_present(self.DnsServers)
            or self.Router is not None
            or _str_present(self.DnsDomain)
            or _list_present(self.WinsServers)
        )
        has_generic = self.OptionId is not None and _list_present(self.Value)
        if has_named and has_generic:
            raise ValueError(
                "provide EITHER named option fields OR OptionId+Value, not both"
            )
        if not has_named and not has_generic:
            raise ValueError(
                "provide named option fields (DnsServers/Router/DnsDomain/WinsServers) or OptionId+Value"
            )
        return self


class SetDhcpScopeOptionSpecs(_DhcpOptionSetBase):
    ScopeId: IPvAnyAddress


class SetDhcpServerOptionSpecs(_DhcpOptionSetBase):
    pass


class RemoveDhcpScopeOptionSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    OptionId: OptionCode
    DhcpServer: str


class RemoveDhcpServerOptionSpecs(BaseModel):
    OptionId: OptionCode
    DhcpServer: str


# ----------------------------------------------------------------- exclusions
class AddDhcpExclusionRangeSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    StartRange: IPvAnyAddress
    EndRange: IPvAnyAddress
    DhcpServer: str


class RemoveDhcpExclusionRangeSpecs(BaseModel):
    ScopeId: IPvAnyAddress
    StartRange: IPvAnyAddress
    EndRange: IPvAnyAddress
    DhcpServer: str
