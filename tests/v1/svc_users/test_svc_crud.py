from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}

def test_valid_create_svc_user_request(client, valid_create_svc_user_request):
    response = client.post(
        url="/api/v1/svc_users", json=jsonable_encoder(valid_create_svc_user_request), headers=headers
    )
    print(response)

    assert response.status_code == 200


def test_invalid_create_svc_user_request(client, invalid_create_svc_user_request):
    response = client.post(
        url="/api/v1/svc_users", json=jsonable_encoder(invalid_create_svc_user_request), headers=headers
    )
    print(response)

    assert response.status_code == 422


def test_valid_remove_svc_user_request(client, valid_remove_svc_user_request):
    response = client.request(
        url="/api/v1/svc_users",
        method="DELETE",
        json=jsonable_encoder(valid_remove_svc_user_request), 
        headers=headers
    )
    print(response)

    assert response.status_code == 200


def test_invalid_remove_svc_user_request(client, invalid_remove_svc_user_request):
    response = client.request(
        url="/api/v1/svc_users",
        method="DELETE",
        json=jsonable_encoder(invalid_remove_svc_user_request),
        headers=headers
    )
    print(response)

    assert response.status_code == 200
