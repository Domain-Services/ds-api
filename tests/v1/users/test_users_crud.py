from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}


# ---------------------------------------------------------------- create
def test_valid_create_user_request(client, valid_create_user_request):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(valid_create_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_create_user_request(client, invalid_create_user_request):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(invalid_create_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- delete
def test_valid_delete_user_request(client, valid_delete_user_request):
    response = client.request(
        url="/api/v1/users/delete",
        method="DELETE",
        json=jsonable_encoder(valid_delete_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_delete_user_request(client, invalid_delete_user_request):
    response = client.request(
        url="/api/v1/users/delete",
        method="DELETE",
        json=jsonable_encoder(invalid_delete_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- unlock
def test_valid_unlock_user_request(client, valid_unlock_user_request):
    response = client.post(
        url="/api/v1/users/unlock",
        json=jsonable_encoder(valid_unlock_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_unlock_user_request(client, invalid_unlock_user_request):
    response = client.post(
        url="/api/v1/users/unlock",
        json=jsonable_encoder(invalid_unlock_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- enable
def test_valid_enable_user_request(client, valid_enable_user_request):
    response = client.post(
        url="/api/v1/users/enable",
        json=jsonable_encoder(valid_enable_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_enable_user_request(client, invalid_enable_user_request):
    response = client.post(
        url="/api/v1/users/enable",
        json=jsonable_encoder(invalid_enable_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- disable
def test_valid_disable_user_request(client, valid_disable_user_request):
    response = client.post(
        url="/api/v1/users/disable",
        json=jsonable_encoder(valid_disable_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_disable_user_request(client, invalid_disable_user_request):
    response = client.post(
        url="/api/v1/users/disable",
        json=jsonable_encoder(invalid_disable_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------- reset-password
def test_valid_reset_user_password_request(client, valid_reset_user_password_request):
    response = client.post(
        url="/api/v1/users/reset-password",
        json=jsonable_encoder(valid_reset_user_password_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_reset_user_password_request(
    client, invalid_reset_user_password_request
):
    response = client.post(
        url="/api/v1/users/reset-password",
        json=jsonable_encoder(invalid_reset_user_password_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---- samAccountName whitelist (defense-in-depth charset/length) is enforced ----
def test_create_user_rejects_invalid_samaccountname_charset(
    client, invalid_charset_create_user_request
):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(invalid_charset_create_user_request),
        headers=headers,
    )
    assert response.status_code == 422


def test_create_user_rejects_oversized_samaccountname(
    client, oversized_create_user_request
):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(oversized_create_user_request),
        headers=headers,
    )
    assert response.status_code == 422
