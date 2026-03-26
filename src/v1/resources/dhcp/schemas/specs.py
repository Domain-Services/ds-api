from pydantic import BaseModel, Field
from pydantic.networks import IPvAnyAddress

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
