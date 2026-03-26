from typing import Annotated, Literal

from pydantic import BaseModel, Field
from pydantic.networks import IPvAnyAddress


class CreateDNSARecordSpec(BaseModel):
    name: str
    IPv4Address: Annotated[IPvAnyAddress, "Target IP address"]
    zone: str
    createPTR: Annotated[bool, Field(default=False)]


class CreateDNSCNAMERecordSpec(BaseModel):
    name: str
    FQDNAddress: str
    zone: str


class DeleteDNSARecordSpec(BaseModel):
    name: str
    zone: str


class DeleteDNSCNAMERecordSpec(BaseModel):
    name: str
    zone: str


class DnsGeneratorSpec(BaseModel):
    role: str
    instance: str
    projectShorthand: str
