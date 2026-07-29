import pytest
from pydantic import ValidationError

from src.v1.resources.dhcp.schemas.responses import DhcpOptionResponse
from src.v1.resources.dhcp.schemas.specs import (
    SetDhcpScopeOptionSpecs,
    UpdateDhcpScopeSpecs,
)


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


# --- empty string / empty list must not slip the "provide something" validators ---
def test_update_scope_rejects_empty_only_field():
    with pytest.raises(ValidationError):
        UpdateDhcpScopeSpecs(ScopeId="10.0.0.0", DhcpServer="d", Name="")


def test_update_scope_rejects_whitespace_only_field():
    with pytest.raises(ValidationError):
        UpdateDhcpScopeSpecs(ScopeId="10.0.0.0", DhcpServer="d", Name="   ")


def test_option_rejects_empty_named_field():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(ScopeId="10.0.0.0", DhcpServer="d", DnsDomain="")


def test_option_rejects_empty_value_list():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(ScopeId="10.0.0.0", DhcpServer="d", OptionId=6, Value=[])


# --- DHCPv4-only cmdlets: reject IPv6 at the boundary (422), not a downstream 502 ---
def test_ipv6_scope_id_rejected():
    with pytest.raises(ValidationError):
        UpdateDhcpScopeSpecs(ScopeId="fe80::1", DhcpServer="d", Name="x")


def test_ipv6_option_value_rejected():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(ScopeId="10.0.0.0", DhcpServer="d", DnsServers=["::1"])


# --- reserved option codes 0 (Pad) / 255 (End) are not settable ---
def test_option_code_rejects_reserved_end_255():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(ScopeId="10.0.0.0", DhcpServer="d", OptionId=255, Value=["x"])


# --- lease duration bounded so an oversized value 422s instead of overflowing (502) ---
def test_lease_duration_rejects_overflow():
    with pytest.raises(ValidationError):
        UpdateDhcpScopeSpecs(ScopeId="10.0.0.0", DhcpServer="d", LeaseDurationDays=4294967296)


# --- generic option Value must reject blank/whitespace elements ---
def test_option_value_rejects_blank_element():
    with pytest.raises(ValidationError):
        SetDhcpScopeOptionSpecs(ScopeId="10.0.0.0", DhcpServer="d", OptionId=15, Value=[""])
