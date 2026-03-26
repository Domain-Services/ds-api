from typing import Annotated
from pydantic import BaseModel, StringConstraints
from ..constants import GMSA_OBJ_MAX_CHARACTERS

class GMSANameGeneratorSpecs(BaseModel):
    role: str
    projectShorthand: str


class CreateGMSASpecs(BaseModel):
    accountName: Annotated[
        str,
        StringConstraints(max_length=GMSA_OBJ_MAX_CHARACTERS),
    ]
    accountDescription: str
    allowedPrincipals: str
    domain: str
    OUPath: str


class DeleteGMSASpecs(BaseModel):
    accountName: Annotated[
        str,
        StringConstraints(max_length=GMSA_OBJ_MAX_CHARACTERS),
    ]


class UpdateGMSASpecs(BaseModel):
    accountName: Annotated[
        str,
        StringConstraints(max_length=GMSA_OBJ_MAX_CHARACTERS),
    ]
    allowedPrincipals: str