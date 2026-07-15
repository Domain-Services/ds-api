from typing import List, Optional

from pydantic import BaseModel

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


class DhcpExclusionRangeResponse(BaseModel):
    ScopeId: Optional[str] = None
    StartRange: Optional[str] = None
    EndRange: Optional[str] = None
