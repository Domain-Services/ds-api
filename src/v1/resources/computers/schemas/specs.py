from pydantic import BaseModel


class ComputerNameGeneratorSpecs(BaseModel):
    role: str
    instance: str
    projectShorthand: str


class CreateComputerObjectSpecs(BaseModel):
    # No length cap: AD enforces its own limits (NetBIOS truncation / sAMAccountName)
    # at runtime. Names longer than the legacy 15-char NetBIOS limit are allowed.
    computerName: str
    OU: str


class RemoveComputerObjectSpecs(BaseModel):
    computerName: str
    OU: str


class MoveComputerObjectSpecs(BaseModel):
    computerName: str
    srcOU: str
    dstOU: str
