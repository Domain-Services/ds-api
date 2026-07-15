import pytest
from pydantic import ValidationError

from src.v1.resources.dhcp.schemas.responses import DhcpOptionResponse
from src.v1.resources.dhcp.schemas.specs import SetDhcpScopeOptionSpecs


# --- DhcpOptionResponse.Value must tolerate PowerShell's numeric / scalar JSON ---
def test_option_response_coerces_numeric_value():
    assert DhcpOptionResponse(Value=[43200]).Value == ["43200"]


def test_option_response_coerces_scalar_value():
    # PowerShell can unwrap a single-element array to a bare scalar
    assert DhcpOptionResponse(Value=43200).Value == ["43200"]


def test_option_response_none_value():
    assert DhcpOptionResponse(Value=None).Value is None


# --- generic option Value must reject an embedded comma (the transport delimiter) ---
def test_option_value_rejects_embedded_comma():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(
            ScopeId="10.0.0.0", DhcpServer="d", OptionId=252, Value=["a,b"]
        )


def test_option_value_accepts_separate_elements():
    spec = SetDhcpScopeOptionSpecs(
        ScopeId="10.0.0.0", DhcpServer="d", OptionId=252, Value=["a", "b"]
    )
    assert spec.Value == ["a", "b"]
