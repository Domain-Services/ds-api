from typing import Annotated

from fastapi import Query
from pydantic import BaseModel


class ComputerNameGeneratorResponse(BaseModel):
    hostname: Annotated[
        str,
        Query(
            description="The hostname of the server, also the name of the computer object in Active Directory"
        ),
    ]
    domain: Annotated[
        str,
        Query(
            description="Name of the Active Directory domain the computer object belongs to"
        ),
    ]
