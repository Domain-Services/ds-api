import pytest
from pydantic import ValidationError

from src.v1.resources.gmsa.schemas.specs import CreateGMSASpecs, DeleteGMSASpecs


def test_long_gmsa_name_accepted():
    # gMSA names longer than the old 15-char cap are now allowed
    spec = CreateGMSASpecs(
        accountName="g" * 40,
        accountDescription="d",
        allowedPrincipals="p",
        domain="corp",
        OUPath="OU=X",
    )
    assert spec.accountName == "g" * 40


def test_long_gmsa_name_accepted_on_delete():
    assert DeleteGMSASpecs(accountName="s" * 30).accountName == "s" * 30


def test_missing_required_field_still_rejected():
    with pytest.raises(ValidationError):
        CreateGMSASpecs(
            accountName="svc",
            accountDescription="d",
            allowedPrincipals="p",
            domain="corp",
        )  # OUPath missing
