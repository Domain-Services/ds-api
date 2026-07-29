from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}

BASE = "/api/v1/ou"


# ---------------------------------------------------------------- create
def test_valid_create_ou_request(client, valid_create_ou_request):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(valid_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_create_ou_request(client, invalid_create_ou_request):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(invalid_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_create_ou_rejects_invalid_name_charset(
    client, invalid_charset_create_ou_request
):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(invalid_charset_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_create_ou_rejects_oversized_name(client, oversized_create_ou_request):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(oversized_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- delete
def test_valid_delete_ou_request(client, valid_delete_ou_request):
    response = client.request(
        url=f"{BASE}/delete",
        method="DELETE",
        json=jsonable_encoder(valid_delete_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_delete_ou_request(client, invalid_delete_ou_request):
    response = client.request(
        url=f"{BASE}/delete",
        method="DELETE",
        json=jsonable_encoder(invalid_delete_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- rename
def test_valid_rename_ou_request(client, valid_rename_ou_request):
    response = client.post(
        url=f"{BASE}/rename",
        json=jsonable_encoder(valid_rename_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_rename_ou_request(client, invalid_rename_ou_request):
    response = client.post(
        url=f"{BASE}/rename",
        json=jsonable_encoder(invalid_rename_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ------------------------------------------------------------------ move
def test_valid_move_ou_request(client, valid_move_ou_request):
    response = client.post(
        url=f"{BASE}/move",
        json=jsonable_encoder(valid_move_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_move_ou_request(client, invalid_move_ou_request):
    response = client.post(
        url=f"{BASE}/move",
        json=jsonable_encoder(invalid_move_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ------------------------------------------------------- set-properties
def test_valid_set_ou_properties_request(client, valid_set_ou_properties_request):
    response = client.post(
        url=f"{BASE}/set-properties",
        json=jsonable_encoder(valid_set_ou_properties_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_set_ou_properties_request(client, invalid_set_ou_properties_request):
    response = client.post(
        url=f"{BASE}/set-properties",
        json=jsonable_encoder(invalid_set_ou_properties_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_set_ou_properties_rejects_noop(client, noop_set_ou_properties_request):
    response = client.post(
        url=f"{BASE}/set-properties",
        json=jsonable_encoder(noop_set_ou_properties_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_set_ou_properties_rejects_empty_string(
    client, empty_string_set_ou_properties_request
):
    # regression: description="" must be treated as absent (422), not a silent no-op
    response = client.post(
        url=f"{BASE}/set-properties",
        json=jsonable_encoder(empty_string_set_ou_properties_request),
        headers=headers,
    )
    assert response.status_code == 422


# --------------------------------------------------------------- protect
def test_valid_protect_ou_request(client, valid_protect_ou_request):
    response = client.post(
        url=f"{BASE}/protect",
        json=jsonable_encoder(valid_protect_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_protect_ou_request(client, invalid_protect_ou_request):
    response = client.post(
        url=f"{BASE}/protect",
        json=jsonable_encoder(invalid_protect_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ------------------------------------------------------------- unprotect
def test_valid_unprotect_ou_request(client, valid_unprotect_ou_request):
    response = client.post(
        url=f"{BASE}/unprotect",
        json=jsonable_encoder(valid_unprotect_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_unprotect_ou_request(client, invalid_unprotect_ou_request):
    response = client.post(
        url=f"{BASE}/unprotect",
        json=jsonable_encoder(invalid_unprotect_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# -------------------------------------------------------------- delegate
def test_valid_delegate_ou_request(client, valid_delegate_ou_request):
    response = client.post(
        url=f"{BASE}/delegate",
        json=jsonable_encoder(valid_delegate_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_delegate_ou_request(client, invalid_delegate_ou_request):
    response = client.post(
        url=f"{BASE}/delegate",
        json=jsonable_encoder(invalid_delegate_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delegate_ou_rejects_unknown_task(client, invalid_task_delegate_ou_request):
    response = client.post(
        url=f"{BASE}/delegate",
        json=jsonable_encoder(invalid_task_delegate_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ----------------------------------------------------------- delegate-ace
def test_valid_delegate_ace_ou_request(client, valid_delegate_ace_ou_request):
    response = client.post(
        url=f"{BASE}/delegate-ace",
        json=jsonable_encoder(valid_delegate_ace_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_delegate_ace_ou_request(client, invalid_delegate_ace_ou_request):
    response = client.post(
        url=f"{BASE}/delegate-ace",
        json=jsonable_encoder(invalid_delegate_ace_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delegate_ace_ou_rejects_unknown_rights(
    client, invalid_rights_delegate_ace_ou_request
):
    response = client.post(
        url=f"{BASE}/delegate-ace",
        json=jsonable_encoder(invalid_rights_delegate_ace_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- revoke
def test_valid_revoke_ou_request(client, valid_revoke_ou_request):
    response = client.post(
        url=f"{BASE}/revoke",
        json=jsonable_encoder(valid_revoke_ou_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_revoke_ou_request(client, invalid_revoke_ou_request):
    response = client.post(
        url=f"{BASE}/revoke",
        json=jsonable_encoder(invalid_revoke_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------- edge-case regressions (from review)
def test_create_ou_rejects_edge_whitespace_name(
    client, edge_whitespace_create_ou_request
):
    # trailing/leading space in an OU name is malformed and breaks idempotency
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(edge_whitespace_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_rename_ou_rejects_edge_whitespace_name(
    client, edge_whitespace_rename_ou_request
):
    response = client.post(
        url=f"{BASE}/rename",
        json=jsonable_encoder(edge_whitespace_rename_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delegate_ou_rejects_principal_injection(
    client, injection_principal_delegate_ou_request
):
    # ':' in principal would smuggle a broader grant into the dsacls permission field
    response = client.post(
        url=f"{BASE}/delegate",
        json=jsonable_encoder(injection_principal_delegate_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_revoke_ou_rejects_principal_injection(
    client, injection_principal_revoke_ou_request
):
    response = client.post(
        url=f"{BASE}/revoke",
        json=jsonable_encoder(injection_principal_revoke_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delegate_ace_ou_rejects_malformed_guid(
    client, invalid_guid_delegate_ace_ou_request
):
    response = client.post(
        url=f"{BASE}/delegate-ace",
        json=jsonable_encoder(invalid_guid_delegate_ace_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delete_ou_rejects_blank_dn(client, blank_dn_delete_ou_request):
    response = client.request(
        url=f"{BASE}/delete",
        method="DELETE",
        json=jsonable_encoder(blank_dn_delete_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_create_ou_rejects_nonbool_protected(
    client, nonbool_protected_create_ou_request
):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(nonbool_protected_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_delete_ou_rejects_nonbool_recursive(
    client, nonbool_recursive_delete_ou_request
):
    response = client.request(
        url=f"{BASE}/delete",
        method="DELETE",
        json=jsonable_encoder(nonbool_recursive_delete_ou_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_create_ou_rejects_punctuation_only_name(client, dot_name_create_ou_request):
    response = client.post(
        url=f"{BASE}/create",
        json=jsonable_encoder(dot_name_create_ou_request),
        headers=headers,
    )
    assert response.status_code == 422
