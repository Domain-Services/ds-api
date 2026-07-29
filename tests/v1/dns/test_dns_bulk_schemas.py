"""Offline-runnable validation tests for the bulk-DNS row union (no client / t needed)."""
import pytest
from pydantic import TypeAdapter, ValidationError

from src.v1.resources.dns.schemas.specs import BulkDnsRow

_adapter = TypeAdapter(BulkDnsRow)


def _valid(row):
    try:
        _adapter.validate_python(row)
        return True
    except ValidationError:
        return False


def test_each_type_valid():
    assert _valid({"type": "A", "name": "web01", "zone": "z", "data": "10.0.0.5", "createPTR": "true"})
    assert _valid({"type": "CNAME", "name": "www", "zone": "z", "data": "web01.z"})
    assert _valid({"type": "PTR", "name": "5", "zone": "0.0.10.in-addr.arpa", "data": "web01.z"})
    assert _valid({"type": "TXT", "name": "_x", "zone": "z", "data": "v=spf1 -all"})
    assert _valid({"type": "MX", "name": "@", "zone": "z", "data": "mail.z", "preference": "10"})


def test_a_record_rejects_non_ipv4():
    assert not _valid({"type": "A", "name": "x", "zone": "z", "data": "not-an-ip"})
    assert not _valid({"type": "A", "name": "x", "zone": "z", "data": "::1"})  # IPv6


def test_mx_requires_preference():
    assert not _valid({"type": "MX", "name": "@", "zone": "z", "data": "mail.z"})


def test_unknown_type_rejected():
    assert not _valid({"type": "AAAA", "name": "x", "zone": "z", "data": "::1"})


def test_blank_and_missing_fields_rejected():
    assert not _valid({"type": "A", "name": "", "zone": "z", "data": "10.0.0.1"})
    assert not _valid({"type": "A", "name": "x", "data": "10.0.0.1"})  # zone missing


def test_ttl_bounded_to_rfc_max():
    # RFC 2181 DNS TTL max is 2^31-1; a larger value is a boundary 422, not a PS overflow
    assert _valid({"type": "A", "name": "x", "zone": "z", "data": "10.0.0.1", "ttl": "2147483647"})
    assert not _valid({"type": "A", "name": "x", "zone": "z", "data": "10.0.0.1", "ttl": "2147483648"})
    assert not _valid({"type": "A", "name": "x", "zone": "z", "data": "10.0.0.1", "ttl": "-1"})
