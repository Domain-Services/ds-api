from fastapi.encoders import jsonable_encoder

headers = {"Authorization": "Bearer ihatetomergol"}
BASE = "/api/v1/dhcp"


def _post(client, path, request):
    return client.post(url=f"{BASE}{path}", json=jsonable_encoder(request), headers=headers)


def _delete(client, path, request):
    return client.request(
        url=f"{BASE}{path}", method="DELETE", json=jsonable_encoder(request), headers=headers
    )


# ------------------------------------------------------------- update scope
def test_valid_update_scope(client, valid_update_scope_request):
    assert _post(client, "/updateDhcpScope", valid_update_scope_request).status_code == 200


def test_invalid_update_scope(client, invalid_update_scope_request):
    assert _post(client, "/updateDhcpScope", invalid_update_scope_request).status_code == 422


def test_no_mutable_update_scope(client, no_mutable_update_scope_request):
    assert _post(client, "/updateDhcpScope", no_mutable_update_scope_request).status_code == 422


# ------------------------------------------------------- create reservation
def test_valid_create_reservation(client, valid_create_reservation_request):
    assert _post(client, "/createDhcpReservation", valid_create_reservation_request).status_code == 200


def test_invalid_create_reservation(client, invalid_create_reservation_request):
    assert _post(client, "/createDhcpReservation", invalid_create_reservation_request).status_code == 422


def test_bad_mac_create_reservation(client, bad_mac_create_reservation_request):
    assert _post(client, "/createDhcpReservation", bad_mac_create_reservation_request).status_code == 422


def test_bad_type_create_reservation(client, bad_type_create_reservation_request):
    assert _post(client, "/createDhcpReservation", bad_type_create_reservation_request).status_code == 422


# ------------------------------------------------------- update reservation
def test_valid_update_reservation(client, valid_update_reservation_request):
    assert _post(client, "/updateDhcpReservation", valid_update_reservation_request).status_code == 200


def test_invalid_update_reservation(client, invalid_update_reservation_request):
    assert _post(client, "/updateDhcpReservation", invalid_update_reservation_request).status_code == 422


def test_no_mutable_update_reservation(client, no_mutable_update_reservation_request):
    assert _post(client, "/updateDhcpReservation", no_mutable_update_reservation_request).status_code == 422


# ------------------------------------------------------- delete reservation
def test_valid_delete_reservation(client, valid_delete_reservation_request):
    assert _delete(client, "/deleteDhcpReservation", valid_delete_reservation_request).status_code == 200


def test_invalid_delete_reservation(client, invalid_delete_reservation_request):
    assert _delete(client, "/deleteDhcpReservation", invalid_delete_reservation_request).status_code == 422


# -------------------------------------------------------------- scope options
def test_valid_set_scope_option_named(client, valid_set_scope_option_named_request):
    assert _post(client, "/setDhcpScopeOption", valid_set_scope_option_named_request).status_code == 200


def test_valid_set_scope_option_generic(client, valid_set_scope_option_generic_request):
    assert _post(client, "/setDhcpScopeOption", valid_set_scope_option_generic_request).status_code == 200


def test_neither_set_scope_option(client, neither_set_scope_option_request):
    assert _post(client, "/setDhcpScopeOption", neither_set_scope_option_request).status_code == 422


def test_both_set_scope_option(client, both_set_scope_option_request):
    assert _post(client, "/setDhcpScopeOption", both_set_scope_option_request).status_code == 422


def test_invalid_set_scope_option(client, invalid_set_scope_option_request):
    assert _post(client, "/setDhcpScopeOption", invalid_set_scope_option_request).status_code == 422


# ------------------------------------------------------------- server options
def test_valid_set_server_option(client, valid_set_server_option_request):
    assert _post(client, "/setDhcpServerOption", valid_set_server_option_request).status_code == 200


def test_invalid_set_server_option(client, invalid_set_server_option_request):
    assert _post(client, "/setDhcpServerOption", invalid_set_server_option_request).status_code == 422


def test_valid_remove_scope_option(client, valid_remove_scope_option_request):
    assert _delete(client, "/removeDhcpScopeOption", valid_remove_scope_option_request).status_code == 200


def test_invalid_remove_scope_option(client, invalid_remove_scope_option_request):
    assert _delete(client, "/removeDhcpScopeOption", invalid_remove_scope_option_request).status_code == 422


def test_valid_remove_server_option(client, valid_remove_server_option_request):
    assert _delete(client, "/removeDhcpServerOption", valid_remove_server_option_request).status_code == 200


def test_invalid_remove_server_option(client, invalid_remove_server_option_request):
    assert _delete(client, "/removeDhcpServerOption", invalid_remove_server_option_request).status_code == 422


# ---------------------------------------------------------------- exclusions
def test_valid_add_exclusion(client, valid_add_exclusion_request):
    assert _post(client, "/addDhcpExclusionRange", valid_add_exclusion_request).status_code == 200


def test_invalid_add_exclusion(client, invalid_add_exclusion_request):
    assert _post(client, "/addDhcpExclusionRange", invalid_add_exclusion_request).status_code == 422


def test_bad_ip_add_exclusion(client, bad_ip_add_exclusion_request):
    assert _post(client, "/addDhcpExclusionRange", bad_ip_add_exclusion_request).status_code == 422


def test_valid_remove_exclusion(client, valid_remove_exclusion_request):
    assert _delete(client, "/removeDhcpExclusionRange", valid_remove_exclusion_request).status_code == 200


def test_invalid_remove_exclusion(client, invalid_remove_exclusion_request):
    assert _delete(client, "/removeDhcpExclusionRange", invalid_remove_exclusion_request).status_code == 422


# ---------------------------------------------------------------------- reads
# valid GET -> 200 requires a live DHCP server (like every valid-path test);
# missing/malformed query params are pure FastAPI validation -> 422 offline.
def test_valid_get_scopes(client):
    assert client.get(f"{BASE}/getDhcpScopes?DhcpServer=dhcp01", headers=headers).status_code == 200


def test_get_scopes_missing_server(client):
    assert client.get(f"{BASE}/getDhcpScopes", headers=headers).status_code == 422


def test_valid_get_reservations(client):
    assert client.get(
        f"{BASE}/getDhcpReservations?DhcpServer=dhcp01&ScopeId=10.0.0.0", headers=headers
    ).status_code == 200


def test_get_reservations_missing_scope(client):
    assert client.get(f"{BASE}/getDhcpReservations?DhcpServer=dhcp01", headers=headers).status_code == 422


def test_get_reservations_bad_scope(client):
    assert client.get(
        f"{BASE}/getDhcpReservations?DhcpServer=dhcp01&ScopeId=not-an-ip", headers=headers
    ).status_code == 422


def test_valid_get_scope_options(client):
    assert client.get(f"{BASE}/getDhcpScopeOptions?DhcpServer=dhcp01", headers=headers).status_code == 200


def test_valid_get_exclusion_ranges(client):
    assert client.get(
        f"{BASE}/getDhcpExclusionRanges?DhcpServer=dhcp01&ScopeId=10.0.0.0", headers=headers
    ).status_code == 200


def test_get_exclusion_ranges_missing_scope(client):
    assert client.get(f"{BASE}/getDhcpExclusionRanges?DhcpServer=dhcp01", headers=headers).status_code == 422
