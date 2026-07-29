from pydantic import BaseModel


class GMSANameGeneratorSpecs(BaseModel):
    role: str
    projectShorthand: str


class CreateGMSASpecs(BaseModel):
    # No length cap: AD enforces its own limits at runtime (see computers/specs).
    accountName: str
    accountDescription: str
    allowedPrincipals: str
    domain: str
    OUPath: str


class DeleteGMSASpecs(BaseModel):
    accountName: str


class UpdateGMSASpecs(BaseModel):
    accountName: str
    allowedPrincipals: str
