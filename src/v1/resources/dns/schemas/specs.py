from typing import Annotated, Literal, Optional, Union

from pydantic import BaseModel, Field, StringConstraints
from pydantic.networks import IPv4Address, IPvAnyAddress

NonEmptyStr = Annotated[str, StringConstraints(min_length=1)]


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


# ------------------------------------------------------------------ bulk CSV
# One model per record type; the CSV `type` column selects the model (discriminated
# union). `data` is the type-specific value (A=IPv4, CNAME/PTR=FQDN, TXT=text, MX=exchange).
class BulkDnsARow(BaseModel):
    type: Literal["A"]
    name: NonEmptyStr
    zone: NonEmptyStr
    data: IPv4Address  # A records are IPv4 (Add-DnsServerResourceRecordA)
    createPTR: bool = False
    ttl: Optional[Annotated[int, Field(ge=0, le=2147483647)]] = None


class BulkDnsCNAMERow(BaseModel):
    type: Literal["CNAME"]
    name: NonEmptyStr
    zone: NonEmptyStr
    data: NonEmptyStr  # target FQDN (HostNameAlias)
    ttl: Optional[Annotated[int, Field(ge=0, le=2147483647)]] = None


class BulkDnsPTRRow(BaseModel):
    type: Literal["PTR"]
    name: NonEmptyStr  # reverse host part
    zone: NonEmptyStr  # reverse zone
    data: NonEmptyStr  # PtrDomainName (target FQDN)
    ttl: Optional[Annotated[int, Field(ge=0, le=2147483647)]] = None


class BulkDnsTXTRow(BaseModel):
    type: Literal["TXT"]
    name: NonEmptyStr
    zone: NonEmptyStr
    data: NonEmptyStr  # descriptive text
    ttl: Optional[Annotated[int, Field(ge=0, le=2147483647)]] = None


class BulkDnsMXRow(BaseModel):
    type: Literal["MX"]
    name: NonEmptyStr
    zone: NonEmptyStr
    data: NonEmptyStr  # mail-exchange FQDN
    preference: Annotated[int, Field(ge=0, le=65535)]
    ttl: Optional[Annotated[int, Field(ge=0, le=2147483647)]] = None


BulkDnsRow = Annotated[
    Union[
        BulkDnsARow,
        BulkDnsCNAMERow,
        BulkDnsPTRRow,
        BulkDnsTXTRow,
        BulkDnsMXRow,
    ],
    Field(discriminator="type"),
]
