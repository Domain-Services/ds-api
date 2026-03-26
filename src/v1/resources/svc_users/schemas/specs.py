from typing import Annotated

from pydantic import BaseModel, StringConstraints


class CreateSvcUserSpecs(BaseModel):
    accountName: str
    OU: str
    password: str

class DeleteSvcUserSpecs(BaseModel):
    accountName: str
