from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}


def test_valid_apply_A_request(client, valid_apply_A_request):
    response = client.post(
        url="/api/v1/dns/record/A",
        json=jsonable_encoder(valid_apply_A_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 200


def test_invalid_apply_A_request(client, invalid_apply_A_request):
    response = client.post(
        url="/api/v1/dns/record/A",
        json=jsonable_encoder(invalid_apply_A_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 422


def test_valid_delete_A_request(client, valid_delete_A_request):
    response = client.request(
        url="/api/v1/dns/record/A",
        method="DELETE",
        json=jsonable_encoder(valid_delete_A_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 200


def test_invalid_delete_A_request(client, invalid_delete_A_request):
    response = client.request(
        url="/api/v1/dns/record/A",
        method="DELETE",
        json=jsonable_encoder(invalid_delete_A_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 422


def test_valid_apply_cname_request(client, valid_apply_cname_request):
    response = client.post(
        url="/api/v1/dns/record/CNAME",
        json=jsonable_encoder(valid_apply_cname_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 200


def test_invalid_apply_cname_request(client, invalid_apply_cname_request):
    response = client.post(
        url="/api/v1/dns/record/CNAME",
        json=jsonable_encoder(invalid_apply_cname_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 422


def test_valid_delete_cname_request(client, valid_delete_cname_request):
    response = client.request(
        url="/api/v1/dns/record/CNAME",
        method="DELETE",
        json=jsonable_encoder(valid_delete_cname_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 200


def test_invalid_delete_cname_request(client, invalid_delete_cname_request):
    response = client.request(
        url="/api/v1/dns/record/CNAME",
        method="DELETE",
        json=jsonable_encoder(invalid_delete_cname_request),
        headers=headers,
    )
    print(response)

    assert response.status_code == 422
