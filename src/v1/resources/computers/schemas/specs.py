from typing import Annotated

from pydantic import BaseModel, StringConstraints

from ..constants import COMPUTER_OBJ_MAX_CHARACTERS

class ComputerNameGeneratorSpecs(BaseModel):
    role: str
    instance: str
    projectShorthand: str


class CreateComputerObjectSpecs(BaseModel):
    computerName: Annotated[
        str,
        StringConstraints(max_length=COMPUTER_OBJ_MAX_CHARACTERS),
    ]
    OU: str


class RemoveComputerObjectSpecs(BaseModel):
    computerName: Annotated[
        str,
        StringConstraints(max_length=COMPUTER_OBJ_MAX_CHARACTERS),
    ]
    OU: str


class MoveComputerObjectSpecs(BaseModel):
    computerName: Annotated[
        str,
        StringConstraints(max_length=COMPUTER_OBJ_MAX_CHARACTERS),
    ]
    srcOU: str
    dstOU: str
