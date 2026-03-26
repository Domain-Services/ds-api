from typing import Annotated, Literal

from fastapi import Query
from t.schemas import MetadataRequest

from ..dictioneries import environments, islands, locations, networks, spaces


class GeneratorMetadata(MetadataRequest):
    # TODO allign metadata
    project: Annotated[str, Query(description="Name of the project")]
    region: Literal[*locations]
    environment: Literal[*environments]
    network: Literal[*networks]
    space: Literal[*spaces]
    island: Literal[*islands] = "noIsland"
