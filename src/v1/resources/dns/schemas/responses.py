from typing import Annotated

from fastapi import Query
from pydantic import BaseModel


# TODO: maybe? match platform response
class DnsGeneratorResponse(BaseModel):
    recordName: Annotated[
        str,
        Query(description="The DNS adress, without the suffix of the DNS zone"),
    ]
    zone: Annotated[str, Query(description="DNS zone the record should be created in")]
    fqdn: Annotated[str, Query(description="The 'full name' of the DNS adress")]
