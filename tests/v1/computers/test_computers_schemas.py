import pytest
from pydantic import ValidationError

from src.v1.resources.computers.schemas.specs import (
    CreateComputerObjectSpecs,
    MoveComputerObjectSpecs,
    RemoveComputerObjectSpecs,
)


def test_long_computer_name_accepted():
    # names longer than the old 15-char NetBIOS cap are now allowed
    spec = CreateComputerObjectSpecs(computerName="a" * 40, OU="OU=X,DC=c,DC=m")
    assert spec.computerName == "a" * 40


def test_long_name_accepted_on_move_and_remove():
    assert (
        MoveComputerObjectSpecs(computerName="b" * 30, srcOU="a", dstOU="c").computerName
        == "b" * 30
    )
    assert (
        RemoveComputerObjectSpecs(computerName="c" * 25, OU="a").computerName == "c" * 25
    )


def test_missing_required_field_still_rejected():
    with pytest.raises(ValidationError):
        CreateComputerObjectSpecs(computerName="host01")  # OU missing
