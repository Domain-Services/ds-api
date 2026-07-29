from typing import List, Optional

from pydantic import BaseModel, field_validator

# Fields are lenient (Optional / str) — shapes come from the DhcpServer module's
# JSON output via ConvertTo-Json, which varies by row and PowerShell version.


class DhcpScopeResponse(BaseModel):
    ScopeId: Optional[str] = None
    Name: Optional[str] = None
    StartRange: Optional[str] = None
    EndRange: Optional[str] = None
    SubnetMask: Optional[str] = None
    State: Optional[str] = None
    LeaseDuration: Optional[str] = None


class DhcpReservationResponse(BaseModel):
    ScopeId: Optional[str] = None
    IPAddress: Optional[str] = None
    ClientId: Optional[str] = None
    Name: Optional[str] = None
    Description: Optional[str] = None
    Type: Optional[str] = None


class DhcpOptionResponse(BaseModel):
    OptionId: Optional[int] = None
    Name: Optional[str] = None
    Value: Optional[List[str]] = None
    ScopeId: Optional[str] = None

    @field_validator("Value", mode="before")
    @classmethod
    def _coerce_value(cls, v):
        # DHCP option values can be numeric (JSON number) or a bare scalar (PowerShell
        # unwraps a single-element array), which would fail List[str] and 500 the read.
        # Normalise anything to a list of strings.
        if v is None:
            return None
        if not isinstance(v, list):
            v = [v]
        return [str(x) for x in v]


class DhcpExclusionRangeResponse(BaseModel):
    ScopeId: Optional[str] = None
    StartRange: Optional[str] = None
    EndRange: Optional[str] = None
